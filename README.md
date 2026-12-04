# Proof, Please!

A pixel action game for students aged about 12 to 18. You chase a rumor back to where it started, look for real studies, and beat the boss with evidence.

![The game](content/game_screenshot.png)

Many students are told to "check the source", but nobody shows them how. This game teaches research in five steps:

| Step | What you do in the game |
|---|---|
| 1. Ask | Turn a rumor into a question you can research |
| 2. Find | Choose search words and find the real study |
| 3. Check | See who wrote it, where it was published and who used it later |
| 4. Read | Say what the study says, and not more |
| 5. Cite | Answer, and show where you know it from |

The steps follow five learning objectives of the College Board's AP Seminar course (1.1B, 1.3A, 1.4A, 2.2B, 4.3A). The grouping and the words are ours. The College Board has nothing to do with this game.

The three cases: "AI will replace everything humans do", "Hold your breath for 10 seconds to test for the virus", and "ChatGPT rots your brain". The posts that spread the rumors are made up and marked as made up. The studies and quotes are real.

## Run it

You need [uv](https://docs.astral.sh/uv/) and a browser.

```
uv sync
uv run python src/build_game.py
uv run python src/server.py
```

Open http://127.0.0.1:8000. Move with the arrow keys, jump with Space, dash with X, scan with C. The game works offline and needs no key.

**Ask the Lab** (http://127.0.0.1:8000/lab.html) is a chatbot for teachers. It needs an Anthropic API key: copy `.env.example` to `.env` and put your key after `ANTHROPIC_API_KEY=`. It uses `claude-opus-5-5`. One answer costs about 3 US cents.

![Ask the Lab](content/lab_screenshot.png)

## What Relate does

The whole game runs on one embedded Relate file, `data/proof.rl`. The relationships are the game:

```
(:Source {post})-[:COPIED_FROM]->(:Source)          who copied from whom
(:Source {clue})-[:CHECKS]->(:Source)               who checked it
(:Source)-[:REFUTES]->(:Claim)                      which card beats the boss
(:Source)-[:REPORTS]->(:Paper)-[:CITES]->(:Paper)   104 real studies
(:Paper)-[:SUPPORTS|REFUTES|UNSURE]->(:Idea)        what the studies say, for and against
(:Question)-[:TRAINS]->(:Step)                      what each question teaches
```

- **The trace:** a path query follows `COPIED_FROM` from a post to its starting points.
- **The boss:** a card only hurts the boss if the graph has a `REFUTES` relationship to the claim.
- **The paper search:** a vector index over the abstracts.
- **Ask the Lab:** vector and full-text search, then the graph around each hit (GraphRAG). For counting and paths, Claude writes its own Cypher (text2cypher).

Try this one. Which ideas do studies disagree about?

```cypher
MATCH (i:Idea) WHERE EXISTS { (:Paper)-[:SUPPORTS]->(i) } AND EXISTS { (:Paper)-[:REFUTES]->(i) } RETURN i.text
```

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

- [Relate](https://github.com/relatedb/relate), Apache 2.0
- Titles and abstracts from [arXiv](https://arxiv.org) (CC0). Thank you to arXiv for use of its open access interoperability. Papers from [PubMed Central](https://pmc.ncbi.nlm.nih.gov), all CC BY. Authors, journals and citations from [OpenAlex](https://openalex.org) (CC0)
- Full text, CC BY: [Remote Labor Index](https://arxiv.org/abs/2510.26787) (Mazeika et al., 2025) and [Breath-holding in COVID-19](https://pmc.ncbi.nlm.nih.gov/articles/PMC8200551/) (Messineo et al., 2021)
- [SPICED](https://huggingface.co/datasets/copenlu/spiced) (MIT), [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) (Apache 2.0), [RAGAS](https://pypi.org/project/ragas/) (Apache 2.0), Pixelify Sans (OFL, `web/PixelifySans-OFL.txt`)

**AI use:** Claude Code wrote most of the code, art, sound and texts, guided by the author. Ask the Lab runs on Claude. Claude is made by Anthropic, whose models are also in the ranking that case 1 uses.
