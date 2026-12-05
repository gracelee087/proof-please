# Proof, Please!

A pixel action game where students aged about 12 to 18 beat rumors with real research.

**[Play it in your browser](https://gracelee087.github.io/proof-please/)** or [watch the demo (2 minutes)](https://youtu.be/-yWsXa6C8jI)

![The game](content/game_screenshot.png)

## Use case

Many students are told to "check the source", but nobody shows them how. In this game they chase a rumor back to where it started, find real studies and beat the boss with evidence. They practise research in five steps:

| Step | What you do in the game |
|---|---|
| 1. Ask | Turn a rumor into a question you can research |
| 2. Find | Choose search words and find the real study |
| 3. Check | See who wrote it, where it was published and who used it later |
| 4. Read | Say what the study says, and not more |
| 5. Cite | Answer, and show where you know it from |

The steps follow five learning objectives of the College Board's AP Seminar course (1.1B, 1.3A, 1.4A, 2.2B, 4.3A). The grouping and the words are ours. The College Board has nothing to do with this game.

The three cases: "AI will replace everything humans do", "Hold your breath for 10 seconds to test for the virus", and "ChatGPT rots your brain". The posts that spread the rumors are made up and marked as made up. The studies and quotes are real.

**The relationships that matter:** who copied from whom, who checked it, and which study refutes which claim.

## How it uses Relate

- **Mode:** single file, `data/proof.rl`
- **Why this mode:** A teacher can run the game on one computer, offline, with no database server. The whole graph comes with the repository, and you can open the same file yourself.
- **What the graph models:** rumors, the posts that spread them, the evidence, and 104 real studies. 351 nodes and 545 relationships.

![Part of the graph](content/graph.png)

```
(:Source {post})-[:COPIED_FROM]->(:Source)          who copied from whom
(:Source {clue})-[:CHECKS]->(:Source)               who checked it
(:Source)-[:REFUTES]->(:Claim)                      which card beats the boss
(:Source)-[:REPORTS]->(:Paper)-[:CITES]->(:Paper)   104 real studies
(:Paper)-[:SUPPORTS|REFUTES|UNSURE]->(:Idea)        what the studies say, for and against
(:Question)-[:TRAINS]->(:Step)                      what each question teaches
```

The game asks the graph while you play:

- **The trace:** a path query follows `COPIED_FROM` from a post to its starting points.
- **The boss:** a card only hurts the boss if the graph has a `REFUTES` relationship to the claim.
- **The paper search:** a vector index over the abstracts.
- **Ask the Lab:** vector and full-text search, then the graph around each hit (GraphRAG). For counting and paths, Claude writes its own Cypher (text2cypher).

## Setup and run

You need [Git](https://git-scm.com), [uv](https://docs.astral.sh/uv/) and a browser.

```
git clone https://github.com/gracelee087/proof-please
cd proof-please
uv sync
uv run python src/server.py
```

Open http://127.0.0.1:8000. Move with the arrow keys, jump with Space, dash with X, scan with C. After the setup, the game works offline and needs no key.

**Ask the Lab** (http://127.0.0.1:8000/lab.html) is a chatbot for teachers. It needs an Anthropic API key: copy `.env.example` to `.env`, put your key after `ANTHROPIC_API_KEY=` and start the server again. It uses `claude-opus-5-5`. One answer costs about 3 US cents.

![Ask the Lab](content/lab_screenshot.png)

### The website

On [the website](https://gracelee087.github.io/proof-please/) there is no server. Relate runs in your browser with WebAssembly, on the same graph and with the same Cypher queries. Ask the Lab and the Match Meter page need the server, so they only work on your own computer. `uv run python src/build_site.py` makes the website in `site/`.

## Where the data lives

The graph is one file in this repository: [`data/proof.rl`](data/proof.rl). To look inside, [install the `relate` command](https://relatedb.ai/docs/get-started/install) and ask it something.

Which cards beat the boss?

```
relate -d data/proof.rl --read-only --mode table "MATCH (card:Source)-[:REFUTES]->(claim:Claim) RETURN card.who AS card, claim.text AS claim"
```

Which ideas do studies disagree about?

```
relate -d data/proof.rl --read-only --mode table "MATCH (a:Paper)-[:SUPPORTS]->(i:Idea)<-[:REFUTES]-(b:Paper) RETURN i.text AS idea, count(DISTINCT a) AS studies_for, count(DISTINCT b) AS studies_against"
```

The graph is built from the files in `content/`. To build it again, stop the server and run `uv run python src/build_game.py`. This replaces `data/proof.rl`.

## How good is it?

**Ask the Lab,** graded with RAGAS on 22 questions that we did not use to improve it (`src/test_lab.py`, all answers in `content/lab_results_test.json`):

| | Score |
|---|---|
| Correct answers | 20 of 22 |
| Of these, counting and path questions (text2cypher) | 5 of 5 |
| Backed by what the Lab read (faithfulness) | 0.91 |
| Read what the answer needs (context recall) | 0.93 |

We wrote the questions ourselves, and Claude models graded the answers. So this is a check, not an independent benchmark. We first tried two ready-made RAGAS scores for correctness. We dropped them because they marked right answers as wrong.

**The Match Meter** compares a headline with a study. It uses sentence embeddings and cosine similarity, set to a scale from people's scores. On 414 test pairs, it agrees with people at r = 0.74 (counting shared words: 0.56). It measures similar meaning, not truth, and it misses exaggeration. Four other embedding models and a mix of three were not clearly better.

## Limits

- The library is small and chosen by hand. "For" and "against" are our reading of each abstract. Every quote is checked word for word when the graph is built.
- "No journal" means that OpenAlex lists none.
- We have not tested whether students learn from the game.
- The game has no login and stores no student data on the server. Questions to Ask the Lab go to Anthropic.

## Sources and licences

Our code is under the [MIT licence](LICENSE). The parts below keep their own licences.

- [Relate](https://github.com/relatedb/relate) and its browser version, Apache 2.0
- Titles and abstracts from [arXiv](https://arxiv.org) (CC0). Thank you to arXiv for use of its open access interoperability. Papers from [PubMed Central](https://pmc.ncbi.nlm.nih.gov), all CC BY. Authors, journals and citations from [OpenAlex](https://openalex.org) (CC0)
- Full text, CC BY: [Remote Labor Index](https://arxiv.org/abs/2510.26787) (Mazeika et al., 2025) and [Breath-holding in COVID-19](https://pmc.ncbi.nlm.nih.gov/articles/PMC8200551/) (Messineo et al., 2021)
- [SPICED](https://huggingface.co/datasets/copenlu/spiced) (MIT), [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) (Apache 2.0), [RAGAS](https://pypi.org/project/ragas/) (Apache 2.0), Pixelify Sans (OFL, `web/PixelifySans-OFL.txt`)

**AI use:** Claude Code wrote most of the code, art, sound and texts, guided by the author. Ask the Lab runs on Claude. Claude is made by Anthropic, whose models are also in the ranking that case 1 uses.
