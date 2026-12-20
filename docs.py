"""Offline lookup for a fictional sketch editor."""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STOP = set("what is the a an how do does for of in are sketch sketches".split())
ALIASES = {"often": "interval", "long": "retention", "retained": "retention"}


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def terms(text):
    return {ALIASES.get(t, t) for t in re.findall(r"\w+", text.lower()) if t not in STOP}


def search(question, corpus):
    query = terms(question)
    hits = []
    for row in corpus:
        topic = terms(row["topic"])
        overlap = query & topic
        if overlap:
            hits.append((len(overlap) / len(query | topic), row["id"]))
    return sorted(hits, key=lambda hit: (-hit[0], hit[1]))


def ask(question, corpus):
    ranking = search(question, corpus)
    index = {row["id"]: row for row in corpus}
    evidence = [index[key] for score, key in ranking if score == 1]
    status = "insufficient"
    if evidence:
        status = "conflict" if len({r["value"] for r in evidence}) > 1 else "supported"
    return {"status": status, "answer": [
        {"id": r["id"], "quote": r["text"]} for r in evidence
    ], "ranking": ranking}


def grade(result, status, expected, sources):
    citations = result["answer"]
    valid = sum(c["id"] in expected and sources.get(c["id"]) == c["quote"]
                for c in citations)
    passed = (result["status"] == status and valid == len(citations) == len(expected)
              and {c["id"] for c in citations} == set(expected))
    return passed, valid, len(citations)


def evaluate(corpus, cases):
    sources = {r["id"]: r["text"] for r in corpus}
    report = {"exact_by_class": {}, "valid_citations": [0, 0], "failures": []}
    for question, status, expected in cases:
        result = ask(question, corpus)
        passed, valid, total = grade(result, status, expected, sources)
        counts = report["exact_by_class"].setdefault(status, [0, 0])
        counts[0] += passed
        counts[1] += 1
        report["valid_citations"][0] += valid
        report["valid_citations"][1] += total
        if not passed:
            report["failures"].append({"question": question, "actual": result})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("ask").add_argument("question")
    commands.add_parser("eval")
    args = parser.parse_args()
    corpus = load("corpus.json")
    if args.command == "ask":
        output = ask(args.question, corpus)
    else:
        output = evaluate(corpus, load("cases.json"))
    print(json.dumps(output, indent=2))
    return int(bool(output.get("failures")))


if __name__ == "__main__":
    raise SystemExit(main())
