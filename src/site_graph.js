// One Relate engine in memory (WebAssembly) with the website's graph in it. src/build_site.py writes the graph to graph.json.
// The page opens one (src/site.js), and the worker for Claude's own Cypher opens another (src/site_worker.js).
export async function open(d) {
  const relate = await import("./relate/relate.js");
  await relate.default();
  const db = new relate.RelateDb();
  const run = (cypher, params = {}) => {
    const r = JSON.parse(db.execute(cypher, JSON.stringify(params)));
    if (r.error !== null) throw new Error(r.error);  // a failed statement has rows too, an empty list
    run.ms = r.elapsed_ms;                           // the engine's own time for this statement
    run.notes = r.notifications;                     // what the planner says, filled on EXPLAIN
    return r.rows;
  };
  const at = {};  // key -> label: with a label and an index on key, Relate looks up both ends of a link instead of scanning every node
  for (const [label, rows] of Object.entries(d.nodes)) {
    run(`UNWIND $rows AS r CREATE (n:${label}) SET n = r.p, n.key = r.key`, { rows });
    run(`CREATE INDEX FOR (n:${label}) ON (n.key)`);
    for (const r of rows) at[r.key] = label;
  }
  for (const [type, rows] of Object.entries(d.links)) {
    const groups = {};
    for (const r of rows) (groups[`${at[r.a]} ${at[r.b]}`] ??= []).push(r);
    for (const [ends, some] of Object.entries(groups)) {
      const [from, to] = ends.split(" ");
      run(`UNWIND $rows AS r MATCH (a:${from} {key: r.a}), (b:${to} {key: r.b}) CREATE (a)-[x:${type}]->(b) SET x = r.p`, { rows: some });
    }
  }
  run("UNWIND $rows AS r MATCH (p:Paper {id: r.id}) SET p.embedding = vector(r.vector, 384, FLOAT32)", { rows: d.vectors });
  d.index.forEach(cypher => run(cypher));
  return run;
}
