// Ask the Lab on the website. There is no server here: Relate runs in this tab and draws every card.
// A question the website offers has a saved answer (content/lab_saved.json). Any other question goes from this tab
// straight to Claude, with the visitor's own key. It follows answer() in src/lab.py: src/build_site.py copies the prompt,
// the tools and the Cypher from there into graph.json. The difference: no embeddings here, so search matches words.
window.SiteLab = async (ask, { question, key }, d) => {
  const lab = d.lab, plain = q => q.trim().toLowerCase().replace(/\s+/g, " ");
  if (!question.trim()) return { off: false, saved: lab.saved.map(s => s.question) };

  // The cards, the board and the trail come from the graph, as in src/lab.py.
  const finish = (reply, steps) => {
    const cards = Object.fromEntries(ask("cards", { ids: reply.sources })[0].map(r => [r.id, r.card]));
    const ids = Object.keys(cards), nodes = {}, edges = {};
    for (const r of [...ask("trail", { ids })[0], ...ask("sides", { ids })[0]]) {
      for (const n of r.nodes) nodes[n.id] = n;
      for (const e of r.edges) edges[e.a + " " + e.b] = e;
    }
    const ideas = reply.ideas.slice(0, 3);
    const board = steps.some(s => s.tool === "weigh") ? ask("weigh", { ideas })[0] : [];
    const relate = { cypher: d.queries.weigh[0], ideas, ms: Math.round(ask.run.ms * 10) / 10, where: "in this browser tab" };  // the page shows what ran
    return { found: reply.found, answer: reply.answer, sources: [...new Set(reply.sources)].filter(id => cards[id]).map(id => cards[id]), ask_next: reply.ask_next.slice(0, 3),
      board, relate, path: { nodes: Object.values(nodes), edges: Object.values(edges) }, steps };
  };

  const saved = lab.saved.find(s => plain(s.question) === plain(question));
  if (saved) return { ...finish(saved, saved.steps), saved: lab.asked };
  if (!key) return { need_key: true };

  const steps = [], failed = [], context = [], words = text => text.replace(/[^\p{L}\p{N}_]+/gu, " ").toLowerCase();  // lower case: AND, OR and NOT in capitals are operators
  const search = text => {  // graph_search() in src/lab.py: one statement, here with the word searches only
    const passages = ask("search", { words: words(text) })[0], best = passages.map(p => p.id);
    const full = v => v && !(Array.isArray(v) && !v.length);
    return { passages, studies: ask("both", { hits: best })[0],
      graph: ask("expand", { hits: best })[0].map(row => Object.fromEntries(Object.entries(row).filter(([, v]) => full(v)))) };
  };
  const slim = (rows, keys) => rows.map(r => Object.fromEntries(keys.filter(k => r[k] != null && !(Array.isArray(r[k]) && !r[k].length)).map(k => [k, r[k]])));
  const run = {
    search: ({ question }) => {
      steps.push({ tool: "GraphRAG", cypher: d.queries.expand[0] + "\n\n" + d.queries.both[0] });
      return JSON.stringify(search(question));
    },
    weigh: ({ ideas }) => {
      steps.push({ tool: "weigh", cypher: d.queries.weigh[0] + "\n\n" + d.queries.near_news[0] });
      const found = ask("weigh", { ideas })[0].map(r => ({ id: r.id, idea: r.idea,
        studies: slim(r.studies, ["id", "side", "year", "how", "found", "quote", "checked_by", "journal", "used_by", "note"]),
        news: slim(r.news, ["id", "says", "headline", "outlet", "date", "source", "study"]) }));
      return JSON.stringify({ ideas: found, news_like_the_question: ask("near_news", { words: words(question) })[0] });
    },
    cypher: async ({ query }) => {
      if (failed.length === 2) return "No more tries. Answer from what you have.";
      steps.push({ tool: "text2cypher", cypher: query });
      // In a worker (src/site_worker.js): Relate plans the statement first (EXPLAIN), then runs it, and it is stopped after 3 seconds.
      const { rows, error } = /\b(CREATE|MERGE|SET|DELETE|REMOVE|DROP)\b/i.test(query) ? { error: "Only read-only queries." } : await ask.careful(query);
      if (!error) return `${query} -> ${JSON.stringify(rows.slice(0, 40))}${rows.length > 40 ? " (only the first 40 rows: count them or add LIMIT)" : ""}`;
      failed.push(query);
      return `Error: ${error.slice(0, 400)}` + (failed.length === 1 ? " Fix it once." : "");
    },
  };
  const tool = t => ({ ...t, run: async input => {
    try { context.push(await run[t.name](input)); } catch (e) { context.push(`Error: ${String(e.message).slice(0, 400)}`); }
    return context.at(-1);
  } });

  const { default: Anthropic, betaTool } = await import("./anthropic.mjs");
  const client = new Anthropic({ apiKey: key, dangerouslyAllowBrowser: true });  // the visitor's own key, typed into this tab
  let message;
  try {
    message = await client.beta.messages.toolRunner({ ...lab.call, system: lab.system, tools: lab.tools.map(t => betaTool(tool(t))), messages: [{ role: "user", content: question }] });
  } catch (e) {
    if (e instanceof Anthropic.AuthenticationError || e instanceof Anthropic.PermissionDeniedError) return { need_key: true, bad_key: true };
    throw e;
  }
  const reply = message.stop_reason === "end_turn" ? JSON.parse(message.content.filter(b => b.type === "text").map(b => b.text).join(""))
    : { found: false, answer: "The Lab could not answer that.", sources: [], ideas: [], ask_next: [] };
  return { ...finish(reply, steps), context };
};
