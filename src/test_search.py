"""Grade only the search step of Ask the Lab: are the expected sources among the 8 hits? No LLM, free, the same every run.

Run:  uv run python src/test_search.py
"""
import json
from contextlib import closing
from statistics import mean

from lab import graph_search
from store import ROOT, connect

if __name__ == "__main__":
    tests = [t for t in json.loads((ROOT / "content" / "lab_questions.json").read_text(encoding="utf-8")) if t["type"] in ("find", "read")]
    with closing(connect(read_only=True)) as conn:
        rows = []
        for t in tests:
            hits = [p["id"] for p in graph_search(conn, t["question"])["passages"]]
            rows.append({"id": t["id"], "type": t["type"], "recall": len(set(t["sources"]) & set(hits)) / len(t["sources"]), "missing": sorted(set(t["sources"]) - set(hits))})
    for r in rows:
        if r["recall"] < 1:
            print(r["id"], f"{r['recall']:.2f}", "missing", r["missing"])
    for part, odd, kind in (("dev", 1, "find"), ("test", 0, "find"), ("test", 0, "read")):  # read: the answer is only in the body of a study
        some = [r for r in rows if r["id"] % 2 == odd and r["type"] == kind]
        print(f"{part}, {kind}: {len(some)} questions, recall of the expected sources in the 8 hits {mean(r['recall'] for r in some):.2f}, all found in {sum(r['recall'] == 1 for r in some)}")
