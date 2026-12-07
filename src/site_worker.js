// Cypher that Claude wrote runs here, not on the page: when a statement takes too long, the page stops this worker (src/site.js).
// As check() and the cypher tool in src/lab.py: Relate plans the statement first (EXPLAIN) and names what the graph does not have.
import { open } from "./site_graph.js";

const UNKNOWN = ["01N50", "01N51", "01N52"];  // a label, a relationship type or a property key that the graph does not have
const run = await open(await (await fetch("graph.json")).json());
onmessage = ({ data: query }) => {
  try {
    run("EXPLAIN " + query);
    const problems = run.notes.filter(n => UNKNOWN.includes(n.gql_status)).map(n => `${n.gql_status}: ${n.description}`);
    if (problems.length) throw Error(problems.join(" "));
    postMessage({ rows: run(query).slice(0, 41) });  // the page shows 40 and says when there are more
  } catch (e) {
    postMessage({ error: String(e.message) });
  }
};
postMessage("ready");
