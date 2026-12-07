"""Make the website version of the game in site/. It needs no server: Relate runs in the browser.

Run:  uv run python src/build_site.py
"""
import ast
import io
import json
import shutil
import tarfile
from urllib.request import urlopen

import lab
import server
from build_game import ENGLISH
from hype import embed
from store import ROOT, connect, run

SITE = ROOT / "site"
ENGINE = "https://registry.npmjs.org/@relate/relate-wasm/-/relate-wasm-1.5.0.tgz"
LICENCES = "https://raw.githubusercontent.com/relatedb/relate/main/"
CASES = server.GAME["cases"]
WORDS = [index + ENGLISH for index in (
    "CREATE FULLTEXT INDEX passage_text FOR (p:Passage) ON EACH [p.text]", "CREATE FULLTEXT INDEX paper_text FOR (p:Paper) ON EACH [p.title, p.abstract]",
    "CREATE FULLTEXT INDEX chunk_text FOR (c:Chunk) ON EACH [c.text]", "CREATE FULLTEXT INDEX news_text FOR (n:News) ON EACH [n.headline]")]
BROWSER = """

This copy of the graph runs in a web browser. It holds the chunks around each study's quote, not whole papers.
It has no embeddings: search and news_like_the_question match words, not meaning, and there is no match score."""
NOTE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<link rel="icon" href="data:,">
<style>
@font-face {{ font-family: Pixelify; src: url(PixelifySans.ttf); }}
body {{ margin: 0; min-height: 100vh; display: grid; place-content: center; gap: 1em; padding: 1em; text-align: center; background: #17172b; color: #fff; font: 1.3rem Pixelify, sans-serif; }}
h1 {{ margin: 0; color: #ffd23f; }} p {{ margin: 0; max-width: 34em; }} a {{ color: #36f1cd; }}
</style>
<h1>{name}</h1>
<p>{text}</p>
<p>It needs a server, so it does not run on this website. You can <a href="https://github.com/gracelee087/proof-please#setup-and-run">run it on your own computer</a>.</p>
<p><a href="./">Back to the game</a></p>
</html>
"""


def queries() -> dict:
    """The Cypher that each function in server.py sends, so that it is written only once."""
    sent, real = [], server.ask_graph
    server.ask_graph = lambda cypher, **params: sent.append(cypher) or real(cypher, **params)
    case, found = CASES[0], {}
    calls = {"trace": {"node": case["nodes"][0]["id"]}, "map": {"case": case["id"]}, "check": {"case": case["id"], "round": "0", "card": ""},
             "judge": {"case": case["id"], "nr": "0", "answer": ""}, "papers": {"shelf": case["id"], "words": "x"}, "paper": {"id": case["search"]["paper"]},
             "read": {"paper": case["search"]["paper"]}, "crosscheck": {"paper": case["search"]["paper"]}, "chain": {"case": case["id"]}}
    for name, args in calls.items():
        sent.clear()
        server.GET[name](**args)
        found[name] = list(sent)
    server.ask_graph = real
    return found


def ask_the_lab() -> tuple[dict, dict]:
    """What Ask the Lab needs in the browser (src/site_lab.js), taken from src/lab.py so that it is written only once:
    its Cypher, and the prompt, the call, the tools (from their docstrings) and the saved answers. Search has no embeddings here, only words."""
    kinds, tools = {"str": {"type": "string"}, "list[str]": {"type": "array", "items": {"type": "string"}}}, {}
    for f in ast.walk(ast.parse((ROOT / "src/lab.py").read_text(encoding="utf-8"))):
        if isinstance(f, ast.FunctionDef) and any(getattr(d, "id", "") == "beta_tool" for d in f.decorator_list):
            text, args = ast.get_docstring(f).split("Args:")
            arg = f.args.args[0]
            tools[f.name] = {"name": f.name, "description": text.strip(), "inputSchema": {"type": "object", "required": [arg.arg], "properties": {
                arg.arg: {**kinds[ast.unparse(arg.annotation)], "description": args.split(":", 1)[1].strip()}}}}
    near = lab.NEAR_NEWS.replace("VECTOR INDEX news_vector FOR vector($vector, 384, FLOAT32)", "FULLTEXT INDEX news_text FOR $words").replace(" round(score * 100) / 100.0 AS match,", "")
    assert "news_text" in near and " AS match" not in near
    search = lab.hybrid([b for b in lab.BRANCHES if "FULLTEXT" in b[2]])  # the same statement, with the word searches only
    saved = json.loads((ROOT / "content/lab_saved.json").read_text(encoding="utf-8"))
    conn = connect(read_only=True)
    prompt = lab.system(conn) + BROWSER
    conn.close()
    return ({"weigh": [lab.WEIGH], "near_news": [near], "cards": [lab.CARDS], "trail": [lab.TRAIL], "sides": [lab.SIDES], "expand": [lab.EXPAND], "both": [lab.BOTH_SIDES], "search": [search], "study": [lab.STUDY]},
            {"system": prompt, "call": lab.CALL, "tools": [tools[name] for name in ("weigh", "search", "cypher")],
             "asked": saved["asked"], "saved": saved["answers"]})


def graph() -> dict:
    """Everything except the chunks the reading screen cannot reach. Of the embeddings, only those of the papers."""
    conn = connect(read_only=True)
    keep = run(conn, """MATCH (home:Chunk)-[:EVIDENCE]->(), (home)-[:PART_OF]->(p:Paper)
        MATCH (c:Chunk)-[:PART_OF]->(p) WHERE abs(c.nr - home.nr) <= $around RETURN collect(DISTINCT c.id) AS ids""", around=server.READ_AROUND)[0]["ids"]
    nodes, links = {}, {}
    for r in run(conn, "MATCH (n) WHERE NOT n:Chunk OR n.id IN $keep RETURN elementId(n) AS key, labels(n)[0] AS label, n{.*, embedding: null} AS p ORDER BY id(n)", keep=keep):
        nodes.setdefault(r["label"], []).append({"key": r["key"], "p": {k: v for k, v in r["p"].items() if v is not None}})
    for r in run(conn, """MATCH (a)-[r]->(b) WHERE (NOT a:Chunk OR a.id IN $keep) AND (NOT b:Chunk OR b.id IN $keep)
        RETURN elementId(a) AS a, type(r) AS type, elementId(b) AS b, properties(r) AS p ORDER BY id(r)""", keep=keep):
        links.setdefault(r.pop("type"), []).append(r)
    vectors = run(conn, "MATCH (p:Paper) RETURN p.id AS id, toFloatList(p.embedding) AS vector")
    conn.close()
    return {"nodes": nodes, "links": links, "vectors": vectors,
            "index": ["CREATE VECTOR INDEX paper_vector FOR (p:Paper) ON p.embedding OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}", *WORDS]}


if __name__ == "__main__":
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(ROOT / "web", SITE)
    for folder in ("papers", "news"):   # the made-up studies and articles, which the game opens as PDFs
        (SITE / folder).mkdir()
        for pdf in (ROOT / folder).glob("*.pdf"):
            shutil.copy(pdf, SITE / folder)
    for name in ("site.js", "site_graph.js", "site_worker.js", "site_lab.js", "anthropic.mjs", "anthropic.LICENSE"):
        shutil.copy(ROOT / "src" / name, SITE)
    with tarfile.open(fileobj=io.BytesIO(urlopen(ENGINE).read())) as engine:
        engine.extractall(SITE / "relate", filter="data")
    for f in (SITE / "relate/package").iterdir():
        shutil.move(f, SITE / "relate")
    (SITE / "relate/package").rmdir()
    for name in ("LICENSE", "THIRDPARTY-NOTICES.md"):
        (SITE / "relate" / name).write_bytes(urlopen(LICENCES + name).read())
    words = {w: embed([w])[0].tolist() for c in CASES if c["search"].get("paper") for w in c["search"]["options"]}
    lab_queries, lab_page = ask_the_lab()
    data = {**graph(), "queries": {**queries(), **lab_queries}, "lab": lab_page, "cases": server.cases(), "words": words, "around": server.READ_AROUND}
    (SITE / "graph.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for name, scripts in (("index.html", '<script src="site.js"></script>'), ("lab.html", '<script src="site_lab.js"></script>\n<script src="site.js"></script>')):
        page = (SITE / name).read_text(encoding="utf-8")
        (SITE / name).write_text(page.replace('<script src="art.js">', scripts + '\n<script src="art.js">'), encoding="utf-8")
    (SITE / ".nojekyll").touch()
    print("The website is in", SITE)
