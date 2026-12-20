# docs-answer-eval

Can a sketch editor accept a 10 MB file? Its fictional manuals disagree.
Ask for the upload limit to inspect both passages side by side.

## Run locally

Use CPython 3.12.16 (see `.python-version`). Only the standard library is
required. Run from the extracted directory, offline and without credentials.

```sh
python3 docs.py ask "How often do sketches sync?"
python3 docs.py ask "Upload limit?"
python3 docs.py ask "What is the upload limit for videos?"
python3 docs.py eval
python3 -m unittest -v
```

## How it works

1. Normalize English words using a small stop list and three aliases.
   Rank overlapping topic tags by Jaccard similarity (intersection size
   divided by union size), breaking ties by stable `document#passage` ID.
2. Accept only full token-set matches. Partial hits stay visible in
   `ranking` but yield `insufficient` and an empty answer on their own.
3. Treat all manuals as equally authoritative. Distinct annotated values
   produce `conflict`. Agreement produces `supported`. Each answer entry
   quotes the entire matching passage from `corpus.json` as inert JSON data.

## Regression results

On the nine authored questions in `cases.json`, exact passes were
3/3 supported, 2/2 conflict and 4/4 insufficient. All 8/8 emitted citations
matched an expected ID and its verbatim text. Each pair in the report is
[passes, total]. Exact passes require the right class and all expected
citations exactly once, with no extras. A failed case makes eval exit 1.

This measures fixture behavior only. Tags and values are hand-labeled.
The matcher ignores word order, misses unseen paraphrases and cannot infer
scope or compare units. It may reject a natural question containing a file
size even when a shorter topic query works. Citation checks verify provenance
against the current corpus and labeled relevance, not the truth of a manual.
