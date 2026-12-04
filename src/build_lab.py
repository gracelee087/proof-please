"""Add searchable passages to the graph that build_game.py made. Run it after every build_game.py.

(:Passage)-[:PART_OF]->(:Source): one passage for each source card, plus the text of the two open papers.
"""
import re

from model2vec import StaticModel

from store import ROOT, connect, run

MODEL = "minishlab/potion-base-8M"  # about 30 MB, no PyTorch
DIM = 256


def paper_passages() -> list[dict]:
    read = lambda name: (ROOT / "content" / "sources" / f"{name}.txt").read_text(encoding="utf-8")
    study = read("PMC5820356")
    study = study[study.index("Abstract Recently"):study.index(" References 1.")]
    passages = [""]  # whole sentences, about 110 words each
    for sentence in re.split(r"(?<=[.?!”]) (?=[A-Z“])", study):
        if len(passages[-1].split()) >= 110:
            passages.append("")
        passages[-1] = f"{passages[-1]} {sentence}".strip()
    # The correction quotes old and new wording: one passage per change, so the old text never stands alone.
    fix = read("PMC6751171")
    changes = re.split(r"(?<=”) (?=[A-Z])", fix[fix.index("This Article contained errors"):])
    return [{"source": "h-study", "text": t} for t in passages] + [{"source": "h-fix", "text": t} for t in changes]


def load(conn, model: StaticModel) -> int:
    run(conn, "MATCH (p:Passage) DETACH DELETE p")
    rows = [{"source": s["id"], "text": f"{s['who']} ({s['year']}): {s['text']} {s['quote'] or ''}".strip()}
            for s in run(conn, "MATCH (s:Source) RETURN s.id AS id, s.who AS who, s.year AS year, s.text AS text, s.quote AS quote")]
    rows += paper_passages()
    for i, (row, vector) in enumerate(zip(rows, model.encode([r["text"] for r in rows]))):
        row |= {"id": f"p{i}", "vector": vector.tolist()}
    run(conn, f"""
        UNWIND $rows AS r MATCH (s:Source {{id: r.source}})
        CREATE (:Passage {{id: r.id, text: r.text, embedding: vector(r.vector, {DIM}, FLOAT32)}})-[:PART_OF]->(s)""", rows=rows)
    run(conn, "CREATE FULLTEXT INDEX passage_text IF NOT EXISTS FOR (p:Passage) ON EACH [p.text]")
    run(conn, f"""CREATE VECTOR INDEX passage_vector IF NOT EXISTS FOR (p:Passage) ON p.embedding
        OPTIONS {{indexConfig: {{`vector.dimensions`: {DIM}, `vector.similarity_function`: 'cosine'}}}}""")
    return len(rows)


if __name__ == "__main__":
    conn = connect()
    print(load(conn, StaticModel.from_pretrained(MODEL)), "passages are ready for Ask the Lab")
    conn.close()
