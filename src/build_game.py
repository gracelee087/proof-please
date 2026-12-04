"""Check the study quotes against the papers, then load the three game cases into the graph."""
import json
import re

from store import ROOT, STORE, connect, run

GAME = json.loads((ROOT / "content" / "cases.json").read_text(encoding="utf-8"))
PAPERS = ("PMC5820356", "PMC6751171")  # both CC BY, saved as plain text in content/sources


def check_quotes() -> int:
    """Quotes from open papers must appear word for word in the saved paper."""
    flat = lambda t: re.sub(r"\s+", " ", t)
    checked = 0
    for node in (n for c in GAME["cases"] for n in c["nodes"] if n.get("quote")):
        paper = next((p for p in PAPERS if p in node["url"]), None)
        if paper:
            text = (ROOT / "content" / "sources" / f"{paper}.txt").read_text(encoding="utf-8")
            if flat(node["quote"]) not in flat(text):
                raise SystemExit(f"Not in {paper}: {node['quote']}")
            checked += 1
    return checked


def load(conn) -> None:
    for t in GAME["tactics"]:
        run(conn, "CREATE (:Tactic {id: $id, name: $name, trick: $trick, counter: $counter})", **t)
    for c in GAME["cases"]:
        run(conn, """
            CREATE (c:Case {id: $id, nr: $nr, title: $title, rumor: $rumor})-[:TEACHES]->(:Skill {id: $power.id, name: $power.name, rule: $power.rule})""", **c)
        for n in c["nodes"]:
            run(conn, """
                MATCH (c:Case {id: $case})
                CREATE (s:Source {id: $id, kind: $kind, year: $year, who: $who, text: $text, quote: $quote, url: $url, via: $via, invented: $invented})-[:IN_CASE]->(c)
                WITH s MATCH (t:Tactic {id: $tactic}) CREATE (s)-[:USES]->(t)""",
                case=c["id"], id=n["id"], kind=n["kind"], year=n["year"], who=n["who"], text=n["text"], quote=n.get("quote"),
                url=n.get("url"), via=n.get("via"), invented=n["kind"] == "post", tactic=n.get("tactic"))
        for n in c["nodes"]:
            run(conn, "MATCH (a:Source {id: $id}) UNWIND $origins AS o MATCH (b:Source {id: o}) CREATE (a)-[:COPIED_FROM]->(b)", id=n["id"], origins=n.get("from", []))
            run(conn, "MATCH (a:Source {id: $id}), (b:Source {id: $about}) CREATE (a)-[:CHECKS]->(b)", id=n["id"], about=n.get("about"))
        for i, r in enumerate(c["boss"]["rounds"]):
            run(conn, """
                MATCH (c:Case {id: $case}), (s:Source {id: $card})
                CREATE (k:Claim {id: $case + '-' + toString($i), nr: $i, text: $claim, why: $why})-[:MADE_IN]->(c), (s)-[:REFUTES]->(k)""",
                case=c["id"], i=i, card=r["card"], claim=r["claim"], why=r["why"])


if __name__ == "__main__":
    print(check_quotes(), "study quotes match the papers word for word")
    for old in STORE.parent.glob(STORE.name + "*"):
        old.unlink()
    conn = connect()
    load(conn)
    for r in run(conn, "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY label"):
        print(r["label"], r["n"])
    for r in run(conn, "MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type"):
        print(r["type"], r["n"])
    conn.close()
