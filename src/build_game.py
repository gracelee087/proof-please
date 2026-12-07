"""Check every quote, then load the three game cases, the made-up studies and the made-up news into the graph.

Everything in this graph is made up for the game: the 30 studies in papers/, the 12 articles in news/, their people, places,
journals and newspapers (fictional = true on their nodes), and the rumor posts. None of it is a source for anything outside the game.
Run:  uv run python src/build_game.py      No key is needed. The embedding model is in content/.
"""
import json
import re

from hype import embed
from store import ROOT, STORE, connect, run

GAME = json.loads((ROOT / "content" / "cases.json").read_text(encoding="utf-8"))
LIBRARY = json.loads((ROOT / "content" / "library.json").read_text(encoding="utf-8"))
CATALOG = json.loads((ROOT / "papers" / "catalog.json").read_text(encoding="utf-8"))
OUTLETS = json.loads((ROOT / "news" / "outlets.json").read_text(encoding="utf-8"))
CITE = re.compile(r"\[@(s-[rcb]\d\d)(:n)?\]")
SAYS = {"SUPPORTS": "CLAIMS", "REFUTES": "DENIES", "UNSURE": "UNSURE"}  # what an article says about an idea, from the idea lines of news/src
# Word search with Relate's English analyzer: it stems the stored words and the question ("test" finds "tests") and leaves out stop words.
ENGLISH = " OPTIONS {indexConfig: {`fulltext.analyzer`: 'english'}}"
CHUNK_TOKENS = 120  # the embedding model reads at most 128 tokens
flat = lambda t: re.sub(r"\s+", " ", t).strip()


def read(path):
    """A paper.md or an article: the header lines (idea lines in a list), then the text."""
    head, body = path.read_text(encoding="utf-8").split("\n---\n", 1)
    meta = {"ideas": []}
    for line in head.strip().splitlines():
        key, _, value = line.partition(":")
        if key == "idea":
            meta["ideas"].append(dict(zip(("idea", "stance", "found", "quote"), (x.strip() for x in value.split(" | ")))))
        else:
            meta[key.strip()] = value.strip()
    return meta, body


def names(authors):
    """How the papers cite each other: Surname, 'A and B', 'A, B and C', or 'A et al.'."""
    s = [a.split()[-1] for a in authors]
    return s[0] if len(s) == 1 else f"{', '.join(s[:-1])} and {s[-1]}" if len(s) <= 3 else s[0] + " et al."


def plain(text):
    """Text without markup: no table or figure markers, no heading marks, citations as the PDF prints them."""
    lines = []
    for line in text.splitlines():
        if line.strip().startswith("[["):
            continue
        line = re.sub(r"^\s*(#+ |- )", "", line)
        line = CITE.sub(lambda m: (lambda p, n: f"{n} ({p['year']})" if m.group(2) else f"({n}, {p['year']})")(PAPERS[m.group(1)], PAPERS[m.group(1)]["names"]), line)
        lines.append(line.replace("**", "").replace("*", ""))
    return "\n".join(lines)


def load_world():
    """The 30 studies and 12 articles, as the game reads them."""
    papers = {}
    for pid, meta in CATALOG.items():
        head, body = read(ROOT / "papers" / "src" / pid / "paper.md")
        authors = [re.sub(r"\s*\[.*\]$", "", a).strip() for a in head["authors"].split("; ")] if "authors" in head else [a for a, _ in meta["authors"]]
        affiliations = [a.strip() for a in head["affiliations"].split(" | ")] if "affiliations" in head else meta["affiliations"]
        places = ([[int(x) for x in re.findall(r"\d+", re.search(r"\[(.*)\]$", a).group(1))] for a in head["authors"].split("; ")]
                  if "authors" in head else [aff for _, aff in meta["authors"]])
        abstract, rest = body.split("\n# Abstract\n", 1)[-1].split("\n# ", 1) if "\n# Abstract\n" in "\n" + body else ("", body)
        papers[pid] = {**meta, "id": pid, "title": head.get("title", meta["title"]), "authors": authors, "names": names(authors),
                       "orgs": [sorted({affiliations[i - 1].rsplit(", ", 1)[-1] for i in p}) for p in places],
                       "keywords": [k.strip().lower() for k in head["keywords"].split(";")], "ideas": head["ideas"], "body": body, "abstract_md": abstract,
                       "cites": list(dict.fromkeys(m.group(1) for m in CITE.finditer(body))), "pdf": f"papers/{pid}.pdf"}
    news = {}
    for path in sorted((ROOT / "news" / "src").glob("*.md")):
        head, body = read(path)
        news[path.stem] = {**head, "id": path.stem, "outlet": OUTLETS[head["outlet"]]["name"], "year": int(re.search(r"\d{4}", head["date"]).group(0)),
                           "reports": [r.strip() for r in head["reports"].split(",") if r.strip()], "body": body, "pdf": f"news/{path.stem}.pdf"}
    return papers, news


PAPERS, NEWS = load_world()
for p in PAPERS.values():
    p["abstract"] = flat(plain(p["abstract_md"]))
    p["text"] = flat(plain(p["body"]))
for n in NEWS.values():
    n["text"] = flat(plain(n["body"]))


def check_quotes() -> int:
    """Every quote must be in the study or article it comes from, word for word: the cards' and the idea lines'."""
    checked = 0
    for c in GAME["cases"]:
        for node in (n for n in c["nodes"] if n.get("quote")):
            where = PAPERS.get(node["url"][7:-4]) if node["url"].startswith("papers/") else NEWS.get(node["url"][5:-4])
            if not where or flat(node["quote"]) not in where["text"]:
                raise SystemExit(f"{node['id']}: not in {node['url']}: {node['quote']}")
            checked += 1
    for item in [*PAPERS.values(), *NEWS.values()]:
        for i in item["ideas"]:
            if i["quote"] not in item["text"]:
                raise SystemExit(f"{item['id']} ({i['idea']}): not in the text: {i['quote']}")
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
                CREATE (s:Source {id: $id, kind: $kind, year: $year, who: $who, text: $text, quote: $quote, url: $url, via: $via, invented: $invented, fictional: true})-[:IN_CASE]->(c)
                WITH s MATCH (t:Tactic {id: $tactic}) CREATE (s)-[:USES]->(t)""",
                case=c["id"], id=n["id"], kind=n["kind"], year=n["year"], who=n["who"], text=n["text"], quote=n.get("quote"),
                url=n.get("url"), via=n.get("via"), invented=n["kind"] == "post", tactic=n.get("tactic"))
        for n in c["nodes"]:
            run(conn, "MATCH (a:Source {id: $id}) UNWIND $origins AS o MATCH (b:Source {id: o}) CREATE (a)-[:COPIED_FROM]->(b)", id=n["id"], origins=n.get("from", []))
            run(conn, "MATCH (a:Source {id: $id}), (b:Source {id: $about}) CREATE (a)-[:CHECKS]->(b)", id=n["id"], about=n.get("about"))
            if n.get("person"):
                run(conn, "MATCH (s:Source {id: $id}) MERGE (p:Person {name: $name}) SET p.fictional = true, p.role = $role CREATE (p)-[:SAID]->(s)",
                    id=n["id"], name=n["person"]["name"], role=n["person"].get("role"))
                if n["person"].get("org"):
                    run(conn, "MATCH (p:Person {name: $name}) MERGE (o:Org {name: $org}) SET o.fictional = true MERGE (p)-[:WORKS_AT]->(o)", **n["person"])
        for i, r in enumerate(c["boss"]["rounds"]):
            run(conn, """
                MATCH (c:Case {id: $case}) CREATE (k:Claim {id: $case + '-' + toString($i), nr: $i, text: $claim, why: $why})-[:MADE_IN]->(c)
                WITH k MATCH (s:Source) WHERE s.id IN $cards CREATE (s)-[:REFUTES]->(k)""", case=c["id"], i=i, claim=r["claim"], why=r["why"], cards=r["cards"])
        for i, q in enumerate(c["questions"]):
            run(conn, """
                MATCH (c:Case {id: $case}), (s:Source {id: $card})
                CREATE (s)-[:ANSWERS {answer: $answer, why: $why}]->(:Question {id: $case + '-' + toString($i), text: $ask})-[:ASKED_IN]->(c)""",
                case=c["id"], i=i, card=q["card"], answer=q["answer"], why=q["why"], ask=q["ask"])
            run(conn, "MATCH (q:Question {id: $id}), (s:Step {nr: $step}) CREATE (q)-[:TRAINS]->(s)", id=f"{c['id']}-{i}", step=q.get("step"))


def load_papers(conn) -> None:
    """The library: the 30 made-up studies, who wrote them and where, what they are about, which study cites which,
    and what each one found about an idea (its idea lines)."""
    papers = list(PAPERS.values())
    for start in range(0, len(papers), 32):
        batch = papers[start:start + 32]
        rows = [{**{k: p[k] for k in ("id", "year", "title", "abstract", "case", "journal", "volume", "pdf", "names")}, "author": p["authors"][0], "authors": len(p["authors"]),
                 "vector": v.tolist()} for p, v in zip(batch, embed([f"{p['title']}. {p['abstract']}" for p in batch]))]
        run(conn, """UNWIND $rows AS r MATCH (c:Case {id: r.case})
            CREATE (:Paper {id: r.id, year: r.year, title: r.title, abstract: r.abstract, author: r.author, authors: r.authors, cited_as: r.names, volume: r.volume, pdf: r.pdf,
                full: true, fictional: true, embedding: vector(r.vector, 384, FLOAT32)})-[:IN_CASE]->(c)""", rows=rows)
    run(conn, "UNWIND $rows AS r MATCH (p:Paper {id: r.id}) MERGE (j:Journal {name: r.journal}) SET j.fictional = true CREATE (p)-[:PUBLISHED_IN]->(j)", rows=papers)
    # Every author is a person with one institution (the made-up world has one person, one place). nr: the place in the author list.
    rows = [{"paper": p["id"], "name": a, "nr": i, "orgs": p["orgs"][i]} for p in papers for i, a in enumerate(p["authors"])]
    run(conn, """UNWIND $rows AS r MATCH (p:Paper {id: r.paper}) MERGE (a:Person {name: r.name}) SET a.fictional = true CREATE (a)-[:WROTE {nr: r.nr}]->(p)
        WITH a, r UNWIND r.orgs AS org MERGE (o:Org {name: org}) SET o.fictional = true MERGE (a)-[:WORKS_AT]->(o)""", rows=rows)
    run(conn, "UNWIND $rows AS r MATCH (p:Paper {id: r[0]}) MERGE (t:Topic {name: r[1]}) CREATE (p)-[:ABOUT]->(t)", rows=[[p["id"], k] for p in papers for k in p["keywords"]])
    run(conn, "UNWIND $pairs AS r MATCH (a:Paper {id: r[0]}), (b:Paper {id: r[1]}) CREATE (a)-[:CITES]->(b)", pairs=[[p["id"], c] for p in papers for c in p["cites"]])
    run(conn, "MATCH (s:Source), (p:Paper) WHERE s.url = p.pdf CREATE (s)-[:REPORTS]->(p)")
    run(conn, "UNWIND $rows AS m CREATE (:Method {id: m.id, name: m.name, means: m.means})", rows=LIBRARY["methods"])
    run(conn, "UNWIND $rows AS r MATCH (p:Paper {id: r.id}), (m:Method {id: r.method}) CREATE (p)-[:FOUND_BY]->(m)", rows=papers)
    for idea in LIBRARY["ideas"]:
        run(conn, "MATCH (c:Case {id: $case}) CREATE (:Idea {id: $id, text: $text})-[:PART_OF_RUMOR]->(c)", **idea)
    nr = 0  # a study can speak about more than one idea: nr keeps the order of its idea lines, so "its first idea" is the same everywhere
    for p in sorted(papers, key=lambda p: p["id"]):
        for f in p["ideas"]:
            nr += 1
            run(conn, f"MATCH (p:Paper {{id: $id}}), (i:Idea {{id: $idea}}) CREATE (p)-[:{f['stance']} {{found: $found, quote: $quote, nr: $nr}}]->(i)",
                id=p["id"], idea=f["idea"], found=f["found"], quote=f["quote"], nr=nr)
    for c in GAME["cases"]:  # what the boss shouts, tied to the idea the studies speak about: it claims the idea, or denies it
        for i, r in enumerate(c["boss"]["rounds"]):
            if r.get("idea"):
                run(conn, f"MATCH (k:Claim {{id: $claim}}), (i:Idea {{id: $idea}}) CREATE (k)-[:{r['says']}]->(i)", claim=f"{c['id']}-{i}", idea=r["idea"])
    run(conn, """CREATE VECTOR INDEX paper_vector IF NOT EXISTS FOR (p:Paper) ON p.embedding
        OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")


def load_news(conn) -> None:
    """The 12 made-up articles: the studies each one reports (REPORTS), and what it says about an idea: CLAIMS, DENIES, or UNSURE
    when the article itself is unsure or says it depends. An article that does not speak about an idea has no link to it.
    These links are our reading, written in the idea lines of news/src."""
    rows = [{**{k: n[k] for k in ("id", "outlet", "date", "year", "headline", "section", "byline", "pdf", "reports")}, "vector": v.tolist()}
            for n, v in zip(NEWS.values(), embed([n["headline"] for n in NEWS.values()]))]
    run(conn, """UNWIND $rows AS r CREATE (:News {id: r.id, outlet: r.outlet, date: r.date, year: r.year, headline: r.headline, section: r.section, byline: r.byline, pdf: r.pdf,
        fictional: true, embedding: vector(r.vector, 384, FLOAT32)})""", rows=rows)
    run(conn, "UNWIND $rows AS r MATCH (n:News {id: r.id}) UNWIND r.reports AS s MATCH (p:Paper {id: s}) CREATE (n)-[:REPORTS]->(p)", rows=rows)
    run(conn, "MATCH (s:Source), (n:News) WHERE s.url = n.pdf CREATE (s)-[:REPORTS]->(n)")
    for n in NEWS.values():
        for f in n["ideas"]:
            run(conn, f"MATCH (n:News {{id: $id}}), (i:Idea {{id: $idea}}) CREATE (n)-[:{SAYS[f['stance']]} {{found: $found, quote: $quote}}]->(i)",
                id=n["id"], idea=f["idea"], found=f["found"], quote=f["quote"])
    run(conn, """CREATE VECTOR INDEX news_vector IF NOT EXISTS FOR (n:News) ON n.embedding
        OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")


def load_passages(conn) -> None:
    """Text for Ask the Lab: one passage for each source card. The papers' own text is in chunks (load_chunks)."""
    rows = [{"source": s["id"], "text": f"{s['who']} ({s['year']}): {s['text']}"} for s in run(conn, "MATCH (s:Source) RETURN s.id AS id, s.who AS who, s.year AS year, s.text AS text")]
    for start in range(0, len(rows), 32):
        batch = rows[start:start + 32]
        for i, (row, v) in enumerate(zip(batch, embed([r["text"] for r in batch])), start):
            row |= {"id": f"p{i}", "vector": v.tolist()}
    run(conn, "UNWIND $rows AS r MATCH (s:Source {id: r.source}) CREATE (:Passage {id: r.id, text: r.text, embedding: vector(r.vector, 384, FLOAT32)})-[:PART_OF]->(s)", rows=rows)
    run(conn, """CREATE VECTOR INDEX passage_vector IF NOT EXISTS FOR (p:Passage) ON p.embedding
        OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")
    run(conn, "CREATE FULLTEXT INDEX passage_text IF NOT EXISTS FOR (p:Passage) ON EACH [p.text]" + ENGLISH)
    run(conn, "CREATE FULLTEXT INDEX paper_text IF NOT EXISTS FOR (p:Paper) ON EACH [p.title, p.abstract]" + ENGLISH)


def chunk(text: str, count) -> list[str]:
    """Whole sentences, at most CHUNK_TOKENS each. A sentence that is too long on its own is cut between words."""
    pieces = []
    for sentence in re.split(r"(?<=[.?!”]) (?=[A-Z“])", re.sub(r"\s+", " ", text).strip()):
        words = sentence.split()
        while count(" ".join(words)) > CHUNK_TOKENS:
            n = len(words)
            while n > 1 and count(" ".join(words[:n])) > CHUNK_TOKENS:
                n = n * 3 // 4
            pieces.append(" ".join(words[:n]))
            words = words[n:]
        pieces.append(" ".join(words))
    chunks = [""]
    for p in pieces:
        if chunks[-1] and count(f"{chunks[-1]} {p}") > CHUNK_TOKENS:
            chunks.append("")
        chunks[-1] = f"{chunks[-1]} {p}".strip()
    return [c for c in chunks if c]


def load_chunks(conn) -> None:
    """The 30 studies as a lexical graph: their whole text in chunks, in reading order, each with its own vector.
    Each for-or-against link gets the chunk its quote comes from (EVIDENCE), so you can go and read it."""
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(ROOT / "content" / "hype_tokenizer.json"))
    tok.no_truncation()
    tok.no_padding()
    count = lambda t: len(tok.encode(t).ids)
    rows = []
    for p in PAPERS.values():
        rest = p["body"].split("\n# Abstract\n", 1)[-1][len(p["abstract_md"]):]
        parts = [("abstract", t) for t in chunk(p["abstract"], count)] + [("body", t) for t in chunk(plain(rest), count)]
        rows += [{"id": f"{p['id']}#{nr}", "paper": p["id"], "nr": nr, "part": part, "text": text} for nr, (part, text) in enumerate(parts)]
    for start in range(0, len(rows), 64):
        batch = rows[start:start + 64]
        for row, v in zip(batch, embed([r["text"] for r in batch])):
            row["vector"] = v.tolist()
        run(conn, """UNWIND $rows AS r MATCH (p:Paper {id: r.paper})
            CREATE (:Chunk {id: r.id, nr: r.nr, part: r.part, text: r.text, embedding: vector(r.vector, 384, FLOAT32)})-[:PART_OF]->(p)""", rows=batch)
    pairs = [{"a": a["id"], "b": b["id"]} for a, b in zip(rows, rows[1:]) if a["paper"] == b["paper"]]
    run(conn, "UNWIND $pairs AS r MATCH (a:Chunk {id: r.a}), (b:Chunk {id: r.b}) CREATE (a)-[:NEXT_CHUNK]->(b)", pairs=pairs)
    run(conn, """CREATE VECTOR INDEX chunk_vector IF NOT EXISTS FOR (c:Chunk) ON c.embedding
        OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}""")
    run(conn, "CREATE FULLTEXT INDEX chunk_text IF NOT EXISTS FOR (c:Chunk) ON EACH [c.text]" + ENGLISH)
    links = run(conn, """MATCH (p:Paper)-[r:SUPPORTS|REFUTES|UNSURE]->(i:Idea)
        RETURN p.id AS paper, i.id AS idea, type(r) AS stance, r.quote AS quote, r.nr AS nr ORDER BY paper, nr""")
    for link in links:
        home = next((r["id"] for r in rows if r["paper"] == link["paper"] and flat(link["quote"]) in r["text"]), None)
        if not home:
            raise SystemExit(f"No chunk holds the quote of {link['paper']}: {link['quote']}")
        run(conn, "MATCH (c:Chunk {id: $chunk}), (i:Idea {id: $idea}) CREATE (c)-[:EVIDENCE {stance: $stance, nr: $nr}]->(i)", chunk=home, **{k: link[k] for k in ("idea", "stance", "nr")})
    print(len(rows), "chunks from", len({r["paper"] for r in rows}), "papers,", len(links), "quotes linked to their chunk")


if __name__ == "__main__":
    print(check_quotes(), "quotes match the made-up studies and articles word for word")
    for old in STORE.parent.glob(STORE.name + "*"):
        old.unlink()
    conn = connect()
    load(conn)
    load_papers(conn)
    load_news(conn)
    load_passages(conn)
    load_chunks(conn)
    for r in run(conn, "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS n ORDER BY label"):
        print(r["label"], r["n"])
    for r in run(conn, "MATCH ()-[r]->() RETURN type(r) AS type, count(*) AS n ORDER BY type"):
        print(r["type"], r["n"])
    conn.close()
