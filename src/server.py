"""Serve the game. The trails and the boss answers come from the Relate graph.

Run:  uv run python src/server.py     then open http://127.0.0.1:8000
"""
import json
import os
import re
import traceback
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit

from build_game import GAME
from store import ROOT, connect, run

CARD = "{.id, .kind, .year, .who, .text, .quote, .url, .via, .invented}"


def ask_graph(cypher: str, **params) -> list[dict]:
    """A Relate connection belongs to one thread, so every request opens its own."""
    conn = connect(read_only=True)
    try:
        return run(conn, cypher, **params)
    finally:
        conn.close()


def cases(**_) -> dict:
    """What the game needs to draw a level. The answers stay in the graph."""
    out = []
    for c in GAME["cases"]:
        boss = {"name": c["boss"]["name"], "claims": [r["claim"] for r in c["boss"]["rounds"]]}
        out.append({**{k: c[k] for k in ("id", "nr", "title", "district", "rumor", "brief", "truth", "power", "hoot", "hype", "search")}, "boss": boss, "nodes": c["nodes"],
                    "questions": [{k: q.get(k) for k in ("ask", "options", "card", "at", "step")} for q in c["questions"]]})
    reads = ask_graph("MATCH (s:Source)-[:REPORTS]->(p:Paper) WHERE EXISTS { (p)<-[:PART_OF]-(:Chunk)-[:EVIDENCE]->() } RETURN s.id AS card, p.id AS paper")
    return {"cases": out, "tactics": GAME["tactics"], "steps": GAME["steps"], "reads": {r["card"]: r["paper"] for r in reads}}


def trace(node: str, **_) -> dict:
    """Follow the copies from one post back to every starting point."""
    rows = ask_graph(f"""
        MATCH p = (:Source {{id: $node}})-[:COPIED_FROM*0..8]->(root:Source)
        WHERE NOT EXISTS {{ (root)-[:COPIED_FROM]->(:Source) }}
        RETURN [n IN nodes(p) | n {CARD}] AS path ORDER BY length(p)""", node=node)
    return {"paths": [r["path"] for r in rows]}


def rumor_map(case: str, **_) -> dict:
    """The whole rumor: every copy, and how few starting points are left."""
    nodes = ask_graph(f"""
        MATCH (s:Source)-[:IN_CASE]->(:Case {{id: $case}})
        OPTIONAL MATCH (s)-[:USES]->(t:Tactic)
        RETURN s {CARD} AS source, t.name AS tactic, EXISTS {{ (s)-[:COPIED_FROM]->(:Source) }} AS copied ORDER BY s.id""", case=case)
    edges = ask_graph("""
        MATCH (:Case {id: $case})<-[:IN_CASE]-(a:Source)-[r:COPIED_FROM|CHECKS]->(b:Source)
        RETURN a.id AS a, b.id AS b, type(r) AS type""", case=case)
    roots = [n["source"]["id"] for n in nodes if not n["copied"] and n["source"]["kind"] != "clue"]
    return {"nodes": [{**n["source"], "tactic": n["tactic"]} for n in nodes], "edges": edges, "roots": roots}


def check(case: str, round: str, card: str, **_) -> dict:
    """Boss fight: is there a REFUTES path from this card to the boss's claim?"""
    rows = ask_graph("MATCH (:Source {id: $card})-[:REFUTES]->(k:Claim {id: $claim}) RETURN k.why AS why", card=card, claim=f"{case}-{round}")
    return {"ok": bool(rows), "why": rows[0]["why"] if rows else ""}


def judge(case: str, nr: str, answer: str, **_) -> dict:
    """The evidence card knows the answer: it sits on the ANSWERS relationship."""
    a = ask_graph("MATCH (:Source)-[a:ANSWERS]->(:Question {id: $id}) RETURN a.answer AS answer, a.why AS why", id=f"{case}-{nr}")[0]
    return {"ok": a["answer"] == answer, **a}


def papers(shelf: str, words: str, **_) -> dict:
    """The made-up papers of this case whose meaning is closest to the search words."""
    from hype import embed
    return {"papers": ask_graph("""
        MATCH (p:Paper) SEARCH p IN (VECTOR INDEX paper_vector FOR vector($vector, 384, FLOAT32) LIMIT 250) SCORE AS score
        WITH p, score WHERE EXISTS { (p)-[:IN_CASE]->(:Case {id: $shelf}) }
        RETURN p.id AS id, p.year AS year, p.title AS title, COLLECT { MATCH (p)-[:PUBLISHED_IN]->(j:Journal) RETURN j.name }[0] AS journal ORDER BY score DESC LIMIT 4""",
        vector=embed([words])[0].tolist(), shelf=shelf)}


def paper(id: str, **_) -> dict:
    """Who wrote it and where they work, where it was published, what it is about, and who used it later. The place and the topic
    come with the other studies there: same place, or the keyword it shares with the most other studies."""
    return ask_graph("""
        MATCH (p:Paper {id: $id}) RETURN p.author AS author, p.authors AS authors, p.year AS year, p.title AS title, p.pdf AS pdf,
          COLLECT { MATCH (p)-[:PUBLISHED_IN]->(j:Journal) RETURN j.name }[0] AS journal,
          COLLECT { MATCH (:Person {name: p.author})-[:WORKS_AT]->(o:Org)
                    RETURN {name: o.name, others: COLLECT { MATCH (o)<-[:WORKS_AT]-(:Person)-[:WROTE]->(q:Paper) WHERE q <> p RETURN DISTINCT q.title }} ORDER BY o.name }[0] AS place,
          COLLECT { MATCH (p)-[:ABOUT]->(t:Topic) WITH t, COLLECT { MATCH (t)<-[:ABOUT]-(o:Paper) WHERE o <> p RETURN o.title } AS others WHERE size(others) > 0
                    RETURN {name: t.name, others: others} ORDER BY size(others) DESC, t.name }[0] AS topic,
          COLLECT { MATCH (later:Paper)-[:CITES]->(p) RETURN later.title ORDER BY later.year DESC LIMIT 2 } AS used_by""", id=id)[0]


READ_AROUND = 3  # how far the player can read before and after the quote (the website carries only these chunks)


def read(paper: str, nr: str = "", **_) -> dict:
    """Step 4: the study itself. Start at the chunk the for-or-against quote comes from, and follow NEXT_CHUNK a little way.
    A study can speak about more than one idea. Then the first idea counts, here and in crosscheck."""
    return ask_graph("""
        MATCH (p:Paper {id: $paper})<-[:PART_OF]-(home:Chunk)-[e:EVIDENCE]->(:Idea)
        WITH p, home, e ORDER BY e.nr LIMIT 1
        WITH p, home, coalesce(toInteger($nr), home.nr) AS want
        MATCH (c:Chunk)-[:PART_OF]->(p) WHERE c.nr = home.nr OR (c.nr = want AND abs(want - home.nr) <= $around)
        WITH p, home, c ORDER BY CASE WHEN c.nr = want THEN 0 ELSE 1 END LIMIT 1
        RETURN p.id AS id, p.title AS title, c.nr AS nr, c.part AS part, c.text AS text, c.nr = home.nr AS home,
          p.pdf AS pdf,
          COLLECT { MATCH (p)-[r:SUPPORTS|REFUTES|UNSURE]->(:Idea) RETURN r.quote ORDER BY r.nr }[0] AS quote,
          COLLECT { MATCH (b:Chunk)-[:NEXT_CHUNK]->(c) WHERE b.nr >= home.nr - $around RETURN b.nr }[0] AS before,
          COLLECT { MATCH (c)-[:NEXT_CHUNK]->(a:Chunk) WHERE a.nr <= home.nr + $around RETURN a.nr }[0] AS after""",
        paper=paper, nr=nr, around=READ_AROUND)[0]


def crosscheck(paper: str, **_) -> dict:
    """After one study: what do the other studies on the same idea say?"""
    return ask_graph("""
        MATCH (p:Paper {id: $paper})-[r:SUPPORTS|REFUTES|UNSURE]->(i:Idea)
        WITH p, r, i ORDER BY r.nr LIMIT 1
        RETURN i.text AS idea, type(r) AS side, r.found AS found,
          COLLECT { MATCH (o:Paper)-[s:SUPPORTS|REFUTES|UNSURE]->(i) WHERE o <> p
                    RETURN {id: o.id, title: o.title, year: o.year, side: type(s), found: s.found, full: o.full} AS other
                    ORDER BY o.year DESC } AS others""",
        paper=paper)[0]


def chain(case: str, **_) -> dict:
    """After the boss: each claim, the idea it claims or denies, and how many studies say yes, no or not sure about that idea."""
    return {"claims": ask_graph("""
        MATCH (k:Claim)-[:MADE_IN]->(:Case {id: $case})
        RETURN k.text AS claim,
          COLLECT { MATCH (k)-[says:CLAIMS|DENIES]->(i:Idea)
                    RETURN {says: type(says), idea: i.text, yes: COUNT { (:Paper)-[:SUPPORTS]->(i) }, no: COUNT { (:Paper)-[:REFUTES]->(i) }, unsure: COUNT { (:Paper)-[:UNSURE]->(i) }} }[0] AS about,
          COLLECT { MATCH (s:Source)-[:REFUTES]->(k) RETURN s.who ORDER BY s.id } AS cards ORDER BY k.nr""", case=case)}


def ask(question: str, **_) -> dict:
    from lab import ask as answer
    return answer(question[:500])


def study(id: str, **_) -> dict:
    from lab import study as around
    return around(id)


GET = {"study": study, "cases": cases, "trace": trace, "map": rumor_map, "check": check, "judge": judge, "papers": papers, "paper": paper, "read": read, "crosscheck": crosscheck, "chain": chain}
POST = {"ask": ask}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(ROOT / "web"))

    def translate_path(self, path: str) -> str:
        """The made-up studies and articles are PDFs in papers/ and news/, next to web/."""
        url = urlsplit(path).path
        if re.fullmatch(r"/(papers|news)/[a-z0-9-]+\.pdf", url):
            return str(ROOT / url.lstrip("/"))
        return super().translate_path(path)

    def reply(self, table: dict, args: dict) -> None:
        name = urlsplit(self.path).path.removeprefix("/api/")
        try:
            body, status = table[name](**args), 200
        except (KeyError, TypeError) as e:
            body, status = {"error": f"bad request: {e}"}, 400
        except Exception:
            traceback.print_exc()
            body, status = {"error": "Something broke on the server."}, 500
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.startswith("/api/"):
            self.reply(GET, dict(parse_qsl(url.query)))
        else:
            super().do_GET()

    def do_POST(self):
        self.reply(POST, json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or "{}"))

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Proof, Please! is running on http://127.0.0.1:{port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
