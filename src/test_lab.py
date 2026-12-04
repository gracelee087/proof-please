"""Grade Ask the Lab with RAGAS. Odd questions are for improving the Lab, even ones only for the final grade.

Run:  uv run --with ragas python src/test_lab.py dev      (or: test)      about 1 US dollar
correct: does the answer say the same as the expected one? (RAGAS custom metric) faithfulness: is every sentence backed by what the Lab read? recall: did it read what the answer needs?
"""
import asyncio
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from statistics import mean

import anthropic
from ragas.llms import llm_factory
from ragas.metrics import DiscreteMetric
from ragas.metrics.collections import ContextRecall, Faithfulness

from lab import ask
from store import ROOT

JUDGE, STRICT_JUDGE = "claude-haiku-5-5", "claude-opus-5-5"
CORRECT = DiscreteMetric(name="correct", allowed_values=["right", "wrong"], prompt="""Grade an answer given to a student.
Question: {question}
Expected answer, sometimes as database rows: {expected}
Answer: {answer}
"right": it answers the question, agrees with the expected answer and contradicts none of it. Extra details are fine. It may name fewer examples.
"wrong": anything else, also if it leaves out the main point or sounds surer than the expected answer.""")


async def grade(tests: list[dict], answers: list[dict]) -> list[dict]:
    llm, strict = (llm_factory(name, provider="anthropic", client=anthropic.AsyncAnthropic(), max_tokens=8000) for name in (JUDGE, STRICT_JUDGE))
    metrics = {"faithfulness": Faithfulness(llm=llm), "recall": ContextRecall(llm=llm)}
    limit = asyncio.Semaphore(6)

    async def one(name: str, **what) -> float:
        async with limit:
            return round(float((await metrics[name].ascore(**what)).value), 2)

    async def row(t: dict, a: dict) -> dict:
        out = {**t, "found": a["found"], "answer": a["answer"], "used": [s["id"] for s in a["sources"]], "tools": [s["tool"] for s in a["steps"]], "seconds": a["seconds"], "usd": a["usd"]}
        if t["type"] == "not in the graph":
            return {**out, "correct": float(not a["found"])}
        q, text, read = t["question"], a["answer"], a["context"] or [""]
        async with limit:
            correct = (await CORRECT.ascore(llm=strict, question=q, expected=t["expected"], answer=text)).value
        scores = await asyncio.gather(one("faithfulness", user_input=q, response=text, retrieved_contexts=read),
                                      one("recall", user_input=q, retrieved_contexts=read, reference=t["expected"]))
        return {**out, "correct": float(correct == "right"), **dict(zip(metrics, scores))}
    return await asyncio.gather(*(row(t, a) for t, a in zip(tests, answers)))


if __name__ == "__main__":
    part = sys.argv[1]
    tests = [t for t in json.loads((ROOT / "content" / "lab_questions.json").read_text(encoding="utf-8")) if t["id"] % 2 == (part == "dev")]
    with ThreadPoolExecutor(4) as pool:
        rows = asyncio.run(grade(tests, list(pool.map(lambda t: ask(t["question"]), tests))))
    average = lambda name, some: round(mean(r[name] for r in some if name in r), 2)
    summary = {"questions": len(rows), **{n: average(n, rows) for n in ("correct", "faithfulness", "recall")},
               "correct_by_type": {k: average("correct", [r for r in rows if r["type"] == k]) for k in dict.fromkeys(r["type"] for r in rows)},
               "seconds": average("seconds", rows), "usd_for_the_answers": round(sum(r["usd"] for r in rows), 2), "judge": f"RAGAS with {JUDGE}, and {STRICT_JUDGE} for correct"}
    (ROOT / "content" / f"lab_results_{part}.json").write_text(json.dumps({**summary, "results": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in rows:
        if min(r.get(n, 1) for n in ("correct", "faithfulness", "recall")) < 1:
            print(r["id"], r["question"], "|", r["answer"].replace("\n", " "), "|", {n: r.get(n) for n in ("correct", "faithfulness", "recall")}, r["tools"])
    print(json.dumps(summary, indent=1))
