id: s-r02
received: 4 June 2026
accepted: 28 September 2026
keywords: AI agents; desk work; small shops; repeated field test; blind judging; change over time
correspondence: Amara Tindlewick
authors: Amara Tindlewick [1]; Ji-ho Marrowby [1]; Leila Fenwright [1]; Rafi Wintermere [2]; Sunniva Harborne [3]
affiliations: Department of Computing, Neon School of Science | Survey Unit, Arcade Harbor University | School of Business, Arcade Harbor University
idea: robots-all | REFUTES | One year later the best AI agent did 61 of the same 180 desk jobs well: many more, but still not all. | the best agent now finished 61 of the 180 jobs
idea: robots-future | UNSURE | The share rose from 3% to 34% in one year. The authors say two measurements are too few to tell what comes next. | two points are too few to draw a line into the future
---
# Abstract
**Background.** In 2025 we reported the first round of the Shop Week Trial: on 180 real desk jobs of twelve small shops, the best of six AI agents produced a result that the shop owner could use without fixing in 6 cases. We promised to repeat the trial with new agents. This paper reports the second round.

**Methods.** Eight AI agents that came out between September 2025 and February 2026 tried the same 180 jobs, with the same requests, the same files and the same rules as in the first round. Eleven of the twelve shop owners judged the results again, blind and in mixed order, with the same question: could you use this in your shop without fixing it? One shop had closed, and a baker from the same street judged its 15 jobs. To check whether the owners judged as before, we mixed 60 results of the first round into the new ones.

**Results.** In the new round, the best agent now finished 61 of the 180 jobs (33.9%; 95% interval 27.4 to 41.1%), against 6 in the first round. The middle agent of the eight finished 39 and the weakest 22, so every new agent did better than the best agent of the first round. At least one agent finished 86 jobs. The gain was largest for writing jobs (best agent 24 of 31) and tables (26 of 58), and small for planning jobs (9 of 52) and jobs with several files (2 of 39). The owners gave the same answer as in the first round for 55 of the 60 old results.

**Conclusions.** The best agent did ten times as many of these jobs as the best agent of the first round, and still did not do two thirds of them. We do not turn the two results into a forecast: two points are too few to draw a line into the future.

# 1. Introduction
A test of AI systems is a picture of one moment. In the first round of the Shop Week Trial [@s-r01], twelve small shops in Arcade Harbor recorded every desk job of one normal week, 180 jobs in all, and six AI agents tried each job alone. The shop owners judged the results without knowing who had made them. The best agent finished 6 of the 180 jobs well enough for the owner; all six agents together finished 12. The agents did short writing jobs well and failed at planning, at work with several files, and at most work that took a person more than half an hour.

After the first report, readers drew two opposite conclusions. Some read it as proof that AI would not do the desk work of small shops for a long time. Others pointed out that agents change every few months and expected that the next round would show most of the jobs done. Both groups were guessing. The first report was designed so that the guess could be replaced by a measurement: the same jobs, the same files and the same judges, given to new agents.

This paper reports that measurement. We asked three questions. How many of the same 180 jobs do the agents of early 2026 finish well enough for the owners? Which jobs did they now finish, and which not? And did the owners judge in the same way as before, so that the two rounds can be compared?

We also asked what the two rounds together say about the future. Our answer to that question is short, and we give our reasons in Section 4.4.

Section 2 describes what we kept from the first round and what we changed. Section 3 gives the results and Section 4 discusses them.

# 2. Methods
## 2.1 What stayed the same
The second round used the same 180 jobs as the first: 15 desk jobs from each of twelve small shops in Arcade Harbor, namely three bakeries, two bike shops, two book shops, a print shop, a florist, a boat hire, a tailor and a pet shop. Each job consisted of the request, in the words in which the worker had received it, and the files that the worker had used. The job types were those of the first round: 31 writing jobs, 58 tables and numbers jobs, 52 planning jobs and 39 several-files jobs. The worker's own result and the worker's time came from the first round.

Each agent worked in its own fresh virtual computer with the same office programs and the same limits as in the first round: a web browser that could open the shop's own public pages and a general search page, but could not log in anywhere, send e-mails or pay. The agent received the request followed by the same fixed sentence: "Save the finished result in the folder called result. Nobody will be able to answer questions." A run was stopped if it had not ended after 24 hours, and each agent had exactly one run per job.

The judging question was the same: "Could you use this in your shop as it is, without fixing it?" For every no, the owner wrote down the main reason and said whether fixing the result would take less time than doing the job anew. Two of us (AT and JM) sorted the reasons into the same five groups as before, with the same written rules.

The main measure was the same: the share of the 180 jobs for which an agent's result was accepted, with a 95% interval computed with the Wilson score method.

## 2.2 The agents
We tested eight AI agents that small firms in the Harbor Lands could buy or use in early 2026 and that had come out between September 2025 and February 2026. Five came from makers whose agents had taken part in the first round; three came from makers that were new to the trial. Six are sold as office agents, and two are open systems, which we ran on our own computers with the settings that their makers recommend. As in the first round, all makers agreed on the condition that we report results under letters. We report them as Agent G to Agent N, in the order of their results; the letters continue those of the first round, so that no letter stands for two systems. No maker saw the results before this paper was accepted.

The 1,440 runs (180 jobs, eight agents each) were carried out between 2 and 27 March 2026.

## 2.3 Judging
The judging took place in April 2026. Each owner judged the 15 jobs of the owner's shop. For each job, the owner saw the request, the files and the results side by side: the eight new agent results and the result of the shop's own worker from the first round. As before, the results were labelled only with numbers and their order was drawn by lot for each job.

Bakery 2 had closed in autumn 2025. Its 15 jobs were judged by the owner of a bakery in the same street, which had not taken part in the trial. Before the judging, this baker spent one hour with one of us going through the judging sheet and the 15 jobs, without seeing any results.

To see whether the owners judged in the same way as in the first round, we mixed 60 results of the first round into the new ones: all 18 agent results that had been accepted in the first round, and 42 results drawn by lot from the 1,062 that had not. These results were shown as further numbered results, and the owners were not told that some results were old. The worker's own result, which every owner had already judged in the first round, served as a second check.

## 2.4 What we changed
In the first report we wrote down four plans for the next rounds. We carried out one of them in this round and postponed three.

First, we said that the owners would fix the results that they judged worth fixing, and record the time. In this round, the owners did this for the best agent, Agent G. We had decided before the judging that we would do it for one agent only, because fixing the results of all eight agents would have meant several hundred results and more work than the shops could give. We chose the agent with the most accepted results, which we learned after the judging, so that the fixing was done in the first two weeks of May 2026.

Second, we said that we would add a setting in which an agent could send one written question per job. We postponed this, because the questions would have to be answered by the workers who had done the jobs in 2024, and in four shops some of these workers had left. Third, we said that we would add six shops of other trades; we postponed this to the next round as well, to keep this round comparable with the first. Fourth, we said that we would add 180 new jobs from the same shops, so that results on old and new jobs could be compared. The new jobs need a new job week in each shop. These weeks began in spring 2026, and the new jobs will be part of the next round. We return to the reason for this plan in Section 4.5.

## 2.5 Plan of the analysis
We wrote down the main measure, the further measures and the comparisons with the first round in a note of 23 February 2026, before the first run. The further measures were the results by job type, by the worker's time and by the files, the share of jobs done by at least one agent, the reasons for failure, the time and cost of the runs, the agreement between the two rounds of judging, and the fixing time for one agent. As in the first round, we did not plan tests of differences between agents.

# 3. Results
## 3.1 Main result
In the new round, the best agent now finished 61 of the 180 jobs (Table 1 and Figure 1). This is 33.9% of the jobs, with a 95% interval from 27.4% to 41.1%. In the first round, the best agent had finished 6 jobs (3.3%). The next agents followed with 50 jobs (Agent H) and 43 jobs (Agent I). Agents J and K both finished 39, so the middle agent of the eight finished 39 jobs. The weakest new agent, Agent N, finished 22. Every new agent was better than the best agent of the first round. The intervals of Agents G and H overlap, so the order at the top is not firm.

At least one of the eight agents finished 86 of the 180 jobs (47.8%; 40.6 to 55.0%), against 12 in the first round. For 94 jobs, no agent produced a result that the owner could use without fixing it. So 119 of the 180 jobs were still not done well enough by the best agent.

The owners accepted 170 of the 180 results of their own workers (94.4%), against 171 in the first round.

[[table:agents|Table 1]]

[[figure:fig1.png|Figure 1|Share of the 180 jobs that the shop owner accepted, for the six agents of the first round (grey) and the eight agents of the second round (blue). Lines show 95% intervals (Wilson score method).]]

## 3.2 Results by job type
The gain was not the same for all kinds of jobs (Table 2 and Figure 2). For writing jobs, the best agent did 24 of 31, and every one of the 31 writing jobs was done by at least one agent. For tables and numbers jobs, the best agent did 26 of 58, against none in the first round. For planning jobs it did 9 of 52, and for several-files jobs 2 of 39. In the first round, no agent had done any planning job or any several-files job.

The planning jobs that the best agent did included an order of parts for 12 waiting repairs, an order of school books for a class list, an event plan for a poetry night and a feeding plan for the pet shop's fish and birds. The two several-files jobs that it did were a menu card with photos for the cafe corner of a bakery and a concert poster made from a phone photo and a text. Of the seven shift plans, only one, the Saturday plan of the first book shop, was done by any agent. No agent did the florist's delivery route for 18 deliveries, the repair schedule of the first bike shop or the print shop's weekly schedule.

[[table:types|Table 2]]

[[figure:fig2.png|Figure 2|Jobs finished by job type: by at least one agent of the first round, by the best agent of the second round, and by at least one agent of the second round.]]

## 3.3 Results by the length of the job
As in the first round, the agents did best on short jobs (Table 3 and Figure 3). Of the 25 jobs that took the worker 15 minutes or less, the best agent did 21 (84%). Of the 43 jobs that took 16 to 30 minutes, it did 19 (44%). Of the 62 jobs that took 31 to 60 minutes, it did 16 (26%), and of the 43 jobs that took 61 to 120 minutes, 5 (12%). None of the seven jobs that took the worker more than two hours was done by any agent.

The difference from the first round is clearest in the middle. In the first round, no agent did any job that had taken the worker more than 30 minutes. In this round, the best agent did 21 of the 105 jobs that took the worker between 31 and 120 minutes.

[[table:length|Table 3]]

[[figure:fig3.png|Figure 3|Jobs finished by the time that the shop worker needed for the job: by at least one agent of the first round, and by the best agent of the second round.]]

## 3.4 Files
Jobs with more files were still done less often (Table 4). The best agent did 15 of the 23 jobs with one file, 37 of the 84 jobs with two files, and 9 of the 73 jobs with three or more files. Of the 43 jobs in which at least one file was a scan or a photo of handwriting, the best agent did 6, and at least one agent did 14. In the first round, no agent had done any of these jobs.

[[table:files|Table 4]]

## 3.5 Why results were not accepted
Of the 1,440 new agent results, 1,125 were not accepted. Their reasons differed from those of the first round (Table 5). Incomplete results became more common: 51.6% of the failures, against 41.0%. Misread requests became less common: 21.5%, against 33.0%. Broken files fell slightly, from 19.0% to 15.8%. Results with made-up facts rose from 4.5% to 8.2% of the failures, or from 48 to 92 results. Runs that ended without a result stayed rare (2.9%).

In plain words: the new agents more often understood what the shop wanted and delivered a file that worked, but the result was still often missing a part. A shift plan without the Saturday, a stock list without the second shelf, a reply that answered two of a customer's three questions: these were the typical failures of this round.

The pattern by job type (Table 6) shows where the made-up facts came from. Among the few writing results that failed, 29% contained facts that were not in the files, mostly opening times, prices and delivery dates. In several-files jobs, a broken file was the most common reason (38%), just ahead of incomplete results (37%), for example a flyer whose pictures were missing when it was printed.

[[table:failures|Table 5]]

[[table:failtypes|Table 6]]

## 3.6 Fixing the results of Agent G
Of the 119 results of Agent G that were not accepted, the owners judged 32 worth fixing. For these 32 results, the owner or the worker who had done the job in 2024 fixed the result and noted the time (Table 7). Fixing took a median of 20 minutes, while the worker had needed a median of 54 minutes for the same jobs. In 2 of the 32 cases, fixing took longer than the worker's own time had. In all, fixing took 1,140 minutes, against 1,946 minutes for the workers.

These numbers describe only the results that the owners judged worth fixing. They leave out the time needed to read the 61 accepted results, which a careful shop would also do, and the 87 results that were neither accepted nor worth fixing, for which the job had to be done anew after a look at the agent's result.

[[table:fixing|Table 7]]

## 3.7 Did the owners judge as before?
The owners gave the same answer as in the first round for 55 of the 60 old results (92%; Table 8). Of the 18 agent results that had been accepted in the first round, they accepted 15 again; of the 42 that had not been accepted, they again did not accept 40. Cohen's kappa was 0.80. The eleven owners who judged in both rounds also gave the same answer as before for all 165 results of their own workers. The new judge of Bakery 2 accepted 13 of the 15 results of the bakery's worker, one fewer than the bakery's owner had accepted in the first round.

The few changes went both ways: three results that had been accepted were not accepted now, and two that had not been accepted were accepted now. The owners were therefore neither clearly stricter nor clearly milder than in the first round, and the rise from 6 to 61 jobs is not a result of milder judging.

[[table:rejudge|Table 8]]

## 3.8 Results by shop, time and cost
The best agent did between 1 and 8 of the 15 jobs of each shop (Table 9): the fewest for the first bike shop, the most for the florist. With 15 jobs per shop, these differences are small, and we do not read them as differences between trades. The jobs of Bakery 2, judged by the new judge, did not stand out: the best agent did 6 of them, and the eight agents together had 31 accepted results, close to the other bakeries.

The new agents worked about as long as those of the first round: the median time per run ranged from 11 to 28 minutes (Table 1). Their median cost per run ranged from 0.69 to 4.72 crowns. Because many more results were accepted, the cost per accepted job fell sharply: from between 46 and 511 crowns in the first round to between 4 and 41 crowns in this round. For Agent G it was 8 crowns. As in the first round, this leaves out the time that a person needs to check every result and to do the failed jobs anew.

[[table:byshop|Table 9]]

# 4. Discussion
## 4.1 Main finding
On the same 180 desk jobs, judged by the same owners in the same way, the best agent now finished 61 of the 180 jobs, against 6 in the first round. At least one agent now finished 86 jobs, against 12. This is a large change in a short time. It is also true that the best agent did not finish 119 of the jobs, and that for 94 jobs no agent did.

## 4.2 What changed
The gain was largest where the agents had already shown some skill: short writing and tables in which all numbers were in the files. It was smaller for planning jobs, in which a result must fit many rules at once, some of them unwritten, and smallest for jobs in which several files of different kinds must be put together into one finished result. The pattern of the first round, in which agents did better on short jobs with few files, held in this round too; it moved upwards rather than changing its shape.

The reasons for failure changed in a telling way. Misread requests fell, and incomplete results rose. The new agents more often did the right kind of thing, but they still left out parts that the shop needed. In many of these cases, the missing part was something that the worker knew without being told: that the shop is closed on Sundays, that the second shelf of stock exists, that one supplier only delivers on Tuesdays. An agent that cannot ask cannot learn such facts from a request of two sentences.

The rise in made-up facts deserves attention. Agents that write longer and more confident results may also add more details that sound right and are not. A shop that trusts an agent's reply to a customer without checking it is exposed to exactly this failure.

## 4.3 What the numbers do not show
Our trial measures whether an agent can finish a job alone, from the request to a result that the owner can use without fixing. A share of 34% does not mean that agents can now do a third of the desk work of a small shop. The jobs that agents finished were mostly short. The 61 jobs of the best agent had taken the workers 1,669 of the 9,010 minutes of all 180 jobs (Table 3, note). Measured in working time, the best agent finished 18.5% of the desk work of the trial week, not 34%.

The trial also says nothing about work with the hands or with a customer in the room. For the twelve shops, desk work is a small part of all the work.

## 4.4 What the two rounds say about the future
Two results, 3% and 34% of the same jobs, invite a line drawn through them and beyond. We do not draw it. Figure 4 shows why. A straight line, a curve that speeds up and a curve that levels off all pass through both points, and they lead to very different places within three years. Two points are too few to draw a line into the future, and anything that we said about the next round would be a guess dressed as a result.

What we can say is narrower. The change between our two rounds was large, and it was larger for some kinds of jobs than for others. Planning jobs with unwritten rules and jobs that join several kinds of files changed least. Whether these jobs are simply the next to fall, or whether they are hard in a way that will last, the third round will begin to show. Even then, three points will tell us only a little more.

[[figure:fig4.png|Figure 4|The best agent's share of the 180 jobs in the first round (summer 2024) and the second round (March 2026), with three curves that fit both points equally well. The curves are drawn for illustration; they are not forecasts.]]

## 4.5 How this fits with other studies
Other studies in our region looked at AI and work from other sides, and our results fit with them in a particular way. The openness score of [@s-r09:n] judged, task by task, whether a chat assistant could do a task with a person only checking the result. Many of the tasks in our 180 jobs count as open in that sense, and in this round the agents did many more of them. But our trial asks a stricter question, whether an agent can finish a whole job alone, and the gap between the two questions is still large: for about half of the jobs, no agent finished the job, although almost every run saved a result (Table 5).

Studies in which a person works with an AI tool measure a different use. At the city's permit desks, clerks who checked and corrected an assistant's drafts closed about 9% more files per day than clerks without one [@s-r07]. Our fixing of Agent G's results points in the same direction: where a result was worth fixing, fixing it took less time than the worker had needed for the whole job. Whether a shop saves time overall depends on how much of every result must be checked, and our trial did not measure that.

## 4.6 Limits
The limits of the first round still hold. We tested only desk work of small shops in one city; the agents could not ask questions; each had one run per job; and the strict question counts a result that needs a small fix as a failure.

There is a new limit too. The 180 jobs have been public since our first report, which gives every request in full. New agents may have seen these or similar jobs while they were built, either directly or through the many articles that described them. That could make the gain look larger than it is. We have no way to check this with the old jobs alone. This is why we planned new jobs from the same shops: if the agents do as well on new jobs as on the old ones, the gain is real; if they do much worse on the new ones, part of the gain came from having seen the old ones. The new jobs will be part of the next round.

Further, the owners judged agent results of 2026 next to the worker's result of 2024. In the meantime, some shops changed their prices, their opening times or their staff. The owners were asked to judge each result as it would have been used in the week of 2024, and the 60 old results show that they judged as before. But a result that fitted the shop of 2026 better than the shop of 2024 might have been judged differently.

Finally, Bakery 2 was judged by a new person. The new judge's answers for the bakery's worker and for the agents were close to those of the other bakeries, but we cannot rule out that she judged somewhat differently from the former owner.

## 4.7 What shops can take from this round
In the first report, we gave three plain rules for shops: use agents for short texts whose content is fully given, do not use them alone for plans, orders, accounts or forms, and check every fact. The new results move the first rule: short texts and simple tables whose numbers are all in the files are now mostly done well by the best agents. They do not move the other two. Only one of the seven shift plans and none of the schedules or the delivery route were done by any agent, and the share of made-up facts among failures rose. A shop that uses an agent should still read every result before it leaves the shop.

# 5. Conclusion
On the same 180 desk jobs of twelve small shops, the best of eight new AI agents finished 61, ten times as many as the best agent of the first round. Every new agent did better than last year's best. Yet the best agent did not finish two thirds of the jobs, most planning jobs and almost all jobs with several kinds of files were not done, and made-up facts became more common. Two measurements are not a trend. We will run the trial again, with new jobs next to the old ones, and report the results whether they are higher or lower.

# Statements
**Data.** The job list is in Appendix B of the first report; the results of this round for every job are in Appendix A. The requests and files stay with the shops. *(Made up for the game: the made-up data set from which every table and figure in this paper was made, the file results2026.csv together with the files of the first round, is in the folder papers/src/s-r02 of the game.)*

**Funding.** City Work Office research fund, grant 2025-09. The fund had no part in the design, the analysis or the decision to publish.

**Author contributions.** AT planned the round and wrote the paper. JM ran the agents and sorted the reasons with AT. LF organised the judging and the fixing in the shops. RW planned the check of the old results and did the analysis. SH worked with the shops and the new judge of Bakery 2. All authors read and approved the paper.

**Competing interests.** None. No author has worked for the makers of the eight agents.

**Thanks.** We thank the eleven shops and the baker who judged for Bakery 2, the workers who fixed the results of Agent G, and the makers of the agents for access to their systems.

[[references]]

[[pagebreak]]

# Appendix A. Every job
Table A1 lists every job of the trial with its type, the time that the worker needed, the number of agents whose result was accepted in the first round (of six) and in this round (of eight), and the result of Agent G. The short form of each request is in Appendix B of the first report.

[[table:jobs|Table A1]]

# Appendix B. The agents
The eight agents differed in how they worked, as far as the run logs show.

- **Agent G** made a written plan at the start of every run and checked its result against the request before saving it. It had the most accepted results and the highest share of incomplete results among its failures.
- **Agent H** often saved two versions of a result, of which it named one as final.
- **Agent I** opened every file in the folder before it began, also for jobs in which only one file mattered.
- **Agents J and K** finished the same number of jobs but not the same jobs: 32 jobs were done by both, and 14 by only one of them.
- **Agent L** often searched the shop's public pages for facts that were also in the files, and in several jobs took an older price from the page.
- **Agent M** had the longest runs and the highest cost per run. It rarely ended a run before it had tried several ways.
- **Agent N** often asked a question in its final message, although the request said that nobody would answer. It then saved a result based on a guess.

These descriptions come from the run logs and from the owners' reasons. They are not tests, and they describe the agents in March 2026 only.

# Appendix C. Instructions to the new judge of Bakery 2
The new judge received the same judging sheet as the owners (Appendix A of the first report) and, in addition, the following note.

*You are judging the results for a bakery that has closed. Please judge them as if you were the owner of that bakery in the spring of 2024, using the request and the files to learn how the bakery worked. If the files say that the bakery is closed on Mondays, then a sign that says otherwise is wrong, even if your own bakery is open on Mondays.*

*If you cannot tell from the request and the files whether a result would have been usable, please answer as you would for your own shop, and write a short note.*

The new judge wrote such a note for 4 of the 15 jobs. None of the notes concerned a result that the judge accepted.
