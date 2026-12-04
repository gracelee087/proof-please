"""Ask the Lab: a teacher's question in, a short answer with its sources out.

Claude gets two tools over the Relate graph: GraphRAG search, and Cypher it writes itself (text2cypher).
src/test_lab.py measures how good the answers are.
"""
import json
import os
import re
import threading
import time
from contextlib import closing

from dotenv import load_dotenv
from hype import embed, model
from store import ROOT, connect, run

load_dotenv(ROOT / ".env", override=True)
ROW_LIMIT = 40

SEARCHES = ["""MATCH (p:Passage) SEARCH p IN (VECTOR INDEX passage_vector FOR vector($vector, 384, FLOAT32) LIMIT 8) SCORE AS score
MATCH (p)-[:PART_OF]->(s:Source) RETURN s.id AS id, p.text AS text ORDER BY score DESC""",
"""MATCH (p:Passage) SEARCH p IN (FULLTEXT INDEX passage_text FOR $words LIMIT 8) SCORE AS score
MATCH (p)-[:PART_OF]->(s:Source) RETURN s.id AS id, p.text AS text ORDER BY score DESC""",
"""MATCH (p:Paper) SEARCH p IN (VECTOR INDEX paper_vector FOR vector($vector, 384, FLOAT32) LIMIT 8) SCORE AS score
RETURN p.id AS id, p.title + '. ' + p.abstract AS text ORDER BY score DESC""",
"""MATCH (p:Paper) SEARCH p IN (FULLTEXT INDEX paper_text FOR $words LIMIT 8) SCORE AS score
RETURN p.id AS id, p.title + '. ' + p.abstract AS text ORDER BY score DESC"""]
EXPAND = """MATCH (hit:Source)-[:COPIED_FROM|CHECKS*0..9]->(origin:Source) WHERE hit.id IN $hits
MATCH (s:Source)-[:CHECKS*0..1]->(origin)
WITH DISTINCT s MATCH (s)-[:IN_CASE]->(c:Case)
RETURN s.id AS id, s.kind AS kind, s.year AS year, s.who AS who, s.text AS text, s.invented AS invented, c.title AS rumor,
  COLLECT { MATCH (s)-[:COPIED_FROM]->(o) RETURN o.id } AS copied_from,
  COLLECT { MATCH (o)-[:COPIED_FROM]->(s) RETURN o.id } AS copied_by,
  COLLECT { MATCH (s)-[:CHECKS]->(o) RETURN o.id } AS checks,
  COLLECT { MATCH (s)-[:REFUTES]->(k) RETURN k.text + ' -> ' + k.why } AS refutes ORDER BY id"""
BOTH_SIDES = """MATCH (hit)-[:REPORTS*0..1]->(:Paper)-[:SUPPORTS|REFUTES|UNSURE]->(i:Idea) WHERE hit.id IN $hits
WITH DISTINCT i MATCH (p:Paper)-[r:SUPPORTS|REFUTES|UNSURE]->(i)
RETURN i.text AS idea, collect({id: p.id, side: type(r), year: p.year, found: r.found, quote: r.quote}) AS studies"""
TRAIL = """MATCH p = (s:Source)-[:COPIED_FROM|CHECKS*0..9]->(:Source) WHERE s.id IN $ids
RETURN [n IN nodes(p) | n {.id, .kind, .year, .who, .invented}] AS nodes,
  [r IN relationships(p) | {a: startNode(r).id, b: endNode(r).id, type: type(r)}] AS edges"""
SIDES = """MATCH (p:Paper)-[r:SUPPORTS|REFUTES|UNSURE]->(i:Idea) WHERE p.id IN $ids
RETURN [{id: p.id, kind: 'study', year: p.year, who: p.author}, {id: i.id, kind: 'message', who: i.text}] AS nodes, [{a: p.id, b: i.id, type: type(r)}] AS edges"""
CARDS = """MATCH (s:Source) WHERE s.id IN $ids RETURN s.id AS id, s {.id, .kind, .year, .who, .text, .quote, .url, .via, .invented} AS card
UNION MATCH (p:Paper) WHERE p.id IN $ids RETURN p.id AS id, {id: p.id, kind: 'study', year: p.year, who: p.author + CASE WHEN p.authors > 1 THEN ' and others' ELSE '' END, text: p.title, invented: false,
  url: CASE WHEN p.id STARTS WITH 'PMC' THEN 'https://pmc.ncbi.nlm.nih.gov/articles/' ELSE 'https://arxiv.org/abs/' END + p.id} AS card"""

SYSTEM = f"""You are the Lab in "Proof, Please!", a school game about tracing rumors to their source. Teachers and parents ask, and a class aged 12 to 18 reads along.
Answer only from what the tools return in this conversation, never from your own knowledge. If they do not answer the question, set found to false and say the Lab has no source for it. Do not guess, and do not add details the tools did not give.

The graph:
(:Case {{id, title, rumor}}) ids: robots (AI replaces everyone), breath (10-second breath test), brain (ChatGPT rots your brain)
(:Source {{id, kind, year, who, text, quote, url, invented}})-[:IN_CASE]->(:Case). kind: post, message, quote, study, site, video, clue
(:Source)-[:COPIED_FROM]->(:Source) points from the copy back to where it came from
(:Source {{kind: 'clue'}})-[:CHECKS]->(:Source), (:Source)-[:REFUTES]->(:Claim {{text, why}})-[:MADE_IN]->(:Case)
(:Source {{kind: 'post'}})-[:USES]->(:Tactic {{name, trick, counter}}), (:Case)-[:TEACHES]->(:Skill {{name, rule}})
(:Source)-[:ANSWERS {{answer, why}}]->(:Question {{text}})-[:ASKED_IN]->(:Case)
(:Person {{name}})-[:SAID]->(:Source), (:Person)-[:WORKS_AT]->(:Org {{name, kind}}). Org kind: AI company, university
(:Passage {{text}})-[:PART_OF]->(:Source)
(:Paper {{id, title, abstract, year, author, authors, journal}})-[:IN_CASE]->(:Case). A real study. authors is how many there are. journal is null if none was found
(:Paper)-[:CITES]->(:Paper), (:Source)-[:REPORTS]->(:Paper)
(:Paper)-[:SUPPORTS|REFUTES|UNSURE {{found, quote}}]->(:Idea {{id, text}})-[:PART_OF_RUMOR]->(:Case). Only some studies have such a link
"Study" means Paper. "Post" means a Source of kind post.
A starting point is a Source that copied from nothing and is not a clue.
Posts (invented = true) were made up for this game. They are the rumor, never evidence. If you mention one, say it was made up for the game.

Use search for what happened, who started something, what a study found and whether something is true. If studies disagree, say so and name both sides. If the sources do not know, say that nobody knows yet. If the first search does not answer it, search once more with other words. Use cypher for counting, comparing and paths.

answer: one or two sentences in simple English, three only if studies disagree. Each at most 16 words, each on its own line. No markdown, no ids.
The first sentence answers exactly what was asked. Leave out everything that was not asked. Never state the future as a fact.
sources: ids of the Source and Paper nodes your answer rests on, most important first. Leave out those that do not matter. For a path, list every step in order."""

ANSWER = {"type": "object", "additionalProperties": False, "required": ["found", "answer", "sources"], "properties": {
    "found": {"type": "boolean"}, "answer": {"type": "string"}, "sources": {"type": "array", "items": {"type": "string"}}}}


def graph_search(conn, question: str) -> dict:
    """Vector and full-text hits, then the graph around them: where a story came from, and what studies say for and against."""
    found = {"vector": embed([question])[0].tolist(), "words": re.sub(r"\W+", " ", question)}
    score, hits = {}, {}
    for query in SEARCHES:
        for rank, hit in enumerate(run(conn, query, **{k: v for k, v in found.items() if "$" + k in query})):
            score[hit["id"]] = score.get(hit["id"], 0) + 1 / (60 + rank)
            hits.setdefault(hit["id"], hit)
    best = sorted(score, key=score.get, reverse=True)[:8]
    return {"passages": [hits[i] for i in best], "studies": run(conn, BOTH_SIDES, hits=best),
            "graph": [{k: v for k, v in row.items() if v} for row in run(conn, EXPAND, hits=best)]}


def warm_up() -> None:
    """Importing anthropic can take half a minute on a busy computer, so it happens while the teacher types."""
    import anthropic  # noqa: F401
    model()


def ask(question: str) -> dict:
    with closing(connect(read_only=True)) as conn:
        return answer(conn, question)


def answer(conn, question: str) -> dict:
    if not os.environ.get("ANTHROPIC_API_KEY") or not run(conn, "MATCH (p:Passage) RETURN p.id LIMIT 1"):  # no key, or an old graph
        return {"off": True}
    if not question.strip():  # the page asks this to see if the lab is on
        threading.Thread(target=warm_up, daemon=True).start()
        return {"off": False}
    import anthropic
    from anthropic import beta_tool
    started, steps, failed, context = time.time(), [], [], []
    conn.statement_timeout = 3

    @beta_tool
    def search(question: str) -> str:
        """Find passages and studies about a question, then follow the graph: where a story came from, who checked it, and which studies are for or against.

        Args:
            question: What to look for, in plain English.
        """
        steps.append({"tool": "GraphRAG", "cypher": EXPAND + "\n\n" + BOTH_SIDES})
        context.append(json.dumps(graph_search(conn, question), ensure_ascii=False))
        return context[-1]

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
            context.append(f"{query} -> {json.dumps(rows, ensure_ascii=False, default=str)}")
            return context[-1]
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
    rows = run(conn, CARDS, ids=reply["sources"])
    found = {r["id"]: r["card"] for r in rows}
    sources = [found[i] for i in dict.fromkeys(reply["sources"]) if i in found]
    trail = run(conn, TRAIL, ids=list(found)) + run(conn, SIDES, ids=list(found))
    return {"found": reply["found"], "answer": reply["answer"], "sources": sources,
            "path": {"nodes": list({n["id"]: n for r in trail for n in r["nodes"]}.values()),
                     "edges": list({(e["a"], e["b"]): e for r in trail for e in r["edges"]}.values())},
            "steps": steps, "context": context, "seconds": round(time.time() - started, 1), "usd": round(cost, 4)}
