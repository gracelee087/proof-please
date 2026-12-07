// The website has no server. Relate runs in the browser (WebAssembly) and answers the game's questions.
// src/build_site.py writes graph.json: the graph, and the Cypher queries of src/server.py and src/lab.py.
(() => {
  const realFetch = window.fetch.bind(window);
  const data = realFetch("graph.json").then(r => r.json());
  const ready = data.then(async d => {
    const run = await (await import("./site_graph.js")).open(d);
    return Object.assign((name, params) => d.queries[name].map(cypher => run(cypher, params)), { run, careful });
  });

  // The page's own statements are fixed and small, so they run right here. A statement that Claude wrote is neither.
  // It runs in a worker with its own copy of the graph (src/site_worker.js), and the page stops that worker after 3 seconds.
  // Relate in the browser has no statement timeout. On a computer, src/lab.py sets conn.statement_timeout = 3.
  let worker, loaded, last = Promise.resolve();
  const one = async query => {
    if (!worker) {
      worker = new Worker("site_worker.js", { type: "module" });
      loaded = new Promise((yes, no) => { worker.onmessage = yes; worker.onerror = () => { worker = null; no(Error("The query worker did not start.")); }; });
    }
    await loaded;
    return new Promise(done => {
      const stop = setTimeout(() => { worker.terminate(); worker = null; done({ error: "The query ran for more than 3 seconds and was stopped. Ask for less." }); }, 3000);
      worker.onmessage = e => { clearTimeout(stop); done(e.data); };
      worker.postMessage(query);
    });
  };
  const careful = query => (last = last.then(() => one(query), () => one(query)));  // one statement at a time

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
    read: (ask, a, d) => ask("read", { paper: a.paper, nr: a.nr ?? "", around: d.around })[0][0],
    crosscheck: (ask, a) => ask("crosscheck", a)[0][0],
    chain: (ask, a) => ({ claims: ask("chain", a)[0] }),
    study: (ask, a, d) => {  // as study() in src/lab.py
      const [row] = ask("study", a)[0];
      return { study: row || null, relate: { cypher: d.queries.study[0], ms: Math.round(ask.run.ms * 10) / 10, where: "in this browser tab" } };
    },
  };

  window.fetch = (url, options = {}) => {
    if (!String(url).startsWith("api/")) return realFetch(url, options);
    const [name, query] = url.slice(4).split("?");
    const answer = (async () => {
      const d = await data;
      const body = name === "cases" ? d.cases
        : name === "ask" ? await SiteLab(await ready, JSON.parse(options.body), d)  // src/site_lab.js
        : answers[name](await ready, Object.fromEntries(new URLSearchParams(query)), d);
      return new Response(JSON.stringify(body));
    })();
    const late = new Promise((_, no) => options.signal?.addEventListener("abort", () => no(options.signal.reason)));
    return Promise.race([answer, late]);
  };
})();
