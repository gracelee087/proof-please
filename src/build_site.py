"""Make the website version of the game in site/. It needs no server: Relate runs in the browser.

Run:  uv run python src/build_site.py
"""
import io
import json
import shutil
import tarfile
from urllib.request import urlopen

import server
from hype import embed, score
from store import ROOT, connect, run

SITE = ROOT / "site"
ENGINE = "https://registry.npmjs.org/@relate/relate-wasm/-/relate-wasm-1.5.0.tgz"
LICENCES = "https://raw.githubusercontent.com/relatedb/relate/main/"
CASES = server.GAME["cases"]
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
<p>It needs a server, so it does not run on this website. You can <a href="https://github.com/gracelee087/proof-please#setup-and-run">run it on your own computer</a> or <a href="https://youtu.be/-yWsXa6C8jI">see it in the video</a>.</p>
<p><a href="./">Back to the game</a></p>
</html>
"""


def queries() -> dict:
    """The Cypher that each function in server.py sends, so that it is written only once."""
    sent, real = [], server.ask_graph
    server.ask_graph = lambda cypher, **params: sent.append(cypher) or real(cypher, **params)
    case, found = CASES[0], {}
    calls = {"trace": {"node": case["nodes"][0]["id"]}, "map": {"case": case["id"]}, "check": {"case": case["id"], "round": "0", "card": ""},
             "judge": {"case": case["id"], "nr": "0", "answer": ""}, "papers": {"shelf": case["id"], "words": "x"}, "paper": {"id": case["search"]["paper"]}}
    for name, args in calls.items():
        sent.clear()
        server.GET[name](**args)
        found[name] = list(sent)
    server.ask_graph = real
    return found


def graph() -> dict:
    """Everything except the text passages, which only Ask the Lab uses."""
    conn = connect(read_only=True)
    nodes, links = {}, {}
    for r in run(conn, "MATCH (n) WHERE NOT n:Passage RETURN elementId(n) AS key, labels(n)[0] AS label, n{.*, embedding: null} AS p ORDER BY id(n)"):
        nodes.setdefault(r["label"], []).append({"key": r["key"], "p": {k: v for k, v in r["p"].items() if v is not None}})
    for r in run(conn, "MATCH (a)-[r]->(b) WHERE NOT a:Passage RETURN elementId(a) AS a, type(r) AS type, elementId(b) AS b, properties(r) AS p ORDER BY id(r)"):
        links.setdefault(r.pop("type"), []).append(r)
    vectors = run(conn, "MATCH (p:Paper) RETURN p.id AS id, toFloatList(p.embedding) AS vector")
    conn.close()
    return {"nodes": nodes, "links": links, "vectors": vectors,
            "index": "CREATE VECTOR INDEX paper_vector FOR (p:Paper) ON p.embedding OPTIONS {indexConfig: {`vector.dimensions`: 384, `vector.similarity_function`: 'cosine'}}"}


if __name__ == "__main__":
    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(ROOT / "web", SITE)
    shutil.copy(ROOT / "src/site.js", SITE)
    with tarfile.open(fileobj=io.BytesIO(urlopen(ENGINE).read())) as engine:
        engine.extractall(SITE / "relate", filter="data")
    for f in (SITE / "relate/package").iterdir():
        shutil.move(f, SITE / "relate")
    (SITE / "relate/package").rmdir()
    for name in ("LICENSE", "THIRDPARTY-NOTICES.md"):
        (SITE / "relate" / name).write_bytes(urlopen(LICENCES + name).read())
    words = {w: embed([w])[0].tolist() for c in CASES if c["search"].get("paper") for w in c["search"]["options"]}
    hype = {h: score(h, c["hype"]["source"]) for c in CASES for h in c["hype"]["headlines"]}
    data = {**graph(), "queries": queries(), "cases": server.cases(), "words": words, "hype": hype}
    (SITE / "graph.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    page = (SITE / "index.html").read_text(encoding="utf-8")
    (SITE / "index.html").write_text(page.replace('<script src="art.js">', '<script src="site.js"></script>\n<script src="art.js">'), encoding="utf-8")
    (SITE / "lab.html").write_text(NOTE.format(name="Ask the Lab", text="A chatbot for teachers. It answers questions with real sources."), encoding="utf-8")
    (SITE / "hype.html").write_text(NOTE.format(name="Match Meter", text="It shows how close a headline is to a study."), encoding="utf-8")
    (SITE / ".nojekyll").touch()
    print("The website is in", SITE)
