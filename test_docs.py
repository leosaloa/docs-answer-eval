import json
import subprocess
import sys
import unittest

from docs import ROOT, ask, grade, load

CORPUS = load("corpus.json")
SOURCES = {row["id"]: row["text"] for row in CORPUS}


class LookupTests(unittest.TestCase):
    def test_sources(self):
        self.assertEqual(len(SOURCES), len(CORPUS))
        for row in CORPUS:
            self.assertIn(row["value"], row["text"])

    def test_cli(self):
        for query, status, expected in load("cases.json"):
            with self.subTest(query=query):
                result = json.loads(subprocess.check_output(
                    [sys.executable, ROOT / "docs.py", "ask", query], cwd=ROOT.parent))
                self.assertEqual(result["status"], status)
                self.assertEqual(result["answer"], [
                    {"id": key, "quote": SOURCES[key]} for key in expected])

    def test_ranking(self):
        query = "upload limit for videos"
        result = ask(query, CORPUS)
        self.assertEqual(result, ask(query, list(reversed(CORPUS))))
        self.assertEqual(result["ranking"], [(2/3, "mobile#size"), (2/3, "studio#size")])
        self.assertFalse(result["answer"])

    def test_conflict_depends_on_values(self):
        changed = [dict(row, value="8 MB", text="Uploads allow 8 MB.")
                   if row["id"] == "mobile#size" else row for row in CORPUS]
        self.assertEqual(ask("upload limit", changed)["status"], "supported")

    def test_bad_evidence(self):
        expected = ["mobile#size", "studio#size"]
        first, second = ask("upload limit", CORPUS)["answer"]
        unrelated = ask("export format", CORPUS)["answer"][0]
        for citations in ([first], [first, first], [first, unrelated],
                          [first, dict(second, quote="Unlimited")],
                          [first, dict(second, id="missing")]):
            result = {"status": "conflict", "answer": citations}
            self.assertFalse(grade(result, "conflict", expected, SOURCES)[0])
