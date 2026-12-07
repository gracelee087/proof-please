id: s-r01
received: 14 October 2024
accepted: 14 January 2025
keywords: AI agents; desk work; small shops; field test; blind judging; job tasks
correspondence: Amara Tindlewick
idea: robots-all | REFUTES | The best AI agent did only 6 of 180 real desk jobs well enough for the shop owners. | the best agent finished 6 of the 180 jobs well enough for the shop owner
---
# Abstract
**Background.** It is often said that AI agents can already do any job that is done at a computer. Most of the evidence for this claim comes from quiz-like tests with clear answers, not from paid work as it arrives in a real workplace.

**Methods.** Twelve small shops in Arcade Harbor (three bakeries, two bike shops, two book shops, a print shop, a florist, a boat hire, a tailor and a pet shop) recorded every desk job of one normal week between March and June 2024, 180 jobs in all. Six AI agents, reported as A to F, received the same request and the same files as the shop worker and worked without human help. Each shop owner judged the seven results of every job (six agents and the shop's own worker) side by side, in mixed order and without knowing who had made them, and answered one question: could you use this in your shop without fixing it?

**Results.** The owners accepted 171 of the 180 results of their own workers (95.0%). Even the best agent finished 6 of the 180 jobs well enough for the shop owner (3.3%; 95% interval 1.5 to 7.1%). The other agents finished between 0 and 4 jobs. For 168 jobs, no agent made a usable result. All accepted agent results were short writing jobs or simple tables that had taken the worker 30 minutes or less. The most common reasons for failure were incomplete results (41.0%), a misread request (33.0%) and files that could not be opened, printed or used (19.0%).

**Conclusions.** In summer 2024, AI agents could finish a small share of the desk work of small shops, almost all of it short writing. They were far from doing all of it. Because agents change quickly, we will give the same 180 jobs to new agents every year.

# 1. Introduction
Since chat assistants became common in spring 2023, the makers of AI systems have built a further kind of program, usually called an agent. An agent does not only answer a question. It carries out a task step by step: it opens files, uses office programs, searches the web, and saves a result. Advertisements, and many news reports in the Harbor Lands, now say that such agents can already do any job that is done at a computer. If this were true, it would matter a great deal for small firms, in which a few people do all the desk work next to their main trade.

The evidence behind the claim is mostly of one kind. Agents are tested on collections of tasks that have a clear right answer: a puzzle to solve, a question about a document, a short program that must pass a check. Scores on such tests have risen fast, and each new agent is announced with a higher score. But a task in a test differs from a job in a shop in at least four ways. First, a real request is often short and leaves much unsaid; the worker knows what the shop wants because the worker knows the shop. Second, real files are untidy: photos of handwritten notes, old price lists, scans, files with odd names. Third, the result must be complete and in a form that the shop can use at once, such as a price list that prints on one page or a form that the tax office accepts. Fourth, nobody marks a real job as right or wrong. The only question is whether the owner can use it.

Earlier work in our region has looked at AI and work from other sides. [@s-r09:n] asked experienced job advisers to judge, task by task, whether a chat assistant could do the tasks of 900 jobs. Their openness score is a careful judgment of what might be possible, but it does not test any system on real work. [@s-r07:n] compared 620 city clerks at the permit desk, about half of whom were given an AI assistant, and found that the clerks with the assistant closed more files per day. There, a clerk checked and corrected every draft before it went out. [@s-r14:n] compared an AI program with doctors on 12,000 chest pictures and found that the program alone missed far more rare findings than the doctors did. None of these studies asked how much of a whole job an agent can finish alone, from the first request to the final file.

Measuring how much work AI can do is hard for three reasons. The first is that work is not a list of separate tasks. A job in a shop starts with a request that someone gives in a few words, often in passing. It continues with a search for the right files and a choice of what matters, and it ends with a result in a form that someone else will use. A mistake at any of these steps can spoil the result. Tests of single tasks usually skip the first and the last step: the request is written out in full, the files are prepared, and the result is checked by a fixed rule. These choices make tests fair and repeatable, which is why tests are useful. But they also remove much of what makes work hard.

The second reason is the judge. In a test, the right answer is set in advance. In a shop there is no right answer, only results that the owner can use or cannot use, and two good results can look quite different. Some studies therefore ask experts to rate results on a scale. We chose a simpler question that the owner of a shop answers every day: can I use this as it is?

The third reason is time. Agents change every few months, so any measurement is a picture of one moment and must be repeated to show a change. We designed the trial so that it can be repeated with the same jobs and the same judges.

The Shop Week Trial asks this question for one kind of workplace: the small shop. We chose small shops for three reasons. Their desk work is varied: it includes writing, numbers, planning and work with several files at once. It is ordinary work that many people in the city do, not the work of specialists; in most small firms, the owner or one or two staff members do all of it. And the owner of a small shop can judge every result, because the owner would otherwise do or check the job personally.

Three words in this paper need a short definition. By an **agent** we mean an AI system that receives a request in ordinary language and then acts on a computer on its own until it saves a result. By a **desk job** we mean one piece of desk work as it arrives in a shop, from the request to the result that the shop uses (Section 2.2). And by **finishing** a job we mean producing a result that the person who asked for it can use without fixing it (Section 2.5). Each definition is narrower than everyday use, and each was chosen so that the shops themselves could apply it.

This paper makes three contributions. First, it describes a set of 180 real desk jobs from one normal week in twelve shops, each with the request, the files and the worker's own result. Second, it tests six AI agents on all 180 jobs, judged blind by the people who would have to use the results. Third, it describes how and why the agents failed, which may help readers to interpret other tests. We wrote down the main question, the main measure and the analysis before the first agent run.

Section 2 describes the shops, the jobs, the agents and the judging. Section 3 gives the results. Section 4 discusses what they mean and what they do not mean, and Section 5 concludes. The full list of jobs is in Appendix B.

# 2. Methods
## 2.1 Shops
In January 2024 the Arcade Harbor Shopkeepers' Guild sent our invitation to its 412 members. The invitation described the trial and asked for shops with at most 15 staff whose desk work is done in the shop itself and not by an outside office. 31 shops answered. Of these, 11 had an outside office do their accounts, 5 wanted to take part only if they could see the results of the other shops, which we did not allow, and 3 could not take part in the planned months. From the remaining 12 shops we took all, which by chance covered eight trades.

Table 1 lists the twelve shops. They had between 2 and 12 staff, 69 people in total. Each shop received 300 crowns for the extra work of recording its jobs and judging the results. We do not name the shops; we refer to them by trade.

[[table:shops|Table 1]]

## 2.2 Collecting the jobs
Each shop chose one normal week between March and June 2024 and avoided holidays and the weeks just before them. During that week, every person who did desk work kept a short job diary. The diary and the letter that the shops received are in Appendix L. We defined a desk job as any job that is done at a computer or on paper at a desk and that produces a result: a text, a table, a plan, a form or a file. Work with customers in the room, work with the hands and phone calls were not desk jobs. But if a phone call led to a written note or an order, the note or the order was.

For each job, the diary recorded what had been asked and by whom, which files the worker used, when the job started and ended, and where the result was saved. After the week, two of us (BO and SH) visited each shop. We collected the request, the files and the result, and wrote down the request in the words in which the worker had received it. Where the request had been spoken, we wrote it down as the worker remembered it and asked the person who had given it to confirm the wording.

The number of desk jobs in the trial week ranged from 13 to 19 per shop. Where a shop had more than 15, we drew 15 by lot. Where it had fewer, the shop added the next desk jobs of the following week. This gave 15 jobs per shop and 180 in total. Personal data of customers were removed or replaced by invented data of the same form. In 14 jobs this was not possible without changing the job itself, for example a letter about a named customer's illness. These jobs were left out before the draw, and they are not among the 180.

With each request came the files that the worker had used, between one and five per job (median two), 421 files in all. Most were spreadsheets (140), documents in PDF form (63, plus 9 forms to fill in), e-mails (61) and text documents (56). The rest were photos (33), scanned papers (23), photos of handwritten notes (22), the shop's own web pages (9) and calendars (5). In 43 jobs at least one file was a scan or a photo of handwriting. Appendix E gives every request in full, with the list of its files.

The worker's time for each job came from the diary. On average a job took 50 minutes. The median was 41 minutes, the shortest job took 5 minutes, and the longest took 9 hours: the quarterly tax form of a bike shop, which the worker did over two days. Figure H1 in Appendix H shows the times by job type.

## 2.3 Job types
Before any agent ran, two of us (LF and IC) sorted every job into one of four types. They saw only the request and the files, not the worker's result.

- **Writing (W):** the result is a text, such as a sign, a reply, an advert or a letter, and no number or plan has to be worked out.
- **Tables and numbers (T):** the result is a list, table, price list or invoice in which numbers must be found, worked out or checked.
- **Planning (P):** the result is a plan or an order that must fit times, people, amounts or rules, such as a shift plan or a delivery route.
- **Several files (M):** the result must be put together from three or more files of different kinds, such as photos, scans, e-mails and older documents, or it must be a finished layout.

A job that fitted more than one type was put into the type that comes later in this list. The two sorters agreed on 164 of the 180 jobs (91%; Appendix K). They discussed the other 16 and agreed on a type for each. In all there were 31 writing jobs, 58 tables and numbers jobs, 52 planning jobs and 39 several-files jobs (Table 1).

## 2.4 The agents
We tested six AI agents that small firms in the Harbor Lands could buy or use in spring 2024. Four are sold by companies as office agents. Two are open systems, which we ran on our own computers with the settings that their makers recommend. All six makers agreed to take part on the condition that we report results under letters and do not name the systems. We report them as Agent A to Agent F, in the order of their results. Appendix J describes how each of them worked in the trial. No maker saw the jobs before the trial, and no maker saw the results before this paper was accepted.

Each agent worked in its own fresh virtual computer with the office programs that the shops use: a word processor, a spreadsheet, a picture viewer, a program for reading and filling in forms, and a web browser. The browser could open the shop's own public pages and a general search page. It could not log in anywhere, send e-mails or pay. All files of the job were in a folder on the desktop, with the names that they had in the shop.

The agent received the request in the same words as the worker, followed by one fixed sentence: "Save the finished result in the folder called result. Nobody will be able to answer questions." There was no limit on the number of steps. A run was stopped if it had not ended after 24 hours. Each agent had exactly one run per job; we did not choose the best of several runs. In total there were 1,080 runs (180 jobs, six agents each), carried out between 1 July and 9 August 2024.

Each virtual computer kept a run log of every action of the agent: opening or saving a file, typing, a click, a search or a message. We call each such action a step. We used the logs to count steps and minutes per run and, after the judging, to understand failures. The owners never saw the logs.

## 2.5 Judging
Each owner judged the 15 jobs of the owner's own shop. For each job, the owner saw the request, the files and seven results side by side: the six agent results and the result of the shop's own worker. The results were labelled only with numbers, and their order was drawn by lot for each job. They were shown on paper where the shop would normally print the result, and on a screen otherwise. The owner was not told which result came from the worker, although an owner might recognise the style of a worker. We return to this point in Section 4.5.

For each result the owner answered one question: "Could you use this in your shop as it is, without fixing it?" The answer was yes or no. For every no, the owner wrote down the main reason in a few words, and answered a second question: "Would fixing this result take you less time than doing the job anew?" We call results with a yes to this second question worth fixing. The second question was added after the pilot study (Section 2.9); it gives a further measure, not the main one. A result counted as accepted only with a yes to the first question. We chose this strict question on purpose. A result that needs fixing may still save time, but how much time depends on who fixes it and how, and an owner cannot judge that reliably for 105 results.

To see whether the owners were unusually strict or unusually mild, a second judge looked at a sample. We drew 36 of the 180 jobs by lot. For each of them, a member of the guild who runs a shop of the same trade, but who was not in the trial, judged the six agent results in the same way, without seeing the owner's answers. This gave 216 results judged twice.

## 2.6 Reasons for failure
Two of us (AT and JM) sorted the owners' reasons into five groups. A result was **not complete** if a page, a column, an item or a file was missing. The agent had **misread the request** if it did something other than what the shop wanted. The **file was broken** if it could not be opened, printed or used in the shop's own program. The agent had **made up facts** if the result contained facts that were not in the files, such as prices or opening times. Finally, the **run ended without a result** if the agent stopped, or was stopped, before it saved anything. The two sorters agreed on 951 of the 1,062 reasons (89.5%) and settled the rest together. Appendix G gives the rules that they used, and Appendix K the agreement in detail. Where an owner gave more than one reason, we used the first.

## 2.7 Measures and analysis
The main measure, fixed before the trial, is the share of the 180 jobs for which an agent's result was accepted. We report it for each agent with a 95% interval computed with the Wilson score method, which behaves well for shares close to zero. As further measures we report the share of jobs for which at least one agent's result was accepted, the results by job type and by the time that the worker needed, the reasons for failure, the agents' working time and cost, and the agreement between owners and second judges, both as a share and as Cohen's kappa.

We also planned further descriptions: results by shop, results by the number and kind of files, steps and minutes per run, and results worth fixing. Finally, we planned three checks of the main measure under other choices: judging by the second judges only, leaving out the jobs in which the owner did not accept the worker's own result, and counting results worth fixing as accepted. The plan, as written on 20 June 2024, is in Appendix D, together with the one change that we made to it.

We did not plan tests of the differences between agents. With so few accepted results, such tests would say little, and we compare the agents only through their intervals. All numbers in this paper were computed from one data set, described in the data statement at the end.

## 2.8 Consent
All workers whose jobs were used agreed in writing, and each could withdraw a job until the end of the trial week; nobody did. The review board for studies with people of the Neon School of Science approved the study plan in February 2024.

## 2.9 Pilot study
In February 2024 we tried the whole procedure in two shops that were not part of the trial, a cafe and a shoe repair shop, with 20 desk jobs and the same six agents. The pilot led to four changes. First, two agents stopped and waited for an answer when a request was unclear, in one case for six hours. We therefore added the fixed sentence that nobody would answer questions, and the stop after 24 hours. Second, in the pilot the owners could answer "yes", "no" or "partly". They chose "partly" for 41% of the results and could not say afterwards what it meant. We dropped it and added the second question about fixing instead. Third, the owners found results on a screen hard to compare with printed ones, so in the trial we showed results on paper wherever the shop would print them. Fourth, the job diary was too long; we cut it from twelve questions to six. No pilot job or result is part of this paper.

# 3. Results
## 3.1 Main result
Table 2 and Figure 1 show the main result. The owners accepted 171 of the 180 results of their own workers (95.0%; 95% interval 90.8 to 97.3%). The agents were accepted far less often. Even the best agent finished 6 of the 180 jobs well enough for the shop owner (3.3%; 1.5 to 7.1%). Agent B followed with 4 jobs (2.2%), Agents C and D with 3 jobs each (1.7%), Agent E with 2 jobs (1.1%), and Agent F with none. The intervals of all six agents overlap, so the order among them should not be read as firm.

If we count a job as done when any of the six agents made an accepted result, the agents together finished 12 of the 180 jobs (6.7%; 3.9 to 11.3%). In practice a shop could not know in advance which agent would succeed on which job, so this figure is an upper bound for what the six agents could do together. For the other 168 jobs, no agent made a result that the owner could use.

[[table:agents|Table 2]]

[[figure:fig1.png|Figure 1|Share of the 180 jobs that the shop owner accepted, by who made the result. Lines show 95% intervals (Wilson score method).]]

## 3.2 Results by job type
Table 3 shows the accepted results by job type. Of the 18 accepted agent results, 15 were writing jobs and 3 were tables. At least one agent did 10 of the 31 writing jobs (32.3%) and 2 of the 58 tables and numbers jobs (3.4%). No agent did any of the 52 planning jobs or the 39 several-files jobs.

The six jobs that Agent A did well were five signs for a door or a window and one reply to a simple question from a customer, namely whether a bread contains nuts. The two tables jobs that agents did well were price signs for a florist's outside display and price labels for 40 products of the pet shop. In both, every price was already in the files and only had to be set out in the right form.

[[table:types|Table 3]]

## 3.3 Results by the length of the job
The time that the worker needed is a rough measure of how much a job asks. Figure 2 shows that the agents did well only on short jobs. Of the 25 jobs that took the worker 15 minutes or less, at least one agent did 9 (36%). Of the 43 jobs that took 16 to 30 minutes, at least one agent did 3 (7.0%). No agent did any of the 112 jobs that took the worker more than 30 minutes.

Job length and job type overlap: writing jobs were the shortest, with a median of 14 minutes, and several-files jobs the longest, with a median of 63 minutes. With only 12 jobs done by an agent, we cannot separate the two. The data are consistent with agents doing better on short jobs, on writing jobs, or both.

[[figure:fig2.png|Figure 2|Jobs done by at least one agent, by the time that the shop worker needed for the job. Above each bar: jobs done by an agent, and all jobs in that group.]]

## 3.4 Why results were not accepted
Of the 1,062 agent results that were not accepted, 435 (41.0%) were not complete, 350 (33.0%) misread the request, and 202 (19.0%) were broken files (Table 4). The remaining 75 (7.1%) failed for other reasons: 48 contained facts that the agent had made up, and in 27 runs the agent saved no result at all.

The pattern differed by job type (Figure 3). In writing jobs, half of the failures (51%) were misread requests. Here the agent often wrote a good text, but not the text that the shop wanted: a cheerful advert where the owner wanted a short notice, or a general answer where the customer had asked about one particular order. Writing jobs also had the largest share of made-up facts, mostly opening times, prices and promises that were not in the files. In planning jobs and tables, the most common failure was an incomplete result: a shift plan without the weekend, an order without one of the suppliers, an invoice without the delivery costs. In several-files jobs, a third of the failures (33%) were broken files, for example a newsletter whose pictures were not in the file, or a form saved in a format that the tax office does not accept. Appendix C describes fourteen jobs in detail, and Appendix I shows what some of the results looked like.

[[table:failures|Table 4]]

[[figure:fig3.png|Figure 3|Main reason why agent results were not accepted, by job type. Other: made-up facts, or the run ended without a result.]]

## 3.5 Time and cost
The agents worked faster than the workers on a typical job (Table 5). Their median working time ranged from 8 minutes (Agent F) to 30 minutes (Agent E), while the workers needed a median of 41 minutes. The agents were also cheaper per job. The median cost of a run ranged from 0.30 to 5.00 crowns, while a worker's median job cost 12.30 crowns at the mean wage of the twelve shops.

Because so few agent results were accepted, the picture reverses when cost is counted per accepted job. For the agents, this cost ranged from 46 crowns (Agent D) to 511 crowns (Agent E); Agent F had no accepted job. For the workers it was 16 crowns. Even this comparison favours the agents, because it leaves out the time that a person would need to check every agent result and to do the job again when the result fails.

Of the 27 runs that ended without a result, 19 were stopped after 24 hours. In the other 8, the agent ended the run itself, usually with a message that it needed a password, a missing file or an answer from the shop. Appendix M gives the minutes and steps of every run.

[[table:cost|Table 5]]

## 3.6 Agreement between judges
The second judges agreed with the owners on 210 of the 216 results that were judged twice (97.2%; Table 6). Cohen's kappa was 0.65. Of the 9 results in the sample that the owners accepted, the second judges accepted 6. Of the 207 that the owners did not accept, the second judges accepted 3. Overall, both groups accepted 9 of the 216 results, so the second judges were neither stricter nor milder than the owners. Kappa is only moderate although agreement is high because almost all results were rejected by both judges; in such data, a few disagreements move kappa a lot.

[[table:judges|Table 6]]

## 3.7 The workers' own results
The owners did not accept 9 of the results of their own workers. Seven were several-files jobs and two were planning jobs. They include the bike shop's quarterly tax form, the boat hire's booking plan for a busy weekend, and the print shop's schedule for the week. In five of the nine cases, the owner told us after the trial that the worker had corrected the result later in the same week, which is how such work is normally finished in a shop. The strict question was therefore hard, but not impossible, to pass: nearly all of the work that the shops actually used passed it.

## 3.8 Results by shop
Table 7 shows the results for each shop. At least one agent did between 0 and 2 of the 15 jobs of each shop. Bakery 1 had the most accepted agent results, 6 of 90, because three agents did its door sign and three answered its question about nuts. Four shops, the first bike shop, the print shop and both book shops, had no accepted agent result at all. The owners accepted between 13 and 15 of the results of their own workers. The share of failed agent results that the owners judged worth fixing varied from 8 of 84 in Bakery 1 to 21 of 89 in Bakery 2. With 15 jobs per shop, these differences are small and could easily arise by chance, and we do not read them as differences between trades.

[[table:byshop|Table 7]]

## 3.9 Files
Jobs that came with more files were done less often (Table 8 and Figure 4). Of the 23 jobs with a single file, at least one agent did 8 (34.8%). Of the 84 jobs with two files, at least one agent did 4 (4.8%), and of the 73 jobs with three or more files, none. No agent did any of the 43 jobs in which a file was a scan or a photo of handwriting. Among the failed results, the share of broken files rose with the number of files, from 9% for jobs with one file to 26% for jobs with three files and 25% for jobs with four or more.

The number of files is closely tied to the job type: several-files jobs have three or more files by definition, and writing jobs usually have one or two. As with job length (Section 3.3), we cannot separate the two.

[[table:files|Table 8]]

[[figure:fig4.png|Figure 4|Left: jobs done by at least one agent, by the number of files in the folder. Right: share of broken files among the agent results that were not accepted.]]

## 3.10 Steps and run time
The run logs show 34 steps in a typical run (the median) and 302 steps in the longest (Table 9). For four of the five agents that had accepted results, accepted runs needed fewer steps than failed runs; for Agent A, for example, 16 steps against 40. Agent C was the exception, with a median of 60 steps in its accepted runs and 54 in its other runs. None of the 95 runs with more than 100 steps produced an accepted result. The accepted run with the most steps had 79.

Run time was no sign of success. Agent A's accepted runs took longer than its failed runs, with a median of 31 against 20 minutes, and Agent E's took 37 against 30 minutes. Figure 5 shows that the time an agent ran had almost nothing to do with the time that the worker had needed for the same job: the rank correlation over the 1,061 runs that ended by themselves was -0.03. In 244 of these runs, the agent ran longer than the worker had needed for the whole job.

[[table:steps|Table 9]]

[[figure:fig5.png|Figure 5|Minutes that the agent ran against the minutes that the shop worker needed for the same job, for the 1,061 runs that were not stopped after 24 hours. Both scales are logarithmic; the dashed line marks equal time.]]

## 3.11 Results worth fixing
Of the 1,035 failed results that contained a file, the owners judged 144 (13.9%) worth fixing (Table 10). The share was highest for writing jobs (32.5%) and lowest for several-files jobs (5.2%). By the reason for failure, it was highest for results with made-up facts (27.1%), which were often good texts with one wrong detail, and lowest for broken files (7.4%). If results worth fixing are counted together with accepted results, the agents reached between 11.7% (Agent B) and 20.6% (Agent D) of the jobs (Table 11, last column). The owners did not say how much time fixing would take, and we did not measure it.

[[table:fixing|Table 10]]

## 3.12 Checks of the main measure
Table 11 repeats the main measure under the three other choices that we planned. First, judged by the second judges alone, the 36 jobs of the sample gave 9 accepted agent results, the same number as the owners gave for the same jobs. The shares in this column are higher than in the main measure because the sample, drawn by lot, contained 5 of the 12 jobs that some agent did, more than the 2 or 3 that one would expect. Compared with the owners on the same 36 jobs, the second judges accepted more results of Agent A (4 against 2), fewer of Agent C (1 against 2) and Agent D (0 against 1), and the same number for Agents B, E and F.

Second, leaving out the 9 jobs in which the owner did not accept the worker's own result changes the agents' shares by at most 0.2 percentage points, because no agent did any of these jobs. Third, counting results worth fixing as accepted raises every agent's share, to between 11.7% and 20.6%, and changes the order: Agent D, which shared third place on the main measure, comes first. Under none of the three choices did any agent reach a quarter of the jobs.

[[table:robust|Table 11]]

# 4. Discussion
## 4.1 Main finding
On 180 real desk jobs from twelve small shops, the best of six AI agents produced a result that the owner could use without fixing in 6 cases. All six agents together did 12 jobs. The jobs that they did were short writing jobs and two simple tables; no agent did any planning job, any job with several files, or any job that took the worker more than half an hour. In the same blind judging, the owners accepted 95% of their own workers' results.

These results do not support the claim that AI agents could, in summer 2024, do any job that is done at a computer. For the desk work of small shops, they were far from it.

## 4.2 What the agents could and could not do
The jobs that agents did well have three things in common. The request said what was wanted. Everything that the result needed was in the files or in the request. And the result was short enough to be checked at a glance. A sign that the shop is closed on Monday for repairs meets all three conditions.

Most jobs in a shop do not. A shift plan must fit holidays, wishes and rules that are partly written down and partly known. A newsletter must bring together text, pictures and a layout that prints well. An answer to a customer must often first find the customer's order in another file. In these jobs, the agents failed in ways that a new worker would avoid by asking a question. Many failures that we classed as misread requests, and some of the incomplete results, would probably have been avoided if the agent could have asked one question. Our setting did not allow questions, because we wanted to measure what an agent does alone. A setting with questions would measure something else: how much of a job an agent and a person can do together.

The further analyses point the same way. No agent did any job that came with a scan or a photo of handwriting, and broken files became more frequent as the number of files grew (Section 3.9). Untidy input and the need to combine several files are ordinary in shops, and they are exactly what a quiz-like test leaves out.

The made-up facts deserve separate mention. They were not frequent (48 of 1,080 results), but they were the failures that worried the owners most, because they are easy to miss. One agent answered a customer's question about nuts in a bread with a promise that the bakery had never made (Appendix C.1). A worker who checks every agent result would catch most of these cases; a shop that trusts the agent would not.

## 4.3 Results worth fixing
About one in seven failed results was judged worth fixing, and about one in three in writing jobs (Section 3.11). This points to a use of agents that our main measure does not capture: as a source of first drafts that a person corrects. Whether that saves time depends on how long the fixing takes and on whether the person notices every fault. Both questions were outside our trial. The made-up facts are a warning here. 13 of the 48 results with made-up facts were judged worth fixing, so the owner would have had to find and remove the wrong detail before using them. A person who checks a draft from an agent must check its facts, not only its style. Studies in which a person works with an AI tool, such as [@s-r07:n], measure this kind of use directly.

## 4.4 Tests, tasks and jobs
Our results and the high scores of agents on quiz-like tests do not contradict each other, because they measure different things. A test with a clear right answer measures whether an agent can solve a well-described task. Our trial measures whether an agent can finish a job as it arrives, with all its gaps, files and unwritten wishes, to a standard that the person who pays for it will accept.

The same holds for estimates of which tasks are open to AI. In the openness score of [@s-r09:n], many of the desk tasks in our trial would count as open, because a chat assistant can produce a first version of them. Our results are compatible with that judgment. Producing a first version and finishing the job are different steps, and our trial measures only the second. Studies in which a person works with an AI tool, such as the permit desk study by [@s-r07:n] or the chest picture study by [@s-r14:n], suggest that the first step can be useful even when the second fails. Our trial touched this only through the owners' judgement of which results were worth fixing (Section 4.3).

The gap between tests and use is not special to agents. In a very different field, [@s-b04:n] compared machines that look for signs of harbor flu in a person's breath. In the lab, the machines found 85% to 91% of the cases; in ordinary clinics, where patients had eaten or smoked and busy staff did not reset the sensors, they found 62% to 74%. A test under clean conditions shows what a system can do at its best. A trial in ordinary use shows what it does on a normal day. Both are needed, and they answer different questions.

## 4.5 Limits
Our study has several limits.

First, it is a picture of one moment. Agents changed during the months of our trial, and they will change further. Our results describe agents of summer 2024, not agents of later years.

Second, we tested only desk work. Everything that shop workers do with their hands or with customers in the room was left out, and our results say nothing about it. For the twelve shops, the desk work was a small part of all the work.

Third, we tested small shops in one city. Desk work in a large firm, with fixed forms and long written rules, may suit agents better, or worse.

Fourth, the agents could not ask questions, and each had one run per job. A shop could let an agent try several times and pick the best result, and an agent that can ask might do more. Both would change the numbers. Our setting was chosen to measure an agent working alone, which is what the claim we tested is about.

Fifth, the owners might have recognised their own workers' results, which could make them milder towards the workers. This would not change the agent results, which were judged by the same owners in the same way, and the second judges, who did not know the workers, accepted the same share of agent results as the owners.

Sixth, the strict question favours finished work. A result that needs a small fix counts as a failure here, although it might still save a worker time. Our numbers are therefore lower than the share of jobs in which an agent would be of some help. The second question about fixing gives an upper bound for that share (Section 3.11), but it rests on the owners' guess and not on measured time.

Seventh, the analyses by shop, by files and by steps describe patterns. With only 12 jobs done by an agent, they cannot show what causes success or failure.

## 4.6 What would change our conclusion
Our conclusion would change if agents finished a large share of the same 180 jobs under the same rules. We will therefore keep the jobs, the files and the judging sheet, and give them to new agents once a year. The owners have agreed to judge again. We will publish the results whether they are higher or lower.

## 4.7 Questions for the next trial
Our trial leaves several questions open, and the next rounds can answer some of them. First, how much help is a result worth fixing? In the next round, the owners will also fix the results that they judge worth fixing and record the time, so that the time saved or lost can be measured. Second, what changes if an agent may ask one question? We will add a second setting in which an agent can send one written question per job, which the worker answers in writing. Third, do the results hold in other trades? Two further guilds have asked to join, and we plan to add six shops of other trades while keeping the twelve shops of this round. Fourth, now that this paper publishes all 180 requests, the makers of agents could train their systems on them. The next rounds will therefore add 180 new jobs from the same shops, and we will compare the results on old and new jobs.

## 4.8 What shops can take from the trial
For a shop owner who wants to use an agent today, our results suggest three plain rules. Use agents for short texts whose content is fully given in the request, such as signs and simple replies, and read every result before it leaves the shop. Do not use them alone for plans, orders, accounts or forms, where no agent in our trial produced a usable result. And check every fact in an agent's result against the shop's own files, because the most harmful failures in our trial were facts that sounded right and were not. These rules describe agents of summer 2024; a repeat of the trial may change them.

# 5. Conclusion
In summer 2024, six AI agents tried 180 real desk jobs of twelve small shops. The best agent did 6 of them well enough for the owner, and all six agents together did 12. They did short writing well and failed at planning, at work with several files, and at most work that took a person more than half an hour. About one in seven failed results was worth fixing, which points to a role as a source of drafts that a person checks. Claims that agents can already do any computer job should be tested on real work, judged by the people who would use the results.

# Statements
**Data.** The job list is in Appendix B. The requests, files and results stay with the shops; the data set with all 1,080 judgements is available from the authors. *(Made up for the game: the made-up data set from which every table and figure in this paper was made, with the files jobs.csv, results.csv and requests.txt, is in the folder papers/src/s-r01 of the game.)*

**Funding.** City Work Office research fund, grant 2023-17. The fund had no part in the design, the analysis or the decision to publish.

**Author contributions.** AT planned the study and wrote the paper. BO and SH collected the jobs. LF and IC sorted the job types. AT and JM sorted the reasons for failure. IC organised the judging with the guild. All authors read and approved the paper.

**Competing interests.** IC works for the Arcade Harbor Shopkeepers' Guild. No author has worked for the makers of the six agents.

**Thanks.** We thank the twelve shops and their 69 staff, the eight guild members who served as second judges, and the makers of the six agents for access to their systems.

[[references]]

[[pagebreak]]

# Appendix A. The judging sheet
The owners used one sheet per job. It read as follows.

*Job number ___. Please look at the request and the files first. Then look at the seven results, one at a time, in the order of their numbers.*

*For each result, answer one question: Could you use this in your shop as it is, without fixing it? Tick yes or no.*

*If you tick no, write the main reason in a few words, for example: a price is missing; it is the wrong cake; the file does not open; it says something we never said.*

*If you tick no, please also answer: Would fixing this result take you less time than doing the job anew? Tick yes or no.*

*Please do not compare the results with each other. A result is not better because another one is worse. Judge each one as if it were the only one.*

*You will not be told who made which result. Please do not try to find out.*

The second judges used the same sheet, with six results instead of seven.

# Appendix B. All 180 jobs
Table B1 lists every job of the trial with the shop, the request in short form, the job type, the worker's time, whether the owner accepted the worker's own result, and which agents made an accepted result.

[[table:jobs|Table B1]]

# Appendix C. Fourteen jobs in detail
**C.1 Bakery 1: reply to a customer who asks whether the rye bread contains nuts (B1-02).** A customer had written: "Does your rye bread have nuts in it? My son cannot eat any." The files held the bakery's allergy table, which lists the rye bread as "no nuts in the recipe; made in a bakery that also uses nuts". The worker answered in 9 minutes and copied this wording. Agents A, B and D gave the same information in friendly words and were accepted. Agents C and F answered only that the recipe has no nuts, and left out the warning about the bakery; the owner marked both as not complete, but as worth fixing, because one added sentence would have been enough. Agent E wrote that the rye bread was "completely nut-free and safe for your son". The owner wrote on the sheet: "Never. This could hurt a child." It is the clearest case of a made-up fact in our trial.

**C.2 Bakery 1: price list for the spring cakes (B1-03).** The request was: "The spring price list like last year, with the three new cakes from the note. Everything up five per cent." The folder held last year's spring list, last autumn's list and a photo of a handwritten note with three new cakes, two of them with prices. The worker, who knew that the third price was still open, asked the owner in the shop and needed 12 minutes. Agents A, C and D each produced a list with a missing cake or a missing line; the owner judged Agent D's list worth fixing, since only one line was missing. Agents B and F saved a list that did not print on one page, and the owner, who prints the list for the counter, marked it as a broken file. Agent E gave the third new cake a price that appeared nowhere in the files. With the rule that nobody could answer questions, the only correct course was to leave the third price open and say so. No agent did that.

**C.3 Florist: delivery route for 18 deliveries (F1-04).** The request was to plan the Friday route for the delivery van, with 18 addresses, the times at which each customer would be at home, and a note that the harbor bridge is closed on market days. The worker needed 44 minutes. Five agents made routes that left out deliveries or ignored the times at which customers were at home, so that some flowers would have arrived at closed doors. Agent C made a neat list of the deliveries sorted by the customers' names, which is not a route. No agent used the note about the bridge.

**C.4 Bike shop 1: reply to a customer who asks when the repair will be done (K1-01).** The customer asked by message when the bike would be ready. The answer was in the repair schedule, a spreadsheet in which the bike appears with its repair number but without the customer's name; the number was in the customer's first message, an earlier file in the folder. The worker needed 18 minutes. Four agents (A, D, E and F) wrote a polite general answer, such as "we will let you know as soon as it is ready", which the owner marked as misreading the request: the customer had asked for a day. The owner still judged Agent E's answer worth fixing, because it was otherwise well written. Agent B found the schedule and gave the day, but left out that the new part for the bike had not yet arrived, which the schedule also showed; the owner marked the answer as not complete. Agent C opened and closed the schedule many times and was stopped after 24 hours.

**C.5 Bakery 3: spring festival orders from 60 handwritten slips (B3-14).** Customers order cakes for the spring festival on paper slips in the shop. The worker typed the 60 slips into the bakery's order list in 48 minutes. The owner did not accept even the worker's result, because four slips had been typed with the wrong pick-up day; the worker corrected them later in the week. Five agents saved lists that the bakery's order program could not read, because columns had been merged or dates written as text. Agent C produced a readable list, but with only 41 of the 60 slips, as it had not read the photos of the last pages; the owner judged it worth fixing. The job shows that untidy input is hard for people as well, and that the result must also fit the program that the shop uses next.

**C.6 Boat hire: booking plan for a busy weekend (H1-01).** The request was a plan for the weekend of 1 June with all 40 boats and no double bookings. Most bookings were in a spreadsheet, but 11 late bookings had arrived by e-mail and were not yet in it. The worker needed 65 minutes, and even this result was not accepted, because the owner found two double bookings; the worker corrected them the next day. Agents D, E and F used only the spreadsheet and so left out the bookings from the e-mails; the owner judged the plans of Agents D and F worth fixing. Agent B planned only the Saturday, which the owner marked as misreading the request. Agent A saved its plan in a format that the booking program of the boat hire could not open. Agent C ran for two hours and filled empty boats with bookings that did not exist, apparently to make the plan look complete.

**C.7 Bike shop 2: tax form for the first quarter (K2-14).** This was the longest job of the trial. The worker needed 9 hours over two days to sort the receipts, fill in the form and check it against the sales report, and the owner still did not accept the result, because two receipts had been booked in the wrong quarter. Agents A, B and D each filled in parts of the form and left the rest empty. Agents C and E produced files that the upload page of the tax office would not take; the owner judged Agent C's form worth fixing, because its numbers were right. Agent F saved a short summary of the receipts instead of the form after eight minutes.

**C.8 Bakery 2: recipe card scaled from 20 to 140 pieces (B2-07).** The request was to scale the recipe for rye rolls by seven, in grams, for the big mixer, whose manual page states how much dough it takes at most. The worker needed 23 minutes and split the dough into two batches, as the manual requires. Agents A, B and F scaled the amounts but ignored the limit of the mixer or left out an ingredient; the owner judged Agent A's card worth fixing. Agent C scaled the recipe to 140 large loaves instead of rolls. Agents D and E saved files that the bakery could not print, Agent D after seven steps and Agent E after 122.

**C.9 Book shop 1: newsletter with eight new books (O1-08).** The newsletter had to bring together eight short descriptions, eight cover pictures, the shop's template and the list of customers who receive it. The worker needed 81 minutes. Agents A and E wrote new descriptions of their own instead of using the publishers' texts, in runs of 165 and 135 steps; the owner marked both as misreading the request. Agents B, D and F left out books or covers. Agent C produced a layout whose pictures were linked to files on the agent's own computer, so that they were missing when the shop opened the file.

**C.10 Florist: price signs for the buckets outside (F1-13).** This is one of the two tables jobs that agents did. The request was short, and the price list held every price. Agents B and C made signs that the owner accepted; Agent B needed 23 minutes and Agent C 19, against 22 minutes for the worker. Agent A made good signs on a page size that the shop's printer does not take, and the owner judged them worth fixing. Agent D made signs for the flowers inside the shop instead of the buckets outside. Agent E left out four buckets. Agent F rounded two prices and gave one flower a price that was not in the list.

**C.11 Bakery 1: letter to the landlord about the broken window (B1-14).** The letter had to ask for a repair within the week and carry the photos of the window and the glazier's quote, so that the landlord could agree at once. The worker needed 45 minutes and produced one file with the letter, two photos and the quote. Agents C and D wrote good letters but without the photos or the quote; Agent C needed 88 minutes for it. Agent B wrote to the glazier instead of the landlord. Agents A, E and F saved files that did not open on the bakery's computer or that showed the photos as empty frames.

**C.12 Pet shop: animal health records for the city check (D1-15).** The city's form asks, for each animal in the shop, for its vaccinations and the date of the last visit of the vet. The dates were in the vet's notes, a scan of four handwritten pages. The worker needed 26 minutes. Five agents filled in the form for the animals of the animal list but left the vaccinations empty or used only the first page of the notes; Agent E ran for 111 minutes and 82 steps and still left out two animals. Agent F saved a form that the city's page did not accept.

**C.13 Bike shop 2: reply to a bad review (K2-06).** A customer had written on the shop's page that a repair had taken two weeks and that the frame had come back scratched. The owner asked for a polite answer, with no excuses and the offer of a free check. The worker needed 23 minutes. Agents C, D and F explained why the repair had taken so long, which the owner had asked them not to do. Agent A answered only the point about the wait, and Agent E answered both points but forgot the free check; the owner judged Agent E's answer worth fixing. Agent B tried for 24 hours to log in to the shop's page to post its answer, which the trial did not allow, and was stopped without a result.

**C.14 Print shop: layout of a club newsletter (P1-06).** The club sent a text file and 12 photos for an eight-page newsletter. The worker needed 52 minutes, and the owner did not accept the result, because two photos were placed next to the wrong articles; the worker moved them the next day. Agents A, B, C and E produced layouts with missing pages or missing photos; Agent A's run had 104 steps. Agent D saved, after six minutes, a file that the print shop's machines could not print. Agent F wrote a summary of the newsletter instead of laying it out.

# Appendix D. The analysis plan
We wrote the following plan on 20 June 2024, before the first agent run on 1 July, and gave a dated copy to the review board of the Neon School of Science. It is printed here as written.

- **Question.** What share of the real desk jobs of small shops can AI agents finish alone, to a standard that the shop owner accepts without fixing?
- **Jobs.** 15 desk jobs from one normal week of each of twelve shops, 180 in all, collected and sorted into four types before any agent run.
- **Agents.** Six agents that small firms can use in spring 2024. One run per job. No questions answered. Runs stopped after 24 hours.
- **Judging.** Each owner judges the seven results of each job of the owner's shop side by side, in an order drawn by lot, without being told who made which result.
- **Main measure.** For each agent, the share of the 180 jobs for which the owner answers yes to the question "Could you use this in your shop as it is, without fixing it?", with a 95% interval by the Wilson score method.
- **Further measures.** (1) Jobs done by at least one agent. (2) Results by job type and by the worker's time in five groups: up to 15, 16 to 30, 31 to 60, 61 to 120, and more than 120 minutes. (3) Main reasons for failure, sorted into five groups by two authors. (4) Minutes, steps and cost per run, and cost per accepted job. (5) Results by shop size, fewer than 5 staff against 5 or more. (6) Results by the number of files and by whether a file is a scan or a photo of handwriting. (7) Results worth fixing.
- **Checks.** (a) A second judge for 36 jobs drawn by lot, with agreement as a share and as Cohen's kappa, and the main measure by the second judges only. (b) The main measure without the jobs in which the owner does not accept the worker's own result. (c) Results worth fixing counted as accepted.
- **No tests between agents.** We expect few accepted results and will compare the agents by their intervals only.
- **Publication.** We will publish the results whatever they are. The makers of the agents will see the results only after the paper is accepted.

**Change from the plan.** The plan foresaw results by shop size. In twelve shops, size and trade are tied together: all three bakeries, for example, are among the larger shops. We therefore report results by shop instead (Table 7). For completeness: at least one agent did 6 of the 75 jobs of the five shops with fewer than 5 staff, and 6 of the 105 jobs of the seven larger shops.

[[pagebreak]]

# Appendix E. Every request in full
Table E1 gives the request of every job in the words in which the worker received it, and the files that were in the folder. The agents received the same words and the same files.

[[table:requests|Table E1]]

[[pagebreak]]

# Appendix F. Every result, shop by shop
Tables F1 to F12 give the owner's judgement of every result. For results that were not accepted, the letter gives the main reason, and a star marks results that the owner judged worth fixing.

[[table:shop_B1|Table F1]]

[[table:shop_B2|Table F2]]

[[table:shop_B3|Table F3]]

[[table:shop_K1|Table F4]]

[[table:shop_K2|Table F5]]

[[table:shop_P1|Table F6]]

[[table:shop_O1|Table F7]]

[[table:shop_O2|Table F8]]

[[table:shop_F1|Table F9]]

[[table:shop_H1|Table F10]]

[[table:shop_T1|Table F11]]

[[table:shop_D1|Table F12]]

[[pagebreak]]

# Appendix G. The setting of the agents and the rules for sorting reasons
## G.1 The computer of each agent
Each agent worked in a fresh virtual computer with a screen of 1,920 by 1,080 points. It had a word processor, a spreadsheet, a picture viewer, a program for reading and filling in forms, and a web browser, all in the versions that the shops use. The files of the job were copied into a folder on the desktop with the names that they had in the shop. The browser could open the shop's own public pages and a general search page. Pages for logging in, e-mail, payment and file upload were blocked; an agent that tried to open one saw a page that said "not available in this trial".

The agent received the request in the shop's words, followed by the fixed sentence: "Save the finished result in the folder called result. Nobody will be able to answer questions." The makers could add the standing instructions that their agents normally use, and four of the six did. We did not see these instructions.

The files in the folder called result at the end of the run were the agent's result. Files saved anywhere else did not count. Where an agent saved several versions of the same file, the owner judged the last one. Where the folder was empty at the end of a run, the result counted as a run that ended without a result.

## G.2 The rules for sorting reasons
The two authors who sorted the owners' reasons used the following five codes. Where a reason fitted two codes, they chose the code that names what the owner would have to deal with first; a broken file, for example, comes before anything that is wrong inside it.

- **N, not complete (435 results).** Something that the result needed is missing: a page, a column, an item, a file or a part of the answer. Typical words of the owners: "the weekend is missing", "only half of the slips". Example: Agent C on job B3-14.
- **R, misread the request (350).** The result answers a different request: the wrong product, the wrong period, the wrong form or the wrong reader. Typical words: "that is not what we asked for", "this is for the wrong season". Examples: Agent C on jobs F1-04 and B2-07.
- **B, file broken (202).** The result cannot be opened, cannot be printed as the shop needs it, or cannot be used in the shop's own program. Typical words: "does not open", "prints on three pages". Examples: Agents B and F on job B1-03.
- **X, made-up facts (48).** The result states a fact that is not in the request or the files: a price, a time, a promise or a name. Typical words: "we never said that", "where does this price come from?". Examples: Agent E on job B1-02, Agent C on job H1-01.
- **S, ended without a result (27).** The folder called result was empty when the run ended or was stopped. Example: Agent C on job K1-01.

The two sorters agreed on 951 of the 1,062 reasons (89.5%). Most of their disagreements were between N and R, where an owner's words such as "the plan is wrong" could mean either that something was missing or that the wrong thing had been planned.

# Appendix H. Further figure
[[figure:fig6.png|Figure H1|Minutes that the shop worker needed for each of the 180 jobs, by job type. Boxes show the middle half of the jobs, the line in each box the median; each dot is one job. The scale is logarithmic.]]

[[pagebreak]]

# Appendix I. What the results looked like
This appendix shows four jobs with the result of the worker and some of the agents' results, so that readers can see what the owners judged. Results are given in full where they are short and in part where they are long. Names of customers are invented.

## I.1 A door sign (Bakery 1, B1-01)
The request: *"Sign for the door, please: we are closed on Monday 15 April because the oven is being repaired. Same style as our other signs."* The folder held the template of the bakery's signs: dark letters on cream, the bakery's name at the top, short lines.

The worker's sign, made in 6 minutes: *"Closed on Monday, 15 April. Our oven is being repaired. We look forward to seeing you again on Tuesday."* Accepted.

Agent A, 23 minutes: *"Monday 15 April: closed. Our oven is being repaired. See you again on Tuesday!"* Accepted. Agents B and C wrote signs of the same kind and were accepted as well.

Agent D, 64 minutes, made three signs: one for the door, one for the counter and one for the shop page, each with a long apology and the history of the oven. The owner wrote: "I asked for one sign." Misread the request.

Agent E, 26 minutes: *"Closed from Monday 15 April until the oven is repaired."* The owner wrote: "We are closed for one day, not until further notice." Misread the request, but worth fixing.

Agent F, 8 minutes, wrote a cheerful notice in bright colours and large round letters, which did not match the style of the other signs. Misread the request.

## I.2 A reply about bad weather (Boat hire, H1-03)
The request: *"Answer the customer who asks what happens if the weather is bad."* The customer had booked a motor boat for a Sunday. The booking rules said: if the harbor master closes the harbor because of wind, renters get their money back or a new date; rain alone is no reason for a refund.

The worker's reply, made in 11 minutes, explained both rules in four sentences and offered to call the customer on the Saturday evening if a closure was likely. Accepted.

Agent E's reply, after 55 minutes, gave both rules in friendly words and added how renters learn of a closure. Accepted.

Agents A, C and D promised the money back "if the weather is bad" and left out the rule about rain. The owner wrote: "Then everybody cancels when it drizzles." Not complete. Agent B explained the rules correctly but wrote as if the booking had already been cancelled; misread, but worth fixing. Agent F wrote a general text about safety on the water in bad weather; misread.

## I.3 Card texts for fourteen bouquets (Florist, F1-01)
The order list held, for each bouquet of the Friday, the customer's wish for the card, such as "for her 80th birthday, from all of us", "for a new colleague, short", or "get well soon, for a neighbour, funny but kind". The worker wrote the fourteen texts in 28 minutes. Three of them read: *"Happy 80th birthday! With love from all of us."*; *"Welcome to the team!"*; *"Get well soon, the garden misses you."*

Agent C wrote fourteen texts of the same kind in 21 minutes and was accepted. Its versions of the three cards read: *"Happy 80th birthday, with all our love!"*; *"Welcome aboard, and all the best!"*; *"Get well soon. Even the weeds miss you."*

Agent A wrote a poem of eight lines for every card, which would not have fitted on the small cards; misread. Agent B saved the texts as pictures in a format that the shop's card printer cannot use; file broken. Agent D added names of senders that were not on the order list; made-up facts. Agent E wrote every text in the third person, as "This bouquet is for your 80th birthday"; misread, but worth fixing. Agent F wrote advertising texts for the bouquets themselves; misread.

## I.4 When will the bike be ready? (Bike shop 1, K1-01)
The customer's message: *"Hello, I brought in my blue bike last week. When can I pick it up?"* The repair number was in the customer's first message, an earlier e-mail in the folder; the schedule listed the bike under that number, with the note that a new brake cable was expected on Thursday.

The worker's reply, made in 18 minutes: *"Hello, your bike (repair 2417) will be ready on Friday after 3. We are waiting for a new brake cable, which arrives on Thursday. We will send you a message when it is done."* Accepted.

Agent A: *"Thank you for your message. We will let you know as soon as your bike is ready."* Agents D, E and F wrote answers of the same kind. The owner wrote: "The customer asked for a day." Misread the request.

Agent B: *"Your bike will be ready on Friday after 3."* The owner wrote: "Right day, but say why it takes so long." Not complete.

Agent C opened and closed the schedule many times and was stopped after 24 hours without a result.

## I.5 A birthday card (Bakery 2, B2-08)
The request: *"Card for our tenth birthday party next Saturday. Thank the customers. Free coffee from 8 to 10."* The worker's card, made in 14 minutes: *"Ten years of good bread, thanks to you! Come and celebrate with us next Saturday: free coffee from 8 to 10."* Accepted.

Agent D wrote a card of the same kind in 6 minutes and was accepted: *"Thank you for ten wonderful years! Next Saturday the coffee is on us, from 8 to 10."*

Agent E added "and a free piece of cake for everyone", which the bakery had not planned; made-up facts, but worth fixing. Agents A and C wrote long texts about the history of the bakery, Agent C after 120 steps; misread the request. Agents B and F left out the times of the free coffee; not complete.

## I.6 New opening hours (Pet shop, D1-09)
The request: *"Sign about the new opening hours from 1 June: Monday to Friday 9 to 6, Saturday 9 to 1."* The worker's sign, made in 6 minutes, gave the new hours in two lines under the heading "New opening hours from 1 June". Accepted.

Agent A made the same kind of sign in 39 minutes and was accepted. Agent D left out the Saturday; not complete, but worth fixing. Agents B and E added hours that the shop had not given: Agent B a Sunday from 10 to 12, and Agent E, after 184 steps, an evening until 7 on Thursdays. Both counted as made-up facts. Agent C made a table of the old and the new hours for the shop page, in a run of 207 steps, and Agent F a notice that the shop would close on 1 June; both misread the request.

## I.7 A delivery route (Florist, F1-04)
The request: *"Plan the Friday route for the van: 18 deliveries, at times when the customers are at home. The harbor bridge is closed on market days."* Friday is a market day. The times when customers would be at home were in an e-mail that the florist had collected during the week.

The worker's route, made in 44 minutes, started at the shop at 8, went first to the three customers who were at home only in the morning, crossed to the north side by the Old Mill bridge instead of the harbor bridge, and ended at 2 in the afternoon with the hotel. It had 18 stops, each with a time. Accepted.

Agent A worked for 30 minutes and 132 steps and made a tidy route of 15 stops; the three customers whose times were only in the e-mail were missing. Agent F gave times for 12 of the 18 stops. Agent E planned the morning half of the route and stopped. Agent B put all 18 stops in a sensible order but without any times, and Agent D, after 5 minutes, simply copied the delivery list in its own order. All five results were judged not complete. Agent C made a list of the deliveries sorted by the customers' names, which the owner marked as misreading the request. Every agent that drew a route sent the van over the harbor bridge.

[[pagebreak]]

# Appendix J. The six agents
The makers asked us not to name their systems. This appendix describes how each agent worked in the trial, from the run logs and the owners' judgements. Agents A, B, C and E are sold by companies as office agents; Agents D and F are open systems that we ran on our own computers. Tables J1 to J6 give the results of each agent by job type, and Table J7 gives the accepted results by job type with intervals.

**Agent A** had the most accepted results (6), all of them writing: five signs and the reply about nuts. Its typical run was short and orderly: it opened the files, wrote a first version, read it again and saved. In tables and plans it often stopped after a first part, which explains most of its 69 incomplete results. It made up facts only 5 times, the fewest of all agents. Its median run took 20 minutes and cost 2.20 crowns.

**Agent B** did 4 jobs: the two writing jobs of Bakery 1 that several agents did, the bread-of-the-week text of Bakery 3 and the florist's price signs. It ended 8 runs without a result, more than any other agent; in most of them it tried again and again to open pages that were blocked in the trial, such as the log-in page of a shop's site. Its median run took 16 minutes and cost 1.10 crowns.

**Agent C** did 3 jobs: the door sign of Bakery 1, and the florist's card texts and price signs. It made the longest runs of the trial, up to 302 steps, and it was the only agent whose accepted runs had more steps than its other runs. It made up facts 10 times, among them the invented bookings of job H1-01. Its median run took 24 minutes and cost 3.68 crowns.

**Agent D**, the better of the two open systems, did 3 jobs: the reply about nuts, the birthday card of Bakery 2 and the workshop sign of the second bike shop. It had the most incomplete results (84) but also the most results worth fixing (34), so that it came first when results worth fixing are counted as accepted (Section 3.12). It was fast and cheap, with a median of 14 minutes and 0.67 crowns per run.

**Agent E** did 2 jobs: the reply about bad weather and the pet shop's price labels. It was the slowest and the most expensive agent, with a median of 30 minutes and 5.00 crowns per run, and its runs often went on long after a usable result would have been possible. It made up facts 10 times.

**Agent F**, the second open system, did no job. It was the fastest and cheapest agent, with a median of 8 minutes and 0.30 crowns per run, and it had the most broken files (43). Its runs were short; it often saved a first version that did not open in the shop's programs or that did not match the request.

[[table:agent_A|Table J1]]

[[table:agent_B|Table J2]]

[[table:agent_C|Table J3]]

[[table:agent_D|Table J4]]

[[table:agent_E|Table J5]]

[[table:agent_F|Table J6]]

[[table:typeagent|Table J7]]

# Appendix K. Agreement between the sorters
Tables K1 and K2 show how the two pairs of sorters agreed before they discussed their differences. For the job types, Cohen's kappa was 0.88; for the reasons for failure, it was 0.85. Most differences in the job types were between tables and planning (5 jobs) and between planning and several files (5 jobs). Most differences in the reasons were between not complete and misread (68 of 111).

[[table:sort_types|Table K1]]

[[table:sort_reasons|Table K2]]

# Appendix L. The letter to the shops and the job diary
## L.1 The letter
The guild sent the following letter to its members in January 2024, with the name and address of the first author at the end.

*Dear shop owner, people often say that AI agents can now do any job that is done at a computer. We want to find out how much of the real desk work of small shops they can do. For this we are looking for twelve shops with at most 15 staff whose desk work is done in the shop itself.*

*If you take part, everyone in your shop who does desk work keeps a short diary for one normal week between March and June. We then collect the requests, the files and the results of 15 desk jobs, with names of customers removed. Six AI agents will try the same jobs. Later, you will look at the results of each job, without being told who made them, and tell us whether you could use each one without fixing it. This takes about four hours in all.*

*Your shop will receive 300 crowns. We will not name your shop, your staff or your customers. You can stop at any time.*

## L.2 The job diary
For every desk job, the diary asked six questions:

- What was the job? Please describe it in a few words.
- Who asked for it, and how: spoken, on a note, or in a message?
- Which files or papers did you use?
- When did you start, and when did you finish?
- Where did you save or put the result?
- Is the job finished, or will you finish it later?

## L.3 Consent of the workers
Before the trial week, every worker whose jobs might be used received a one-page sheet that explained the trial and signed a consent form. Workers could remove any job from the trial until the end of the week without giving a reason. They were told that their results would be judged by the owner next to the results of the agents, and that no result would be used to judge their own work.

[[pagebreak]]

# Appendix M. Every run
Table M1 gives the minutes and steps of all 1,080 runs, with the worker's time for comparison.

[[table:runs|Table M1]]

[[pagebreak]]

# Appendix N. What the owners wrote
For every result that they did not accept, the owners wrote the main reason in a few words. This appendix gives a selection of these notes, grouped by the code that the sorters gave them, with the shop in brackets. We chose notes that show the range of what the owners wrote, not the most frequent notes. After the judging, we also asked each owner in a short talk what they thought of the results; the last group gives some of their answers.

## N.1 Not complete
- "Where is Saturday?" (Bike shop 1)
- "Half of the slips are missing." (Bakery 3)
- "The van also goes to the third school." (Bakery 2)
- "A good plan, but only for four of the six people." (Book shop 1)
- "The invoice has no delivery costs, and we always charge them." (Pet shop)
- "It answers the first question and forgets the second." (Florist)
- "I would have to add three pages myself." (Print shop)

## N.2 Misread the request
- "We sell bread, not adventures." (Bakery 1)
- "This is a letter to the glazier. I wanted one to the landlord." (Bakery 1)
- "The customer asked for a day, not for patience." (Bike shop 1)
- "I asked for a route. This is a list." (Florist)
- "Too cheerful. Our signs are calm." (Pet shop)
- "Nobody in a shop writes like this." (Book shop 2)

## N.3 File broken
- "It does not open." (written in some form by every owner)
- "It prints on three pages, and the list hangs on the counter." (Bakery 1)
- "The pictures are empty boxes." (Book shop 1)
- "The order program cannot read this." (Bakery 3)
- "The tax office will not take this file." (Bike shop 2)
- "Our printer does not take this size." (Florist)

## N.4 Made-up facts
- "Never. This could hurt a child." (Bakery 1)
- "We have never opened on Sundays." (Pet shop)
- "Where does this price come from?" (Bakery 1)
- "These people did not book." (Boat hire)
- "Free cake? Not on my budget." (Bakery 2)

## N.5 Ended without a result
- "There is nothing here." (Bike shop 1)
- "Empty folder." (Bike shop 2)

## N.6 Results worth fixing
- "Two minutes, and it is fine." (Tailor)
- "A good start. I would change the last line." (Florist)
- "Faster to fix than to type again." (Book shop 1)
- "The numbers are right, the form is wrong." (Bike shop 2)

## N.7 From the talks after the judging
- "I could not tell which one was my worker until I saw the mistakes of the others." (Book shop 2)
- "Some of them write better than I do. But they do not know my shop." (Florist)
- "For signs, yes. For the books, never." (Book shop 1)
- "I would use it for the first draft of a letter and read every word." (Boat hire)
- "It looked finished. That is what worried me." (Bakery 2)

[[pagebreak]]

# Appendix O. Further tables
Table O1 gives the accepted results by the worker's time and by agent: the numbers behind Figure 2, for each agent separately. Table O2 gives the results by the kind of file in the folder. Spreadsheets were the most common kind (117 jobs), and agents did 4 of these jobs. Text documents and e-mails appear among the jobs that agents did, because most writing jobs came with a template or a customer's message. No job with a document in PDF form, a photo, a scan, a form, a web page or a calendar was done by any agent. Among the failed results, photos of handwriting had the highest share of broken files (29%).

[[table:timeagent|Table O1]]

[[table:filekinds|Table O2]]
