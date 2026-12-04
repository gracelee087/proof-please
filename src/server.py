"""Serve the game. The trails and the boss answers come from the Relate graph.

Run:  uv run python src/server.py     then open http://127.0.0.1:8000
"""
import json
import os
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
    return {"cases": out, "tactics": GAME["tactics"], "steps": GAME["steps"]}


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


def papers(shelf: str, words: str, journals: str = "", **_) -> dict:
    """The papers whose meaning is closest to the search words, if you like only those in journals."""
    from hype import embed
    return {"papers": ask_graph("""
        MATCH (p:Paper) SEARCH p IN (VECTOR INDEX paper_vector FOR vector($vector, 384, FLOAT32) LIMIT 250) SCORE AS score
        WITH p, score WHERE EXISTS { (p)-[:IN_CASE]->(:Case {id: $shelf}) } AND (NOT $journals OR p.journal IS NOT NULL) RETURN p.id AS id, p.year AS year, p.title AS title, p.journal AS journal ORDER BY score DESC LIMIT 4""",
        vector=embed([words])[0].tolist(), shelf=shelf, journals=bool(journals))}


def paper(id: str, **_) -> dict:
    """Who wrote it, where it was published, and who used it later."""
    return ask_graph("""
        MATCH (p:Paper {id: $id}) RETURN p.author AS author, p.authors AS authors, p.journal AS journal, p.year AS year, p.title AS title,
          COLLECT { MATCH (later:Paper)-[:CITES]->(p) RETURN later.title ORDER BY later.year DESC LIMIT 2 } AS used_by""", id=id)[0]


def hype(news: str, study: str, **_) -> dict:
    from hype import score
    return score(news, study)


def ask(question: str, **_) -> dict:
    from lab import ask as answer
    return answer(question[:500])


GET = {"cases": cases, "trace": trace, "map": rumor_map, "check": check, "judge": judge, "papers": papers, "paper": paper}
POST = {"hype": hype, "ask": ask}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(ROOT / "web"))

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
