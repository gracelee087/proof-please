"""Ask the Lab: a headline or a question in, what the studies say and their sources out. The student decides.

Claude gets three tools over the Relate graph: weigh (the studies for, against and not sure about an idea, and the news
on it), GraphRAG search, and Cypher it writes itself (text2cypher).
Everything in the graph is made up for the game (the studies, the news, their people and places). The Lab answers about the game's
Harbor Lands only, and says so when a question is about the real world.
src/test_lab.py measures how good the answers are.

Run:  uv run python src/lab.py   It asks the questions the website offers and saves the answers in content/lab_saved.json.
The website has no server and no key, so it shows these. src/build_site.py also copies the prompt, the tools and the Cypher from here.
"""
import json
import os
import re
import threading
import time
from contextlib import closing

import relate
from dotenv import load_dotenv
from hype import embed, model
from store import ROOT, connect, run

load_dotenv(ROOT / ".env", override=True)
ROW_LIMIT = 40

VECTOR = "vector($vector, 384, FLOAT32)"
BRANCHES = [  # (list, part, a search and what it returns). The two parts of a list are ranked together: a paper's abstract and its chunks, so a paper with full text counts once per kind.
    (1, 0, f"MATCH (p:Passage) SEARCH p IN (VECTOR INDEX passage_vector FOR {VECTOR} LIMIT 8) SCORE AS score\n  MATCH (p)-[:PART_OF]->(s:Source) WITH s.id AS id, p.text AS text, score"),
    (2, 0, "MATCH (p:Passage) SEARCH p IN (FULLTEXT INDEX passage_text FOR $words LIMIT 8) SCORE AS score\n  MATCH (p)-[:PART_OF]->(s:Source) WITH s.id AS id, p.text AS text, score"),
    (3, 0, f"MATCH (p:Paper) SEARCH p IN (VECTOR INDEX paper_vector FOR {VECTOR} LIMIT 8) SCORE AS score\n  WITH p.id AS id, p.title + '. ' + p.abstract AS text, score"),
    (3, 1, f"MATCH (c:Chunk) SEARCH c IN (VECTOR INDEX chunk_vector FOR {VECTOR} LIMIT 8) SCORE AS score\n  MATCH (c)-[:PART_OF]->(p:Paper) WITH p.id AS id, p.title + '. ' + c.text AS text, score"),
    (4, 0, "MATCH (p:Paper) SEARCH p IN (FULLTEXT INDEX paper_text FOR $words LIMIT 8) SCORE AS score\n  WITH p.id AS id, p.title + '. ' + p.abstract AS text, score"),
    (4, 1, "MATCH (c:Chunk) SEARCH c IN (FULLTEXT INDEX chunk_text FOR $words LIMIT 8) SCORE AS score\n  MATCH (c)-[:PART_OF]->(p:Paper) WITH p.id AS id, p.title + '. ' + c.text AS text, score"),
]


def hybrid(branches) -> str:
    """Hybrid search in one statement, the stable form in Relate's Search reference: every search is a branch of CALL () { ... UNION ALL ... } that
    numbers its rows by rank, and each hit earns 1 / (60 + rank + 1) from every list it is in (reciprocal rank fusion, rank from 0).
    Equal scores have no documented order in Relate, so every ORDER BY has a second key."""
    parts = [f"""  {search} ORDER BY score DESC, id, text
  WITH collect({{id: id, text: text}}) AS hits UNWIND range(0, size(hits) - 1) AS rank
  RETURN {n} AS list, {part} AS part, hits[rank].id AS id, hits[rank].text AS text, rank""" for n, part, search in branches]
    return "CALL () {\n" + "\n  UNION ALL\n".join(parts) + """
}
WITH list, id, text, rank * 2 + part AS place ORDER BY place
WITH list, id, min(place) AS place, collect(text)[0] AS text ORDER BY list, place
WITH list, collect({id: id, text: text})[..8] AS hits UNWIND range(0, size(hits) - 1) AS rank
WITH list, rank, hits[rank].id AS id, hits[rank].text AS text ORDER BY list, rank
WITH id, collect(text)[0] AS text, sum(1.0 / (60 + rank + 1)) AS rrf, min(list * 100 + rank) AS first
RETURN id, text ORDER BY rrf DESC, first LIMIT 8"""


HYBRID = hybrid(BRANCHES)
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
WEIGH = """MATCH (i:Idea) WHERE i.id IN $ideas
RETURN i.id AS id, i.text AS idea,
  COLLECT { MATCH (s:Paper)-[r:SUPPORTS|REFUTES|UNSURE]->(i)
    RETURN {id: s.id, side: type(r), found: r.found, quote: r.quote, year: s.year, title: s.title, who: s.author, authors: s.authors, pdf: s.pdf, cited_as: s.cited_as,
            how: COLLECT { MATCH (s)-[:FOUND_BY]->(m:Method) RETURN m.name }[0], journal: COLLECT { MATCH (s)-[:PUBLISHED_IN]->(j:Journal) RETURN j.name }[0],
            used_by: COUNT { (:Paper)-[:CITES]->(s) }, news: COLLECT { MATCH (n:News)-[:REPORTS]->(s) RETURN n.outlet },
            checked_by: COLLECT { MATCH (c:Source)-[:CHECKS]->(:Source)-[:REPORTS]->(s) RETURN c.who + ', ' + toString(c.year) + ': ' + c.text ORDER BY c.id }} ORDER BY s.year DESC, s.id } AS studies,
  COLLECT { MATCH (n:News)-[says:CLAIMS|DENIES|UNSURE]->(i)
    RETURN {id: n.id, says: type(says), found: says.found, headline: n.headline, outlet: n.outlet, date: n.date, year: n.year, pdf: n.pdf,
            studies: COLLECT { MATCH (n)-[:REPORTS]->(s:Paper) RETURN s.id ORDER BY s.id }} ORDER BY n.year DESC, n.id } AS news ORDER BY id"""
NEAR_NEWS = """MATCH (n:News) SEARCH n IN (VECTOR INDEX news_vector FOR vector($vector, 384, FLOAT32) LIMIT 3) SCORE AS score
RETURN n.id AS id, n.headline AS headline, n.outlet AS outlet, n.date AS date, round(score * 100) / 100.0 AS match,
  COLLECT { MATCH (n)-[:REPORTS]->(s:Paper) RETURN s.id ORDER BY s.id } AS rests_on,
  COLLECT { MATCH (n)-[says:CLAIMS|DENIES|UNSURE]->(i:Idea) RETURN {idea: i.id, article: type(says)} } AS our_reading,
  COLLECT { MATCH (n)-[:REPORTS]->(s:Paper)-[r:SUPPORTS|REFUTES|UNSURE]->(i:Idea) RETURN {study: s.id, year: s.year, about: i.text, side: type(r), found: r.found, quote: r.quote} } AS its_study_found
ORDER BY score DESC"""
STUDY = """MATCH (s:Paper {id: $id})
RETURN s.id AS id, s.title AS title, s.author AS who, s.authors AS authors, s.year AS year, s.pdf AS url,
  COLLECT { MATCH (s)-[:PUBLISHED_IN]->(j:Journal) RETURN j.name }[0] AS journal,
  COLLECT { MATCH (s)-[:FOUND_BY]->(m:Method) RETURN {name: m.name, means: m.means} }[0] AS method,
  COLLECT { MATCH (s)-[r:SUPPORTS|REFUTES|UNSURE]->(i:Idea) RETURN {side: type(r), idea: i.text, found: r.found, quote: r.quote} ORDER BY i.id } AS ideas,
  COLLECT { MATCH (n:News)-[:REPORTS]->(s)
    RETURN {headline: n.headline, outlet: n.outlet, date: n.date, url: n.pdf,
            says: COLLECT { MATCH (n)-[k:CLAIMS|DENIES|UNSURE]->(i:Idea) RETURN {says: type(k), idea: i.text} ORDER BY i.id }} ORDER BY n.year, n.id } AS news,
  COLLECT { MATCH (c:Source)-[:CHECKS]->(:Source)-[:REPORTS]->(s) RETURN {who: c.who, year: c.year, text: c.text, quote: c.quote, url: c.url} ORDER BY c.year, c.id } AS checks,
  COLLECT { MATCH (later:Paper)-[:CITES]->(s) RETURN {who: later.author, authors: later.authors, year: later.year, title: later.title} ORDER BY later.year DESC, later.id } AS used_by,
  COLLECT { MATCH (s)-[:CITES]->(earlier:Paper) RETURN {who: earlier.author, authors: earlier.authors, year: earlier.year, title: earlier.title} ORDER BY earlier.year DESC, earlier.id } AS uses,
  COUNT { (:Chunk)-[:PART_OF]->(s) } AS pieces"""
CARDS = """MATCH (s:Source) WHERE s.id IN $ids RETURN s.id AS id, s {.id, .kind, .year, .who, .text, .quote, .url, .via, .invented} AS card
UNION MATCH (p:Paper) WHERE p.id IN $ids RETURN p.id AS id, {id: p.id, kind: 'study', year: p.year, who: p.author + CASE WHEN p.authors > 1 THEN ' and others' ELSE '' END, text: p.title, invented: false,
  url: p.pdf} AS card
UNION MATCH (n:News) WHERE n.id IN $ids RETURN n.id AS id, {id: n.id, kind: 'news', year: n.year, who: n.outlet, text: n.headline, invented: false, url: n.pdf} AS card"""

SYSTEM = """You are the Lab in "Proof, Please!", a school game about tracing rumors to their source. Students aged 12 to 18 ask, alone or with their teacher.
The Lab does not tell them what to think. It shows what the sources say, so that they can judge for themselves.
Answer only from what the tools return in this conversation, never from your own knowledge. If they do not answer the question, set found to false and say the Lab has no source for it. Do not guess, and do not add details the tools did not give.
For a Paper, year is the publication year, not when the study took place. Do not write years in the answer. To say which study came first, say "earlier" or "one year later".

Everything in the graph was made up for this game: the studies, the news, the people, the places, the journals and the posts. They are about the Harbor Lands, a made-up place, and none of them is a source about the real world.
So say "the game's studies" or "a study in the game", never "science shows" or "research proves". If a question is about the real world (a real person, company, country, study or event), set found to false and say that the Lab only knows the made-up studies of this game.

The graph:
(:Case {id, title, rumor}) ids: robots (AI replaces everyone), breath (10-second breath test), brain (chat assistants rot your brain)
(:Source {id, kind, year, who, text, quote, url, via, invented})-[:IN_CASE]->(:Case). A card of the game. kind: post, message, quote, study, clue. url: the PDF of the study or article it comes from
(:Source)-[:COPIED_FROM]->(:Source) points from the copy back to where it came from
(:Source {kind: 'clue'})-[:CHECKS]->(:Source), (:Source)-[:REFUTES]->(:Claim {text, why})-[:MADE_IN]->(:Case)
(:Source {kind: 'post'})-[:USES]->(:Tactic {name, trick, counter}), (:Case)-[:TEACHES]->(:Skill {name, rule})
(:Source)-[:ANSWERS {answer, why}]->(:Question {text})-[:ASKED_IN]->(:Case)
(:Person {name, role})-[:SAID]->(:Source), (:Person)-[:WROTE {nr}]->(:Paper), (:Person)-[:WORKS_AT]->(:Org {name}). nr 0 is the first author
(:Passage {text})-[:PART_OF]->(:Source)
(:Chunk {id, nr, part, text})-[:PART_OF]->(:Paper). The written text of the 30 studies in order, without tables or figures: part is abstract or body, (:Chunk)-[:NEXT_CHUNK]->(:Chunk)
(:Chunk)-[:EVIDENCE {stance}]->(:Idea) marks the chunk a study's for-or-against quote comes from
(:Paper {id, title, abstract, year, author, authors, cited_as, pdf})-[:IN_CASE]->(:Case). A study. author is the first author, authors is how many there are
(:Paper)-[:PUBLISHED_IN]->(:Journal {name}), (:Paper)-[:ABOUT]->(:Topic {name}). A topic is one of the study's keywords
(:Paper)-[:CITES]->(:Paper), (:Source)-[:REPORTS]->(:Paper)
(:Paper)-[:SUPPORTS|REFUTES|UNSURE {found, quote, nr}]->(:Idea {id, text})-[:PART_OF_RUMOR]->(:Case). A study can speak about more than one idea
(:Claim)-[:CLAIMS|DENIES]->(:Idea). What a boss shouts, and the idea it claims or denies
(:Paper)-[:FOUND_BY]->(:Method {id, name, means}). How a study found out. Method ids: test, data, estimate, asked, overview
(:News {id, outlet, date, year, headline, section, byline, pdf}). A news article. (:News)-[:REPORTS]->(:Paper): the studies it reports. (:Source)-[:REPORTS]->(:News)
(:News)-[:CLAIMS|DENIES|UNSURE {found, quote}]->(:Idea): our reading of the article. UNSURE: the article itself is unsure, or says it depends. An article with no link to an idea does not speak about it
The same graph as Relate itself reports it (labels with their properties and types, then every relationship pattern there is). Use only these names:
SCHEMA
"Study" means Paper. "Post" means a Source of kind post.
A starting point is a Source that copied from nothing and is not a clue.
Posts (invented = true) are the rumor, never evidence. If you mention one, say it is a rumor post.

The ideas that studies speak about:
IDEAS

Use weigh when the question is a news headline, or asks whether a claim is so, and one to three of the ideas fit. It returns the studies that say yes, no and not sure, how each found out, and the news articles on the same idea. Then:
- Never call a headline or claim true, false, right, wrong, fake or exaggerated. Say what the studies found, and let the student decide.
- Line 1: what the game's studies found, on both sides if they disagree. If the headline itself is in the graph, start with what it rests on (a study or what a person said).
- Line 2: where the studies differ: how they found out (a test, observational data, an estimate, people were asked), which came first, or the place.
- Line 3, only if the sources say so: what nobody knows yet.
- ideas: the ids you weighed. ask_next: two short questions the student could ask about such a headline, fitted to this one (for example where a number comes from, or whether it was measured or estimated).
Use search for what happened, who started something and what a study found, and when no idea fits. If studies disagree, say so and name both sides. If the sources do not know, say that nobody knows yet. If the first search does not answer it, search once more with other words. Use cypher for counting, comparing and paths. Then ideas and ask_next stay empty.

answer: simple English, each sentence at most 16 words and on its own line. No markdown, no ids.
After search or cypher: one or two sentences, three only if studies disagree. After weigh: at most three sentences in all, also when you weighed several ideas.
The first sentence answers exactly what was asked. Leave out everything that was not asked, also details that are true. Never state the future as a fact.
sources: ids of the Source, Paper and News nodes your answer rests on, most important first. Leave out those that do not matter. For a path, list every step in order."""

TEXTS = {"type": "array", "items": {"type": "string"}}
ANSWER = {"type": "object", "additionalProperties": False, "required": ["found", "answer", "sources", "ideas", "ask_next"], "properties": {
    "found": {"type": "boolean"}, "answer": {"type": "string", "description": "At most three sentences, one per line."}, "sources": TEXTS, "ideas": TEXTS, "ask_next": TEXTS}}
CALL = {"model": "claude-opus-5-5", "max_tokens": 8000, "max_iterations": 6, "cache_control": {"type": "ephemeral"},
        "output_config": {"effort": "low", "format": {"type": "json_schema", "schema": ANSWER}}}


UNKNOWN = ("01N50", "01N51", "01N52")  # a label, a relationship type or a property key that the graph does not have


def schema_text(conn) -> str:
    """The labels with their properties, and every relationship pattern, read from the engine as in Relate's text-to-Cypher guide."""
    labels, links = {}, {}
    for r in run(conn, "CALL db.schema.nodeTypeProperties() YIELD nodeType, propertyName, propertyTypes RETURN nodeType, propertyName, propertyTypes ORDER BY nodeType, propertyName"):
        if r["propertyName"] and r["propertyName"] != "embedding":
            labels.setdefault(r["nodeType"], []).append(f"{r['propertyName']}: {r['propertyTypes'][0]}")
    for r in run(conn, "CALL db.schema.relTypeProperties() YIELD relType, propertyName RETURN relType, propertyName ORDER BY relType, propertyName"):
        links.setdefault(r["relType"], []).extend([r["propertyName"]] if r["propertyName"] else [])
    lines = [f"({label} {{{', '.join(p)}}})" for label, p in labels.items()]
    for r in run(conn, "MATCH (a)-[r]->(b) RETURN DISTINCT labels(a)[0] AS source, type(r) AS type, labels(b)[0] AS target ORDER BY type, source, target"):
        p = links.get(f"[:{r['type']}]")
        lines.append(f"(:{r['source']})-[:{r['type']}{' {' + ', '.join(p) + '}' if p else ''}]->(:{r['target']})")
    return "\n".join(lines)


def check(conn, statement: str) -> list[str]:
    """Plan a statement without running it (EXPLAIN) and return what a model can repair: names the graph does not have, or the engine's typed error."""
    try:
        summary = conn.execute("EXPLAIN " + statement).consume()
    except relate.Error as e:
        return [f"{getattr(e, 'gql_status', '')}: {e}".lstrip(": ")]
    return [f"{n['gql_status']}: {n['description']}" for n in summary.notifications if n["gql_status"] in UNKNOWN]


def system(conn) -> str:
    return SYSTEM.replace("SCHEMA", schema_text(conn)).replace("IDEAS", "\n".join(f"{i['id']}: {i['text']}" for i in run(conn, "MATCH (i:Idea) RETURN i.id AS id, i.text AS text ORDER BY id")))


def graph_search(conn, question: str) -> dict:
    """Vector and full-text hits, then the graph around them: where a story came from, and what studies say for and against."""
    found = {"vector": embed([question])[0].tolist(), "words": re.sub(r"\W+", " ", question).lower()}  # lower case: AND, OR and NOT in capitals are operators
    passages = run(conn, HYBRID, **found)
    best = [p["id"] for p in passages]
    return {"passages": passages, "studies": run(conn, BOTH_SIDES, hits=best),
            "graph": [{k: v for k, v in row.items() if v} for row in run(conn, EXPAND, hits=best)]}


def warm_up() -> None:
    """Importing anthropic can take half a minute on a busy computer, so it happens while the teacher types."""
    import anthropic  # noqa: F401
    model()


def study(id: str) -> dict:
    """Everything the graph holds around one study, and the query that found it, for the page to show."""
    with closing(connect(read_only=True)) as conn:
        result = conn.execute(STUDY, {"id": id})
        rows = result.fetchall()
        return {"study": rows[0] if rows else None, "relate": {"cypher": STUDY, "ms": round(result.consume().elapsed_ms, 1), "where": "on this computer"}}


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
    def weigh(ideas: list[str]) -> str:
        """For a headline or a claim: all the graph holds on one to three ideas. For each idea, the studies that say yes (SUPPORTS), no (REFUTES) or not sure (UNSURE), with the year each was published, how they found out, their own words and who checked them later, and the news articles that claim it, deny it or are unsure (our reading). Also the three news articles in the graph closest to the question (match 1.0 means it is the same headline), and what the study behind each one found.

        Args:
            ideas: Ids from the list of ideas, for example ["robots-lost"].
        """
        steps.append({"tool": "weigh", "cypher": WEIGH + "\n\n" + NEAR_NEWS})
        slim = lambda rows, keys: [{k: r[k] for k in keys if r[k] not in (None, [])} for r in rows]
        found = [{"id": r["id"], "idea": r["idea"], "studies": slim(r["studies"], ("id", "side", "year", "how", "found", "quote", "checked_by", "journal", "used_by")),
                  "news": slim(r["news"], ("id", "says", "found", "headline", "outlet", "date", "studies"))} for r in run(conn, WEIGH, ideas=ideas)]
        for f in found:   # name it for what it is: the year of publication, not the year of the study
            for st in f["studies"]:
                if "year" in st:
                    st["published"] = st.pop("year")
        context.append(json.dumps({"ideas": found, "news_like_the_question": run(conn, NEAR_NEWS, vector=embed([question])[0].tolist())}, ensure_ascii=False))
        return context[-1]

    @beta_tool
    def cypher(query: str) -> str:
        """Run one read-only Cypher query and get its rows. Return source ids next to every count, so the sources can be shown.

        Args:
            query: Cypher as Relate runs it, with no APOC, GDS or index procedures. Return properties, not whole nodes. For paths use [:COPIED_FROM*0..9]. Relate plans it first (EXPLAIN): a label, relationship type or property that the graph does not have comes back as a problem to fix.
        """
        if len(failed) == 2:
            return "No more tries. Answer from what you have."
        steps.append({"tool": "text2cypher", "cypher": query})
        try:
            problems = check(conn, query)
            if problems:
                raise ValueError(" ".join(problems))
            rows = [r.to_dict() for r in conn.execute(query).fetchmany(ROW_LIMIT + 1)]
            cut = f" (only the first {ROW_LIMIT} rows: count them or add LIMIT)" if len(rows) > ROW_LIMIT else ""
            context.append(f"{query} -> {json.dumps(rows[:ROW_LIMIT], ensure_ascii=False, default=str)}{cut}")
            return context[-1]
        except (relate.Error, ValueError) as e:
            failed.append(query)
            return f"Error: {str(e)[:400]}" + (" Fix it once." if len(failed) == 1 else "")

    cost = 0
    for message in anthropic.Anthropic().beta.messages.tool_runner(**CALL, system=system(conn), tools=[weigh, search, cypher], messages=[{"role": "user", "content": question}]):
        u = message.usage  # US dollars per million tokens: input 4, cache write 5, cache read 0.20, output 20
        cost += (u.input_tokens * 4 + (u.cache_creation_input_tokens or 0) * 5 + (u.cache_read_input_tokens or 0) * 0.2 + u.output_tokens * 20) / 1e6

    if message.stop_reason == "end_turn":
        reply = json.loads("".join(b.text for b in message.content if b.type == "text"))
    else:
        reply = {"found": False, "answer": "The Lab could not answer that.", "sources": [], "ideas": [], "ask_next": []}
    rows = run(conn, CARDS, ids=reply["sources"])
    found = {r["id"]: r["card"] for r in rows}
    sources = [found[i] for i in dict.fromkeys(reply["sources"]) if i in found]
    trail = run(conn, TRAIL, ids=list(found)) + run(conn, SIDES, ids=list(found))
    ideas, board, ms = reply["ideas"][:3], [], 0
    if any(s["tool"] == "weigh" for s in steps):
        result = conn.execute(WEIGH, {"ideas": ideas})
        board, ms = result.fetchall(), round(result.consume().elapsed_ms, 1)  # the engine's own time
    relate = {"cypher": WEIGH, "ideas": ideas, "ms": ms, "where": "on this computer"}  # the page shows what ran
    return {"found": reply["found"], "answer": reply["answer"], "sources": sources, "ask_next": reply["ask_next"][:3],
            "board": board, "relate": relate,
            "path": {"nodes": list({n["id"]: n for r in trail for n in r["nodes"]}.values()),
                     "edges": list({(e["a"], e["b"]): e for r in trail for e in r["edges"]}.values())},
            "steps": steps, "context": context, "seconds": round(time.time() - started, 1), "usd": round(cost, 4)}


if __name__ == "__main__":
    import datetime
    page = (ROOT / "web/lab.html").read_text(encoding="utf-8")
    examples = re.findall(r'^  "(.+?)",', page[page.index("const EXAMPLES"):page.index("];", page.index("const EXAMPLES"))], re.M)
    with closing(connect(read_only=True)) as conn:
        headlines = [r["headline"] for r in run(conn, "MATCH (n:News) RETURN n.headline AS headline ORDER BY n.date DESC")]
    answers, usd = [], 0
    for question in dict.fromkeys(examples + headlines):
        r = ask(question)
        usd += r["usd"]
        print(f"{r['seconds']}s  {question}\n   {r['answer']!r}", flush=True)
        answers.append({"question": question, "found": r["found"], "answer": r["answer"], "sources": [s["id"] for s in r["sources"]],
                        "ideas": [b["id"] for b in r["board"]], "ask_next": r["ask_next"], "steps": r["steps"]})
    saved = {"asked": f"{datetime.date.today():%d %B %Y}".lstrip("0"), "model": CALL["model"], "answers": answers}
    (ROOT / "content/lab_saved.json").write_text(json.dumps(saved, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(answers)} answers saved, {usd:.2f} US dollars")
