"""Check the study quotes against the papers, then load the three game cases and the paper library into the graph."""
import json
import re

from hype import embed
from store import ROOT, STORE, connect, run

GAME = json.loads((ROOT / "content" / "cases.json").read_text(encoding="utf-8"))
PAPERS = ("2510.26787", "PMC8200551")  # both CC BY, saved as plain text in content/sources


def check_quotes() -> int:
    """Quotes from papers must appear word for word in the saved paper or its abstract."""
    flat = lambda t: re.sub(r"\s+", " ", t)
    abstracts = {p["id"]: p["abstract"] for p in json.loads((ROOT / "content" / "papers.json").read_text(encoding="utf-8"))}
    checked = 0
    for node in (n for c in GAME["cases"] for n in c["nodes"] if n.get("quote")):
        paper = next((p for p in abstracts if p in node["url"]), None)
        if paper:
            text = abstracts[paper] + ((ROOT / "content" / "sources" / f"{paper}.txt").read_text(encoding="utf-8") if paper in PAPERS else "")
            if flat(node["quote"]) not in flat(text):
                raise SystemExit(f"Not in {paper}: {node['quote']}")
            checked += 1
    return checked


def load(conn) -> None:
    run(conn, "UNWIND $steps AS s CREATE (:Step {nr: s.nr, name: s.name, learn: s.learn, goal: s.goal})", steps=GAME["steps"])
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
            if n.get("person"):
                run(conn, """
                    MATCH (s:Source {id: $id}) MERGE (p:Person {name: $name}) MERGE (o:Org {name: $org, kind: $kind})
                    MERGE (p)-[:WORKS_AT]->(o) CREATE (p)-[:SAID]->(s)""", id=n["id"], **n["person"])
        for i, r in enumerate(c["boss"]["rounds"]):
            run(conn, """
                MATCH (c:Case {id: $case}) CREATE (k:Claim {id: $case + '-' + toString($i), nr: $i, text: $claim, why: $why})-[:MADE_IN]->(c)
                WITH k MATCH (s:Source) WHERE s.id IN $cards CREATE (s)-[:REFUTES]->(k)""", case=c["id"], i=i, **r)
        for i, q in enumerate(c["questions"]):
            run(conn, """
                MATCH (c:Case {id: $case}), (s:Source {id: $card})
                CREATE (s)-[:ANSWERS {answer: $answer, why: $why}]->(:Question {id: $case + '-' + toString($i), text: $ask})-[:ASKED_IN]->(c)""",
                case=c["id"], i=i, card=q["card"], answer=q["answer"], why=q["why"], ask=q["ask"])
            run(conn, "MATCH (q:Question {id: $id}), (s:Step {nr: $step}) CREATE (q)-[:TRAINS]->(s)", id=f"{c['id']}-{i}", step=q.get("step"))


def load_papers(conn) -> None:
    """The library: papers chosen by hand, what each one found about an idea, and which paper used which."""
    read = lambda name: json.loads((ROOT / "content" / name).read_text(encoding="utf-8"))
    library, links, texts = read("library.json"), read("paper_links.json"), {p["id"]: p for p in read("papers.json")}
    nobody = {"author": None, "authors": 0, "journal": None, "cites": []}
    papers = [{**texts[id], **links.get(id, nobody), "case": case} for case, ids in library["papers"].items() for id in ids]
    for start in range(0, len(papers), 32):
        batch = papers[start:start + 32]
        rows = [{**p, "vector": v.tolist()} for p, v in zip(batch, embed([f"{p['title']}. {p['abstract']}" for p in batch]))]
        run(conn, """UNWIND $rows AS r MATCH (c:Case {id: r.case})
            CREATE (:Paper {id: r.id, year: r.year, title: r.title, abstract: r.abstract, author: r.author, authors: r.authors, journal: r.journal, embedding: vector(r.vector, 384, FLOAT32)})-[:IN_CASE]->(c)""", rows=rows)
    run(conn, "UNWIND $pairs AS p MATCH (a:Paper {id: p[0]}), (b:Paper {id: p[1]}) CREATE (a)-[:CITES]->(b)", pairs=[[a, b] for a, v in links.items() for b in v["cites"]])
    run(conn, "MATCH (s:Source), (p:Paper) WHERE s.url ENDS WITH p.id OR s.url ENDS WITH p.id + '/' CREATE (s)-[:REPORTS]->(p)")
    for idea in library["ideas"]:
        run(conn, "MATCH (c:Case {id: $case}) CREATE (:Idea {id: $id, text: $text})-[:PART_OF_RUMOR]->(c)", **idea)
        for f in idea["papers"]:
            if f["quote"] not in texts[f["id"]]["abstract"]:
                raise SystemExit(f"Not in {f['id']}: {f['quote']}")
            run(conn, f"MATCH (p:Paper {{id: $id}}), (i:Idea {{id: $idea}}) CREATE (p)-[:{f['stance']} {{found: $found, quote: $quote}}]->(i)", idea=idea["id"], **f)
    run(conn, """CREATE VECTOR INDEX paper_vector IF NOT EXISTS FOR (p:Paper) ON p.embedding
        OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")


def load_passages(conn) -> None:
    """Text for Ask the Lab: one passage for each source card, plus the full text of the two open papers, cut at sentence ends."""
    rows = [{"source": s["id"], "text": f"{s['who']} ({s['year']}): {s['text']}"} for s in run(conn, "MATCH (s:Source) RETURN s.id AS id, s.who AS who, s.year AS year, s.text AS text")]
    for source, paper in zip(("r-study", "b-study"), PAPERS):
        passages = [""]
        for sentence in re.split(r"(?<=[.?!”]) (?=[A-Z“])", (ROOT / "content" / "sources" / f"{paper}.txt").read_text(encoding="utf-8")):
            if len(passages[-1].split()) >= 70:
                passages.append("")
            passages[-1] = f"{passages[-1]} {sentence}".strip()
        rows += [{"source": source, "text": t} for t in passages]
    for start in range(0, len(rows), 32):
        batch = rows[start:start + 32]
        for i, (row, v) in enumerate(zip(batch, embed([r["text"] for r in batch])), start):
            row |= {"id": f"p{i}", "vector": v.tolist()}
    run(conn, "UNWIND $rows AS r MATCH (s:Source {id: r.source}) CREATE (:Passage {id: r.id, text: r.text, embedding: vector(r.vector, 384, FLOAT32)})-[:PART_OF]->(s)", rows=rows)
    run(conn, """CREATE VECTOR INDEX passage_vector IF NOT EXISTS FOR (p:Passage) ON p.embedding
        OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")
    run(conn, "CREATE FULLTEXT INDEX passage_text IF NOT EXISTS FOR (p:Passage) ON EACH [p.text]")
    run(conn, "CREATE FULLTEXT INDEX paper_text IF NOT EXISTS FOR (p:Paper) ON EACH [p.title, p.abstract]")


if __name__ == "__main__":
    print(check_quotes(), "study quotes match the papers word for word")
    for old in STORE.parent.glob(STORE.name + "*"):
        old.unlink()
    conn = connect()
    load(conn)
    load_papers(conn)
    load_passages(conn)
    for r in run(conn, "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY label"):
        print(r["label"], r["n"])
    for r in run(conn, "MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type"):
        print(r["type"], r["n"])
    conn.close()
