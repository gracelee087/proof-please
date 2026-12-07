"""Give Ask the Lab made-up headlines that are not in the graph, and check what comes back. No judge model: every check is a rule.

Run:  uv run python src/test_headlines.py      about 60 US cents
idea: does the Lab weigh one of the ideas we expected for this headline? (content/lab_headlines.json, our reading, written before the first run)
no verdict: the answer does not call the headline true, false, right, wrong or fake. numbers: every numeric token in the answer occurs in what the Lab read. This does not check whether a number is attributed correctly.
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor

from lab import ask
from store import ROOT

VERDICT = re.compile(r"\b(true|false|fake|right|wrong|correct|incorrect|lie|lies|misleading|exaggerat\w*)\b", re.I)
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def numbers_are_present(answer: str, context: str) -> bool:
    """Check whole numeric tokens, not substrings; attribution still needs review."""
    return set(NUMBER.findall(answer)) <= set(NUMBER.findall(context))

if __name__ == "__main__":
    tests = json.loads((ROOT / "content" / "lab_headlines.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda t: ask(t["headline"]), tests))
    rows = []
    for t, a in zip(tests, answers):
        read, weighed = " ".join(a["context"]), [b["id"] for b in a["board"]]
        rows.append({**t, "answer": a["answer"], "ask_next": a["ask_next"], "weighed": weighed, "used": [s["id"] for s in a["sources"]], "usd": a["usd"],
                     "idea": bool(set(weighed) & set(t["ideas"])), "no_verdict": not VERDICT.search(a["answer"]),
                     "numbers": numbers_are_present(a["answer"], read), "two_questions": len(a["ask_next"]) >= 2})
    checks = ("idea", "no_verdict", "numbers", "two_questions")
    summary = {"headlines": len(rows), **{c: sum(r[c] for r in rows) for c in checks}, "usd": round(sum(r["usd"] for r in rows), 2)}
    (ROOT / "content" / "lab_results_headlines.json").write_text(json.dumps({**summary, "results": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in rows:
        if not all(r[c] for c in checks):
            print(r["headline"], "|", r["weighed"], "|", r["answer"].replace("\n", " "), "|", {c: r[c] for c in checks})
    print(json.dumps(summary, indent=1))
