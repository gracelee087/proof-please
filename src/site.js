// The website has no server. Relate runs in the browser (WebAssembly) and answers the game's questions.
// src/build_site.py writes graph.json: the graph, and the Cypher queries of src/server.py.
(() => {
  const realFetch = window.fetch.bind(window);
  const data = realFetch("graph.json").then(r => r.json());
  const ready = data.then(async d => {
    const relate = await import("./relate/relate.js");
    await relate.default();
    const db = new relate.RelateDb();
    const run = (cypher, params = {}) => {
      const r = JSON.parse(db.execute(cypher, JSON.stringify(params)));
      if (!r.rows) throw new Error(JSON.stringify(r));
      return r.rows;
    };
    for (const [label, rows] of Object.entries(d.nodes)) run(`UNWIND $rows AS r CREATE (n:${label}) SET n = r.p, n.key = r.key`, { rows });
    for (const [type, rows] of Object.entries(d.links)) run(`UNWIND $rows AS r MATCH (a {key: r.a}), (b {key: r.b}) CREATE (a)-[x:${type}]->(b) SET x = r.p`, { rows });
    run("UNWIND $rows AS r MATCH (p:Paper {id: r.id}) SET p.embedding = vector(r.vector, 384, FLOAT32)", { rows: d.vectors });
    run(d.index);
    return (name, params) => d.queries[name].map(cypher => run(cypher, params));
  });

  // The same answers as the functions in src/server.py.
  const answers = {
    trace: (ask, a) => ({ paths: ask("trace", a)[0].map(r => r.path) }),
    map: (ask, a) => {
      const [nodes, edges] = ask("map", a);
      return { nodes: nodes.map(n => ({ ...n.source, tactic: n.tactic })), edges, roots: nodes.filter(n => !n.copied && n.source.kind !== "clue").map(n => n.source.id) };
    },
    check: (ask, a) => { const [r] = ask("check", { card: a.card, claim: `${a.case}-${a.round}` })[0]; return { ok: !!r, why: r ? r.why : "" }; },
    judge: (ask, a) => { const [r] = ask("judge", { id: `${a.case}-${a.nr}` })[0]; return { ok: r.answer === a.answer, ...r }; },
    papers: (ask, a, d) => ({ papers: ask("papers", { vector: d.words[a.words], shelf: a.shelf, journals: !!a.journals })[0] }),
    paper: (ask, a) => ask("paper", a)[0][0],
  };

  window.fetch = (url, options = {}) => {
    if (!String(url).startsWith("api/")) return realFetch(url, options);
    const [name, query] = url.slice(4).split("?");
    const answer = (async () => {
      const d = await data;
      const body = name === "cases" ? d.cases
        : name === "hype" ? d.hype[JSON.parse(options.body).news]
        : answers[name](await ready, Object.fromEntries(new URLSearchParams(query)), d);
      return new Response(JSON.stringify(body));
    })();
    const late = new Promise((_, no) => options.signal?.addEventListener("abort", () => no(options.signal.reason)));
    return Promise.race([answer, late]);
  };
})();
