"""Exercise the local game API against the checked-in cases and Relate store.

Run: uv run python src/test_game.py
No external service or API key is used. The HTTP server binds an ephemeral local port.
"""
import json
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

from server import Handler, ask_graph

ROOT = Path(__file__).resolve().parent.parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    game = json.loads((ROOT / "content" / "cases.json").read_text(encoding="utf-8"))
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{httpd.server_port}/api/"
    calls = 0

    def get(endpoint, **params):
        nonlocal calls
        url = base + endpoint + ("?" + urlencode(params) if params else "")
        with urlopen(url, timeout=30) as response:
            require(response.status == 200, f"{url}: HTTP {response.status}")
            value = json.load(response)
        calls += 1
        return value

    try:
        api_cases = get("cases")
        require([c["id"] for c in api_cases["cases"]] == [c["id"] for c in game["cases"]], "case list differs")
        require(api_cases["steps"] == game["steps"], "step descriptions differ from cases.json")
        graph_steps = ask_graph("MATCH (s:Step) RETURN s.nr AS nr, s.name AS name, s.learn AS learn, s.goal AS goal ORDER BY nr")
        require(graph_steps == sorted(game["steps"], key=lambda s: s["nr"]), "graph step descriptions differ from cases.json; rebuild the graph")
        questions = rounds = traces = checks = 0
        for case in game["cases"]:
            cid = case["id"]
            nodes = {n["id"]: n for n in case["nodes"]}
            api_case = next(c for c in api_cases["cases"] if c["id"] == cid)
            require(api_case["title"] == case["title"] and api_case["rumor"] == case["rumor"], f"{cid}: case description differs")
            mapped = get("map", case=cid)
            mapped_nodes = {n["id"]: n for n in mapped["nodes"]}
            require(set(mapped_nodes) == set(nodes), f"{cid}: map nodes differ")
            expected_edges = {(n["id"], target, "COPIED_FROM") for n in nodes.values() for target in n.get("from", [])}
            expected_edges |= {(n["id"], n["about"], "CHECKS") for n in nodes.values() if n.get("about")}
            require({(e["a"], e["b"], e["type"]) for e in mapped["edges"]} == expected_edges, f"{cid}: map relationships differ")
            expected_roots = {n["id"] for n in nodes.values() if not n.get("from") and n["kind"] != "clue"}
            require(set(mapped["roots"]) == expected_roots, f"{cid}: map roots differ")

            def paths(node, seen=()):
                require(node in nodes and node not in seen and len(seen) <= 8, f"{cid}: invalid or cyclic source path at {node}")
                origins = nodes[node].get("from", [])
                return [(node,)] if not origins else [(node,) + p for origin in origins for p in paths(origin, seen + (node,))]

            for node in nodes:
                actual = get("trace", node=node)["paths"]
                actual_paths = {tuple(part["id"] for part in path) for path in actual}
                require(actual_paths == set(paths(node)), f"{cid}/{node}: trace paths differ")
                traces += 1
            for nr, q in enumerate(case["questions"]):
                require(q["answer"] in q["options"] and any(o != q["answer"] for o in q["options"]), f"{cid}/{nr}: question needs right and wrong choices")
                for option in q["options"]:
                    result = get("judge", case=cid, nr=nr, answer=option)
                    require(result == {"ok": option == q["answer"], "answer": q["answer"], "why": q["why"]}, f"{cid}/{nr}: question judged incorrectly for {option!r}")
                questions += 1
            for nr, round_ in enumerate(case["boss"]["rounds"]):
                require(round_["cards"] and set(round_["cards"]) < set(nodes), f"{cid}/{nr}: needs right and wrong cards")
                for card in nodes:
                    result = get("check", case=cid, round=nr, card=card)
                    expected = card in round_["cards"]
                    require(result == {"ok": expected, "why": round_["why"] if expected else ""}, f"{cid}/{nr}: boss card {card} judged incorrectly")
                    checks += 1
                rounds += 1
        print(f"PASS: {len(game['cases'])} cases, {traces} source traces, {questions} questions (every option), {rounds} boss rounds ({checks} card checks); {calls} local API requests.")
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"FAIL: {type(error).__name__}: {error}", file=sys.stderr)
        sys.exit(1)
