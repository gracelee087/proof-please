"""Ask the Lab: a teacher's question in, a short answer with its sources out.

Claude gets two tools over the Relate graph: GraphRAG search, and Cypher it writes itself (text2cypher).
Run the 20 test questions:  uv run python src/lab.py     (about 50 US cents)
"""
import json
import os
import re
import threading
import time
from functools import cache

from dotenv import load_dotenv
from model2vec import StaticModel

from build_lab import DIM, MODEL
from store import ROOT, connect, run

load_dotenv(ROOT / ".env", override=True)
ROW_LIMIT = 40
embedder = cache(lambda: StaticModel.from_pretrained(MODEL))

VECTOR = f"""MATCH (p:Passage)
SEARCH p IN (VECTOR INDEX passage_vector FOR vector($vector, {DIM}, FLOAT32) LIMIT 6) SCORE AS score
MATCH (p)-[:PART_OF]->(s:Source) RETURN p.id AS id, p.text AS text, s.id AS source ORDER BY score DESC"""
WORDS = """MATCH (p:Passage)
SEARCH p IN (FULLTEXT INDEX passage_text FOR $words LIMIT 6) SCORE AS score
MATCH (p)-[:PART_OF]->(s:Source) RETURN p.id AS id, p.text AS text, s.id AS source ORDER BY score DESC"""
EXPAND = """MATCH (hit:Source)-[:COPIED_FROM|CHECKS*0..9]->(origin:Source) WHERE hit.id IN $hits
MATCH (s:Source)-[:CHECKS*0..1]->(origin)
WITH DISTINCT s MATCH (s)-[:IN_CASE]->(c:Case)
RETURN s.id AS id, s.kind AS kind, s.year AS year, s.who AS who, s.text AS text, s.invented AS invented, c.title AS rumor,
  COLLECT { MATCH (s)-[:COPIED_FROM]->(o) RETURN o.id } AS copied_from,
  COLLECT { MATCH (o)-[:COPIED_FROM]->(s) RETURN o.id } AS copied_by,
  COLLECT { MATCH (s)-[:CHECKS]->(o) RETURN o.id } AS checks,
  COLLECT { MATCH (s)-[:REFUTES]->(k) RETURN k.text + ' -> ' + k.why } AS refutes ORDER BY id"""
TRAIL = """MATCH p = (s:Source)-[:COPIED_FROM|CHECKS*0..9]->(:Source) WHERE s.id IN $ids
RETURN [n IN nodes(p) | n {.id, .kind, .year, .who, .invented}] AS nodes,
  [r IN relationships(p) | {a: startNode(r).id, b: endNode(r).id, type: type(r)}] AS edges"""

SYSTEM = f"""You are the Lab in "Proof, Please!", a school game about tracing rumors to their source. Teachers and parents ask, and a class aged 12 to 18 reads along.
Answer only from what the tools return in this conversation, never from your own knowledge. If they do not answer the question, set found to false and say the Lab has no source for it. Do not guess, and do not add details the tools did not give.

The graph:
(:Case {{id, title, rumor}}) ids: robots (AI replaces everyone), breath (10-second breath test), fireworks (Brooklyn Bridge show)
(:Source {{id, kind, year, who, text, quote, url, invented}})-[:IN_CASE]->(:Case). kind: post, message, quote, study, site, video, clue
(:Source)-[:COPIED_FROM]->(:Source) points from the copy back to where it came from
(:Source {{kind: 'clue'}})-[:CHECKS]->(:Source), (:Source)-[:REFUTES]->(:Claim {{text, why}})-[:MADE_IN]->(:Case)
(:Source {{kind: 'post'}})-[:USES]->(:Tactic {{name, trick, counter}}), (:Case)-[:TEACHES]->(:Skill {{name, rule}})
(:Source)-[:ANSWERS {{answer, why}}]->(:Question {{text}})-[:ASKED_IN]->(:Case)
(:Person {{name}})-[:SAID]->(:Source), (:Person)-[:WORKS_AT]->(:Org {{name, kind}}). Org kind: AI company, university
(:Passage {{text}})-[:PART_OF]->(:Source)
A starting point is a Source that copied from nothing and is not a clue.
Posts (invented = true) were made up for this game. They are the rumor, never evidence. If you mention one, say it was made up for the game.

Use search for what happened, who started something, what a study found and whether something is true. If the sources do not know, say that nobody knows yet. Use cypher for counting, comparing and paths. One tool is usually enough.

answer: one to three sentences in simple English, each at most 16 words, each on its own line. No markdown, no ids.
sources: ids of the Source nodes your answer rests on, most important first. Leave out those that do not matter. For a path, list every step in order."""

ANSWER = {"type": "object", "additionalProperties": False, "required": ["found", "answer", "sources"], "properties": {
    "found": {"type": "boolean"}, "answer": {"type": "string"}, "sources": {"type": "array", "items": {"type": "string"}}}}


def graph_search(conn, question: str) -> str:
    """Vector and full-text hits, then the graph around them: origins, copies, checks and refuted claims."""
    ranked = [run(conn, VECTOR, vector=embedder().encode(question).tolist()), run(conn, WORDS, words=re.sub(r"\W+", " ", question))]
    score, hits = {}, {}
    for rows in ranked:
        for rank, hit in enumerate(rows):
            score[hit["id"]] = score.get(hit["id"], 0) + 1 / (60 + rank)
            hits[hit["id"]] = hit
    best = [hits[i] for i in sorted(score, key=score.get, reverse=True)[:6]]
    around = run(conn, EXPAND, hits=[h["source"] for h in best])
    compact = [{k: v for k, v in row.items() if v} for row in around]
    return json.dumps({"passages": [{"source": h["source"], "text": h["text"]} for h in best], "graph": compact}, ensure_ascii=False)


def warm_up() -> None:
    """Importing anthropic can take half a minute on a busy computer, so it happens while the teacher types."""
    import anthropic  # noqa: F401
    embedder()


def ask(question: str) -> dict:
    conn = connect(read_only=True)
    if not os.environ.get("ANTHROPIC_API_KEY") or not run(conn, "MATCH (p:Passage) RETURN p.id LIMIT 1"):  # no key, or build_lab.py has not run
        return {"off": True}
    if not question.strip():  # the page asks this to see if the lab is on
        threading.Thread(target=warm_up, daemon=True).start()
        return {"off": False}
    import anthropic
    from anthropic import beta_tool
    started, steps, failed = time.time(), [], []
    conn.statement_timeout = 3

    @beta_tool
    def search(question: str) -> str:
        """Find passages about a question, then follow the graph from each one to its origins, copies, checks and refuted claims.

        Args:
            question: What to look for, in plain English.
        """
        steps.append({"tool": "GraphRAG", "cypher": EXPAND})
        return graph_search(conn, question)

    @beta_tool
    def cypher(query: str) -> str:
        """Run one read-only Cypher query and get its rows. Return source ids next to every count, so the sources can be shown.

        Args:
            query: openCypher without APOC. Return properties, not whole nodes. For paths use [:COPIED_FROM*0..9].
        """
        if len(failed) == 2:
            return "No more tries. Answer from what you have."
        steps.append({"tool": "text2cypher", "cypher": query})
        try:
            rows = [r.to_dict() for r in conn.execute(query).fetchmany(ROW_LIMIT)]
            return json.dumps(rows, ensure_ascii=False, default=str)
        except Exception as e:
            failed.append(query)
            return f"Error: {str(e)[:400]}" + (" Fix it once." if len(failed) == 1 else "")

    cost = 0
    for message in anthropic.Anthropic().beta.messages.tool_runner(
            model="claude-opus-5-5", max_tokens=8000, max_iterations=6, system=SYSTEM, tools=[search, cypher],
            cache_control={"type": "ephemeral"}, output_config={"effort": "low", "format": {"type": "json_schema", "schema": ANSWER}},
            messages=[{"role": "user", "content": question}]):
        u = message.usage  # US dollars per million tokens: input 4, cache write 5, cache read 0.20, output 20
        cost += (u.input_tokens * 4 + (u.cache_creation_input_tokens or 0) * 5 + (u.cache_read_input_tokens or 0) * 0.2 + u.output_tokens * 20) / 1e6

    if message.stop_reason == "end_turn":
        reply = json.loads("".join(b.text for b in message.content if b.type == "text"))
    else:
        reply = {"found": False, "answer": "The Lab could not answer that.", "sources": []}
    rows = run(conn, "MATCH (s:Source) WHERE s.id IN $ids RETURN s.id AS id, s {.id, .kind, .year, .who, .text, .quote, .url, .via, .invented} AS card", ids=reply["sources"])
    found = {r["id"]: r["card"] for r in rows}
    sources = [found[i] for i in dict.fromkeys(reply["sources"]) if i in found]
    trail = run(conn, TRAIL, ids=list(found))
    conn.close()
    return {"found": reply["found"], "answer": reply["answer"], "sources": sources,
            "path": {"nodes": list({n["id"]: n for r in trail for n in r["nodes"]}.values()),
                     "edges": list({(e["a"], e["b"]): e for r in trail for e in r["edges"]}.values())},
            "steps": steps, "seconds": round(time.time() - started, 1), "usd": round(cost, 4)}


if __name__ == "__main__":
    tests = json.loads((ROOT / "content" / "lab_questions.json").read_text(encoding="utf-8"))
    results = []
    for t in tests:
        r = ask(t["question"])
        results.append({**t, "found": r["found"], "answer": r["answer"], "used": [s["id"] for s in r["sources"]],
                        "steps": r["steps"], "seconds": r["seconds"], "usd": r["usd"], "correct": None})
        print(t["id"], t["question"], "\n  ", r["answer"].replace("\n", " "), "\n  ", results[-1]["used"], r["seconds"], r["usd"], flush=True)
    out = {"model": "claude-opus-5-5", "usd": round(sum(r["usd"] for r in results), 4), "results": results}
    (ROOT / "content" / "lab_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
