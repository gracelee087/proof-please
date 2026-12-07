# Proof, Please!

A pixel action game where students aged about 12 to 18 practise checking a source: they trace a rumor back to where it started, find the study behind it, check who made it, read it and cite it.

**Demo video (2 minutes):** https://youtu.be/hqs2i6VcNHo

**Play it in the browser, nothing to install:** https://gracelee087.github.io/proof-please/ (Relate runs in the page as WebAssembly. Ask the Lab there shows 16 saved answers; other questions need your own Anthropic API key.)

**Everything in the game is made up for it.** The 30 studies, the 12 news articles, their authors, newspapers, journals, universities, data and numbers are invented and set in a made-up country, the Harbor Lands. Claude wrote them for this game, so that the game uses nobody else's writing. They are not evidence about the real world, and the game says so on every source card and every study panel, and so does every page of every PDF. The skills are real.

**For judges:** [Set up and start the game](#setup-and-run), then follow the first rumor to its source and use a study card against the boss. To inspect the relationships yourself, [open the included graph](#where-the-data-lives). The game needs no API key; Ask the Lab is optional and needs an Anthropic key.

![The game](content/game_screenshot.png)

## Use case

Students are often told to "check the source"; this game gives them a way to practise. In this game they chase a rumor back to where it started, find the study it came from and beat the boss with evidence. They practise research in five steps:

| Step | What you do in the game |
|---|---|
| 1. Ask | Turn a rumor into a question you can research |
| 2. Find | Choose search words and find the study |
| 3. Check | See who wrote it, where they work, where it was published, which other studies share its topic and who used it later |
| 4. Read | Open the study itself at the sentence the evidence comes from, read before and after it, and say what it says, and not more |
| 5. Cite | Answer, and show where you know it from |

The steps follow five learning objectives of the College Board's AP Seminar course (1.1B, 1.3A, 1.4A, 2.2B, 4.3A). The grouping and the words are ours. The College Board has nothing to do with this game.

The three cases, one per district of the city:

- **Neon School:** "AI will replace everything humans do! Why study?"
- **Arcade Harbor:** "Hold your breath for 10 seconds. If you can, you don't have harbor flu!"
- **Flood Street:** "Chat assistants rot your brain! Science proved it!"

A teacher can follow a fictional case with an age-appropriate real source of their choice and ask students to repeat the five steps. We have not yet measured whether the game improves students' skills.

Each case teaches a trap. One card quotes a man who sells a course on AI agents: that does not make him wrong, but it is a reason to check. After reading a study, the game shows what the other studies on the same idea say ("One study is not the end"). After the boss, it shows the chain from each of the boss's claims to the idea behind it and to the studies on that idea.

**Ask the Lab** is the second part. A student types a headline or a question about the three rumors. The Lab is instructed to show evidence instead of declaring a headline "true" or "false". It identifies an idea behind the headline and shows the studies that say yes, the studies that say no and those that are not sure, in their own words, with how each one found out (a test, fictional observational data, an estimate, people were asked, or an overview). It also shows the news on the same idea and which study each article rests on, then gives two questions to ask next. The student decides. It is instructed to stay within the game’s made-up studies and to say so when asked about the real world. Model responses may still make mistakes; check the cited sources.

## How it uses Relate

- **Mode:** single file, [`data/proof.rl`](data/proof.rl) (55 MB), opened by the game's Python server with `relate-db` 1.5.0.
- **Why this mode:** after installation, a teacher can run the game on one computer, offline, with no database server. (Ask the Lab is the exception: it needs an Anthropic API key and the internet.) The whole graph comes with the repository, and you can open the same file yourself with the `relate` command.
- **What the graph models:** the rumors and the posts that spread them, the evidence cards, the 30 studies with their authors, places, journals and topics, the 12 news articles and the ideas they all speak to. The written text of every study is in the graph, in 2,417 chunks; its tables and figures are only in the PDF. 2,796 nodes and 5,650 relationships of 26 types. Seven search indexes: vector indexes on chunks, studies, news and card passages (384 numbers each, from all-MiniLM-L6-v2), and full-text indexes on chunks, studies and passages.

![The graph](content/graph.png)

*Every node label and relationship type in `data/proof.rl`, with how many nodes each label has, counted with `relate --read-only`. Cyan: the game (cases, cards, claims, questions). Yellow: the studies and who made them. Pink: the news. Green: the text chunks. White: the ideas that studies, news and the boss's claims point at.*

```
(:Source {post})-[:COPIED_FROM]->(:Source)                     who copied from whom
(:Source {clue})-[:CHECKS]->(:Source)                          who checked it
(:Source)-[:REFUTES]->(:Claim)                                 which card beats the boss
(:Source)-[:REPORTS]->(:Paper) or (:News)                      what a card rests on
(:Person)-[:SAID]->(:Source)                                   who is quoted on a card
(:Person)-[:WROTE {nr}]->(:Paper), (:Person)-[:WORKS_AT]->(:Org)   who wrote a study and where they work
(:Paper)-[:SUPPORTS|REFUTES|UNSURE {found, quote, nr}]->(:Idea)    what each study found, for and against
(:Paper)-[:FOUND_BY]->(:Method)                                how a study found out
(:Paper)-[:PUBLISHED_IN]->(:Journal), -[:ABOUT]->(:Topic), -[:CITES]->(:Paper)
(:Claim)-[:CLAIMS|DENIES]->(:Idea)                             the idea behind what the boss shouts
(:News)-[:CLAIMS|DENIES|UNSURE {found, quote}]->(:Idea)        the idea behind a headline (our reading)
(:News)-[:REPORTS]->(:Paper)                                   the study a news article rests on
(:Chunk)-[:PART_OF]->(:Paper), (:Chunk)-[:NEXT_CHUNK]->(:Chunk)    the written text of each study, in order (not its tables and figures)
(:Chunk)-[:EVIDENCE {stance, nr}]->(:Idea)                     the chunk a study-to-idea quote comes from
(:Question)-[:TRAINS]->(:Step), (:Question)-[:ASKED_IN]->(:Case)   what each question teaches
```

The game asks the graph while you play:

- **The trace:** a path query follows `COPIED_FROM` from every post to its starting points.
- **The boss:** a card only hurts the boss if the graph has a `REFUTES` relationship from that card to the claim: `MATCH (:Source {id: $card})-[:REFUTES]->(k:Claim {id: $claim}) RETURN k.why`.
- **Finding the study:** the search words go through the embedding model and the `paper_vector` index. Search results depend on the words chosen.
- **Checking the study:** the authors come from `WROTE`, their workplace and its other studies from `WORKS_AT`, the journal from `PUBLISHED_IN`, the topic it shares with the most other studies from `ABOUT`, and later studies that used it from `CITES`.
- **Reading the study:** the game opens the `EVIDENCE` chunk and follows `NEXT_CHUNK` before and after it. The cross-check follows `SUPPORTS|REFUTES|UNSURE` from the same idea to the other studies, and each of them can be opened too.
- **After the boss:** the game follows `CLAIMS|DENIES` from each claim to its idea and counts the studies that say yes, no or not sure.
- **Ask the Lab, a headline:** Claude chooses which ideas in the graph the headline is about, and writes a short answer of up to three sentences and two questions to ask next. One Cypher query then goes from each idea to every study on it (`SUPPORTS|REFUTES|UNSURE`), on to how it found out (`FOUND_BY`), its journal, who checked it later and how many studies use it (`CITES`), and to the news that claims, denies or is unsure about the same idea. The page builds its columns and its picture from the rows of this query, not from the model's text, and shows the query and how many milliseconds Relate took. A vector index over the headlines (`news_vector`) finds news like the one that was typed, and `REPORTS` leads to the study behind it.
- **Ask the Lab, a question:** hybrid search in one Cypher statement, then the graph around each hit (GraphRAG). Six vector and full-text searches over card passages, abstracts and chunks are the branches of one `CALL () { … UNION ALL … }`, and the statement fuses them by reciprocal rank. A study counts once per search, however many of its chunks match. For counting and paths, Claude writes its own Cypher (text2cypher): the prompt holds the schema that Relate reports (`db.schema.nodeTypeProperties()`), and Relate plans every statement with `EXPLAIN` before it runs. A label, relationship type or property that the graph does not have comes back to the model as a problem to fix. Statements stop after 3 seconds (`statement_timeout`).

![The boss check in the graph](content/boss_check.png)

*The boss check of the robots case, as it is stored in `data/proof.rl`: the card refutes the boss's claim, the card reports a study, the study refutes the idea that the claim stands for, and the quote of that link points to the chunk of the study it comes from (`EVIDENCE`).*

## Setup and run

You need [Git](https://git-scm.com), [uv](https://docs.astral.sh/uv/), Python 3.13 or newer and a browser. If a suitable Python is not installed, uv can install one. The commands below omit development-only packages.

```
git clone https://github.com/gracelee087/proof-please
cd proof-please
uv sync --no-dev
uv run --no-dev python src/server.py
```

Open http://127.0.0.1:8000. Move with the arrow keys, jump with Space, dash with X, scan with C. After installation, the game works offline and needs no key. The studies and articles open as PDFs from `papers/` and `news/`.

**Ask the Lab** (http://127.0.0.1:8000/lab.html) needs an Anthropic API key: copy `.env.example` to `.env`, put your key after `ANTHROPIC_API_KEY=` and start the server again. It uses `claude-opus-5-5`. One answer costs about 5 US cents.

![Ask the Lab](content/lab_screenshot.png)

**Building it again.** The graph is built from `content/` (cases, ideas, questions), `papers/` and `news/`. Stop the server and run `uv run --no-dev python src/build_game.py` (about two minutes). It replaces `data/proof.rl` and stops if a quote on a card or a link is not word for word in its study or article. To rebuild the PDFs, run `uv run --no-dev --with reportlab --with matplotlib --with numpy python src/make_papers.py` and the same command with `src/make_news.py`. Those extra packages are used to make the PDFs, not to play the game. The builders stop if a quote is missing, if a study cites one that is missing or newer, or if a term from their short list of real names and organizations appears; this list is not a comprehensive real-name check. The list of all studies is in [`papers/README.md`](papers/README.md).

## Where the data lives

The graph is one file in this repository: [`data/proof.rl`](data/proof.rl). To look inside, [install the `relate` command](https://relatedb.ai/docs/get-started/install) and ask it something. Every query below was run on this file.

What is in it?

```
relate -d data/proof.rl --read-only --mode table "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS nodes ORDER BY nodes DESC"
```

Which cards beat the boss?

```
relate -d data/proof.rl --read-only --mode table "MATCH (card:Source)-[:REFUTES]->(claim:Claim) RETURN card.who AS card, claim.text AS claim"
```

The boss shouts a claim. What do the studies say about the idea behind it? (claim, idea, studies: two hops)

```
relate -d data/proof.rl --read-only --mode table "MATCH (k:Claim)-[says:CLAIMS|DENIES]->(i:Idea)<-[r:SUPPORTS|REFUTES|UNSURE]-(p:Paper) RETURN k.text AS boss_says, type(says) AS it, i.text AS idea, type(r) AS studies, count(p) AS n ORDER BY boss_says, studies"
```

A headline, the ideas it claims or denies, and the studies on those ideas by how they found out (three hops):

```
relate -d data/proof.rl --read-only --mode table "MATCH (n:News {id: 'n-r3'})-[says:CLAIMS|DENIES|UNSURE]->(i:Idea)<-[r:SUPPORTS|REFUTES|UNSURE]-(s:Paper)-[:FOUND_BY]->(m:Method) RETURN n.headline AS headline, type(says) AS it, i.text AS idea, type(r) AS studies, m.name AS how, count(s) AS n ORDER BY idea, studies"
```

Who wrote the first study of the robots case, and where do they work?

```
relate -d data/proof.rl --read-only --mode table "MATCH (p:Paper {id: 's-r01'})<-[w:WROTE]-(a:Person) OPTIONAL MATCH (a)-[:WORKS_AT]->(o:Org) RETURN w.nr AS nr, a.name AS author, o.name AS works_at ORDER BY nr"
```

Which places have the most studies? (place, people, studies)

```
relate -d data/proof.rl --read-only --mode table "MATCH (o:Org)<-[:WORKS_AT]-(:Person)-[:WROTE]->(p:Paper) RETURN o.name AS place, count(DISTINCT p) AS studies ORDER BY studies DESC"
```

Which ideas do studies disagree about?

```
relate -d data/proof.rl --read-only --mode table "MATCH (a:Paper)-[:SUPPORTS]->(i:Idea)<-[:REFUTES]-(b:Paper) RETURN i.text AS idea, count(DISTINCT a) AS studies_for, count(DISTINCT b) AS studies_against"
```

What does the study behind each news article say?

```
relate -d data/proof.rl --read-only --mode table "MATCH (n:News)-[:REPORTS]->(p:Paper)-[r:SUPPORTS|REFUTES|UNSURE]->(i:Idea) RETURN n.outlet AS outlet, left(n.headline, 45) AS headline, p.id AS study, type(r) AS its_study_says, i.text AS about ORDER BY n.date"
```

From a made-up post, along the copies, to the study it came from, and on to the chunk with the evidence (four or five hops):

```
relate -d data/proof.rl --read-only --mode table "MATCH path = (post:Source {kind: 'post'})-[:COPIED_FROM*1..8]->(:Source)-[:REPORTS]->(p:Paper)<-[:PART_OF]-(c:Chunk)-[e:EVIDENCE]->(i:Idea) RETURN post.who AS post, length(path) AS hops, p.id AS study, e.stance AS says, i.text AS idea, c.nr AS chunk ORDER BY hops"
```

Read on from the evidence, as the game does: the chunk after it.

```
relate -d data/proof.rl --read-only --mode table "MATCH (:Paper {id: 's-r01'})<-[:PART_OF]-(c:Chunk)-[:EVIDENCE]->(i:Idea) MATCH (c)-[:NEXT_CHUNK]->(n:Chunk) RETURN i.text AS idea, c.nr AS chunk, n.nr AS next_chunk, left(n.text, 70) AS next_text"
```

**See it as dots and lines.** `relate` can serve the file to [Neo4j Browser](https://browser.neo4j.io). This loads a read-only copy into memory, so the file itself does not change:

```
relate serve -d :memory: --load data/proof.rl --bolt 7688 --auth neo4j:proof-please
```

Open https://browser.neo4j.io/?connectURL=bolt://neo4j@127.0.0.1:7688 (the link fills in the address and the user `neo4j`), type the password `proof-please`, and run a query that returns paths, for example two headlines, the ideas behind them and every study on those ideas:

```
MATCH p = (n:News)-[:CLAIMS|DENIES|UNSURE]->(i:Idea)<-[:SUPPORTS|REFUTES|UNSURE]-(s:Paper) WHERE n.id IN ['n-r1', 'n-r3'] RETURN p
```

We tested the Browser connection on 6 December 2026 with Relate 1.5.0, Chrome and an earlier version of the graph. Use the link: in our test the form's own protocol list did not offer plain `bolt://`. Chrome blocks the connection until browser.neo4j.io has permission to reach your local network.

## How good is it?

**Game smoke test:** `uv run --no-dev python src/test_game.py` runs a local HTTP server on an ephemeral port and checks all three cases, source paths, question choices and boss cards against the checked-in graph. It needs no API key or external service.

The library changed completely on 7 December 2026, from real studies to made-up ones. Scores of earlier versions do not apply to this graph, so only the runs on this graph are here.

**Ask the Lab with headlines** (`src/test_headlines.py`, all answers in `content/lab_results_headlines.json`). 10 made-up headlines that are not in the graph (`content/lab_headlines.json`), with the ideas we expected written down before the run. Every check is a rule, with no judge model:

| | Passed |
|---|---|
| It weighed one of the ideas we expected for the headline | 10 of 10 |
| The answer has none of the words true, false, right, wrong, fake (and a few more) | 8 of 10 |
| Every number in the answer is a whole number in what the Lab read | 10 of 10 |
| It gave two questions to ask next | 10 of 10 |

The word check is strict: the two answers it flagged say that firms' plans "were often wrong" and "did not come true", about the studies, not about the headline. You can read all ten answers in the file. The number check cannot show that a number is about the right thing. In earlier runs the Lab called the 2024 shop trial a 2025 one, the year the study was published. It is now told not to write years and to say "one year later" instead; in this run no answer has a year.

**Ask the Lab with questions,** graded with RAGAS (`src/test_lab.py`, all answers in `content/lab_results_test.json`). We wrote 22 questions (`content/lab_questions.json`) and kept 11 of them as a test set that we did not use to improve the Lab: 5 that find a study, 2 whose answer is only in the body of a study, 1 counting, 1 path and 2 about things the graph does not hold (one about the real world). One run:

| | Score |
|---|---|
| Correct answers | 11 of 11 |
| Backed by what the Lab read (faithfulness) | 0.94 |
| Read what the answer needs (context recall) | 1.00 |

For 9 questions, a Claude model compared the answer with the expected one (a RAGAS custom metric), and faithfulness and context recall are the average of these 9 answers. The 2 questions about things the graph does not hold count as right when the Lab said it did not find the answer; faithfulness and context recall were not computed for them. Both Lab tests above ran on 7 December 2026 on the current graph and the current Lab, after the corrections to the studies.

An answer took 4.01 seconds on average, and the 11 answers cost 0.57 US dollars. For the real-world question, the Lab said that it only knows the made-up studies of the game.

**The search alone,** without an LLM (`src/test_search.py`, free and the same every run): for every question that finds a study (9 practice, 5 test) and every question whose answer is in the body of a study (2 test), the expected study is among the 8 hits.

We wrote the questions and the studies ourselves, with Claude, and Claude models graded the answers. The test set is small. So this is a check, not an independent benchmark.

## Limits

- The studies and the news are made up. They show how to check a source, not what is true about AI, health or learning. Scripts check the selected card and relationship quotes against their sources, check that cited studies exist and are not newer, and scan for a limited list of real names and organizations. They do not prove that every name is fictional or that every numerical claim is correct. Nobody outside the project has reviewed the studies as science.
- "For", "against" and "not sure", and how a study found out, are our reading of each study. So is the idea a headline claims or denies. Observational data, like all the studies' data, is fictional.
- Lab answers are model-generated, can be wrong, and should be checked against the sources. The headline and question results above are small tests, not guarantees of its behavior.
- The website version has no embeddings, so its search matches words, not meaning. Its graph holds only the chunks near each quote, not whole studies. On 7 December 2026 it gave the same answers as the local server to the 200 requests of `src/test_game.py`.
- We have not tested whether students learn from the game.
- The game has no login and stores no student data on the server. Questions to Ask the Lab go to Anthropic.

## Sources and licences

Our code is under the [MIT licence](LICENSE), and so are the studies, news articles, people and places that were written for this game. The parts below keep their own licences.

- [Relate](https://github.com/relatedb/relate), Apache 2.0
- [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) as ONNX in `content/hype_model.onnx`, Apache 2.0
- The [Anthropic library for JavaScript](https://github.com/anthropics/anthropic-sdk-typescript) 1.17.0, Apache 2.0, as one file in `src/anthropic.mjs` with its licence in `src/anthropic.LICENSE`. Only the static website version loads it
- [RAGAS](https://pypi.org/project/ragas/), Apache 2.0, only for the tests
- Pixelify Sans, OFL (`web/PixelifySans-OFL.txt`)
- The PDFs are made with [reportlab](https://www.reportlab.com) (BSD), [matplotlib](https://matplotlib.org) and [numpy](https://numpy.org) (BSD-style licences). None of them ships with the game

**AI use:** Claude Code (Claude Opus 5.5) wrote most of the code, art and sound, and all the texts: the 30 studies with their made-up data, tables and figures, the 12 news articles, the cases and the questions, guided by the author. The first page of every PDF says that it was written by AI for a hackathon. Ask the Lab runs on Claude (`claude-opus-5-5`), and the tests are graded by `claude-haiku-5-5` and `claude-opus-5-5`. The narration of the demo video was made with ElevenLabs.
