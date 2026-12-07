id: s-r10
received: 11 February 2025
accepted: 19 June 2025
keywords: forecasts; job loss; openness score; assumptions; sensitivity; test on the past
correspondence: Noor Elderwick
authors: Noor Elderwick [1]; Marit Castellow [1]
affiliations: Department of Economics, Tin Roof College
idea: robots-future | REFUTES | The same forecast method gave 5%, 19% or 46% of jobs lost, depending on one guess. | the forecast moved from 5% to 46% of jobs when we changed one guess
---
# Abstract

**Background.** Headlines like to give one number for the jobs that AI will take. Such numbers come from forecasts, and a forecast looks like a measurement, but it is a calculation whose result depends on what is put in. We show how such a number is made, and how much it depends on a single guess.

**Methods.** We used the openness scores of the 900 jobs in the city job register [@s-r09] and the 412,000 workers in these jobs in 2024. We assumed that by 2035 every task that a chat assistant could partly do in 2023 can be done fully, and we counted a job as lost by 2035 if its score is above a threshold. We set the threshold to 0.9, 0.7 and 0.5, and nothing else changed between the three runs. We then varied two further guesses. Finally, we tested the same method on the past, using a list of clerk tasks printed by the city in 1985 to forecast the clerks of 2000.

**Results.** With a threshold of 0.9, the forecast is 20,600 jobs lost, or 5% of all workers. With 0.7 it is 78,300 jobs, or 19%. With 0.5 it is 189,500 jobs, or 46%. In short, the forecast moved from 5% to 46% of jobs when we changed one guess. Other guesses moved it further, from 0% to 46%. The test on the past failed clearly: the method forecast that 30% of clerk jobs would be gone by 2000, but the number of clerks grew by 4%.

**Conclusions.** A number about the future is worth little without the guesses behind it. When a report says that AI will take a certain share of jobs, the first question should be: what did they assume?

# 1. Introduction

Since chat assistants became common in spring 2023, readers in the Harbor Lands have met many numbers about the future of work. One report says that a third of all jobs will go within ten years. Another says that one job in twenty is at risk. A third says that almost half of all workers will need a new job. Such numbers are usually given with one decimal place and in a confident tone, as if they had been measured.

They have not been measured, because the future cannot be measured. They are the result of a calculation. A forecast takes facts about today, such as which tasks a tool can do and how many people work in each job, and adds guesses about tomorrow: how good the tools will become, how much of a job must be open before a firm cuts it, how quickly firms take up the tools. The result depends on the facts and on the guesses. Readers usually see only the result.

Our collection of 57 such statements in the city's papers in 2023 and 2024 shows how rarely readers are told what lies behind them (Section 4.1). In this paper we do not make a new forecast. We take a method of the kind that many forecasts use, apply it to our city, and show what happens to the result when one guess is changed. We chose the simplest form of the method on purpose, so that every step can be followed. More complex models contain the same kind of guess, but deeper inside, where it is harder to see.

We also ask a second question: does this kind of method work? A forecast for 2035 cannot be checked until 2035. But the city has made forecasts of this kind before. In 1985, when office computers arrived in the city's offices, the city printed a list of the tasks of clerks and marked those that the new computers could do. With that list we can make the same kind of forecast for the year 2000 and compare it with the staff counts of 2000.

Section 2 describes the data. Section 3 describes the forecast method and the guesses that it needs. Section 4 gives the results of the three main runs, of the further guesses and of the test on the past. Section 5 discusses what the results mean for readers of forecasts. Appendix A writes out the rule step by step, Appendix B shows the three main runs for ten well-known jobs, Appendix C lists the 46 clerk jobs of 1985, and Appendix D the 57 statements in the city's papers.

# 2. Data

## 2.1 The job register and the openness scores

The city job register describes 900 jobs with their tasks and the share of working hours that each task takes, 12,600 tasks in all. In 2023, two experienced job advisers labelled every task with yes, partly or no, answering the question whether a chat assistant could do the task with a person only checking the result [@s-r09]. The openness score of a job is the share of its working hours in tasks labelled yes, with tasks labelled partly counting half. In the published scores, office jobs had a mean score of 0.62 and hands-on jobs a mean score of 0.11, and no job had a score of 1. The authors described the score as a map of where to look and warned against reading it as a forecast of lost jobs. This paper shows, among other things, why that warning matters.

We used the published labels of every task, not only the scores, because the labels allow other counting rules.

## 2.2 Workers in 2024

The City Work Office counts the workers in each job of the register every year, using the reports that firms must send for each worker. We used the counts for 2024: 412,000 workers in the 900 jobs. People who work on their own account are counted if they are registered in a trade; people who work without being registered are not counted. The counts give one main job for each worker.

## 2.3 The list of 1985

In 1985 the city's office study group printed a list of the tasks of 46 clerk jobs, from typists and filing clerks to wages clerks and court clerks. For each task the list gave the share of working hours, and it marked the tasks that "the new office computers can take over". From the list we computed, for each clerk job, the share of its hours in marked tasks. We call this the computer-open share. It is the 1985 counterpart of the openness score, with one difference: the list of 1985 had only two answers, marked or not marked, so there is no "partly".

For the same 46 jobs, the city's staff counts give the number of clerks in 1985, 31,200 in all, and in 2000. Where a job had been renamed by 2000, the staff count office had linked the old and the new name; we used its links.

## 2.4 Forecast numbers in the city's papers

To see how forecasts reach readers, we collected every statement in the city's daily papers and in the news of the city broadcaster between January 2023 and December 2024 that gave a share of jobs that AI would take or put at risk. We found 57 such statements. For each, we noted the number and whether the statement told its readers what the forecast assumed: what the tools can do today, how they will improve, how much of a job must be open before it is lost, how many firms will use the tools, whether the method had been tested on the past, and whether a range was given instead of a single number.

# 3. The forecast method

## 3.1 The rule

The method has one rule: a job counts as lost by 2035 if its score in 2035 is above a threshold. All workers in a lost job count as lost, and no worker in another job counts as lost. The forecast is the number of workers in lost jobs, and its share of all workers.

This rule is cruder than the rules of most published forecasts, which often let a job shrink in part rather than vanish. But every such forecast must decide, somewhere, how much of a job must be open before workers are lost, and how many. Our threshold is that decision in its plainest form.

## 3.2 The score in 2035

The published scores describe chat assistants as they were in spring 2023. A forecast for 2035 must guess how the tools will change. In the main runs we made one fixed guess: by 2035, every task that was labelled partly in 2023 can be done fully, while tasks labelled no stay closed. The score in 2035 is therefore the share of hours in tasks labelled yes or partly. This guess is the same in all three main runs. In Section 3.4 we vary it.

## 3.3 Three thresholds

We set the threshold to 0.9, 0.7 and 0.5. A threshold of 0.9 says that a firm cuts a job only when almost all of its hours can be done by the tools. A threshold of 0.5 says that a firm cuts a job as soon as the tools can do half of it. Both can be defended. A firm might keep a job until almost nothing is left of it, because the remaining tasks still need a person. Or it might merge two half-open jobs into one and cut the other. We know of no evidence that would tell us which threshold is right for 2035, and we believe that nobody has such evidence.

## 3.4 Two further guesses

We varied two further guesses. The first is what a task labelled partly in 2023 counts for in 2035: half, as in 2023 (no progress), three quarters, or fully (the main runs). The second is how many firms use the tools by 2035. In the main runs, all firms use them. We also tried 60% and 30%, assuming that a firm that does not use the tools keeps its jobs. We report each combination with the three thresholds.

## 3.5 Three further checks

We made three further checks. First, the published labels are the result of two advisers who agreed on 81% of the tasks, with a third adviser settling the rest [@s-r09]. To see how much the forecast depends on who labelled the tasks, we repeated the three main runs with the labels of each of the two first advisers alone, before settling.

Second, we tried a different kind of rule, in which jobs shrink rather than vanish. Under this rule, each job loses a share of its workers equal to its score in 2035 times the share of freed hours that firms turn into cuts. We set that share to 100%, 50% and 25%. This rule has no threshold, but it needs a guess of its own.

Third, in the test on the past we also used thresholds of 0.9 and 0.5, to see whether a different threshold would have made the forecast for 2000 come true.

## 3.6 The test on the past

For the test on the past, we used the same rule with the list of 1985. A clerk job counts as lost by 2000 if its computer-open share is above 0.7, the middle of our three thresholds. The forecast is the number of clerks in lost jobs, as a share of all 31,200 clerks in 1985. We compared it with the staff counts of 2000.

The test is fair to the method in one way and unfair in another. It is fair because it uses the same rule and a list made at the time, before anybody knew what would happen. It is unfair because office computers are not chat assistants, and the past need not repeat itself. We come back to this in Section 5.3.

# 4. Results

## 4.1 The numbers that readers saw

The 57 statements gave numbers between 4% and 60% of jobs, with a median of 26% (Figure 4). Three gave less than 10%, and 11 gave more than 40%. Table 2 shows what they told their readers. Half of them (28) said what the tools can do today, usually by naming a study or a score. Far fewer said how the tools were expected to improve (14) or gave a range instead of one number (11). Only 9 said how much of a job must be open before it counts as lost, and only 6 said how many firms were assumed to use the tools. One statement mentioned a test of the method on the past.

The spread of the published numbers is about as wide as the spread of our own three runs, which differ only in the threshold. Most readers saw only the number.

[[figure:fig4.png|Figure 4|The 57 numbers given in the city's papers and broadcasts in 2023 and 2024 for the share of jobs that AI would take or put at risk. Dashed lines: our three main runs.]]

[[table:statements|Table 2]]

## 4.2 The inputs

Table 3 shows the inputs. Office jobs and hands-on jobs each employed about three in ten of the city's workers in 2024 (31% and 30%). Weighted by workers, the mean score was 0.33 in 2023 and would be 0.46 in 2035 under our main guess. The weighted mean for office jobs (0.54) is lower than the unweighted mean of 0.62 in the published scores, because the office jobs with the most workers have middling scores, while many office jobs with high scores are small.

[[table:inputs|Table 3]]

## 4.3 The three forecasts

Table 4 and Figure 2 show the three main runs. With a threshold of 0.9, 110 jobs count as lost, with 20,600 workers, or 5% of all workers. With a threshold of 0.7, 359 jobs count as lost, with 78,300 workers, or 19%. With a threshold of 0.5, 517 jobs count as lost, with 189,500 workers, or 46%.

Nothing changed between the three runs except the guess. The register was the same, the workers were the same, the score for 2035 was the same, and the rule was the same. The forecast moved from 5% to 46% of jobs when we changed one guess, and every one of the three numbers could appear in a headline as "the share of jobs that AI will take".

[[table:main|Table 4]]

[[figure:fig2.png|Figure 2|The three main forecasts: share of the city's 412,000 workers counted as lost by 2035, by threshold. Everything except the threshold is the same in the three runs.]]

## 4.4 The whole range of thresholds

Figure 1 shows the forecast for every threshold between 0.3 and 1, under three guesses about what a partly task counts for in 2035. The curves fall steeply. Under the main guess, the forecast drops from 46% at a threshold of 0.5 to 35% at 0.6, 19% at 0.7, 14% at 0.8 and 5% at 0.9. There is no flat part of the curve, no range in which the choice of threshold would not matter.

[[figure:fig1.png|Figure 1|Share of all workers counted as lost by 2035, for every threshold, under three guesses about what a task labelled partly in 2023 counts for in 2035. Dots: the three main runs.]]

Table 5 shows the same results as numbers. If we assume no progress, so that a partly task still counts half in 2035, the forecasts are much lower: 0% at a threshold of 0.9, 10% at 0.7 and 19% at 0.5. With a partly task counting three quarters, they are 1%, 14% and 35%. Across the fifteen combinations in the table, the forecast ranges from 0% to 46% of all workers.

[[table:grid|Table 5]]

## 4.5 How many firms use the tools

Table 6 adds the guess about how many firms use the tools by 2035. If only 60% of firms use them, every forecast falls by two fifths: to 3%, 11% and 28% of workers for the three thresholds. If only 30% use them, the forecasts are 2%, 6% and 14%. Together with the threshold, this guess alone moves the forecast between 2% and 46%.

[[table:adopt|Table 6]]

## 4.6 Who is counted

Table 7 shows which job families the counted workers come from. Under every threshold, most counted workers are in office jobs: 81% at a threshold of 0.9, 78% at 0.7 and 61% at 0.5. At lower thresholds, more workers in sales and service and in teaching, care and health are counted; at 0.5, every tenth counted worker is in teaching, care and health. No hands-on worker is counted under any threshold, because no hands-on job has a score for 2035 above 0.5.

This part of the result is much more stable than the total. Whatever the guess, the forecast says that office work is where the tools reach most. This follows directly from the scores, which differed greatly between office and hands-on jobs [@s-r09]. The size of the effect, however, depends on the guesses.

[[table:families|Table 7]]

[[figure:fig5.png|Figure 5|Workers counted as lost under the three main runs, by job family.]]

## 4.7 The test on the past

Table 8 and Figure 3 show the test on the past. In the list of 1985, 14 of the 46 clerk jobs had a computer-open share above 0.7. They employed 9,360 clerks, or 30% of all 31,200 clerks. The method therefore forecast that 30% of clerk jobs would be gone by 2000.

In the city's records, the number of clerks grew by 4% in those years, from 31,200 to 32,448. The 14 jobs above 0.7 did shrink, but they did not vanish: they still had 6,900 clerks in 2000, 26% fewer than in 1985. Some of them almost disappeared. Punch card operators were gone, shorthand writers fell by 93% and typists by 61%. Others hardly changed or grew: wages clerks grew by 8%, and data clerks more than doubled, from 297 to 698. Meanwhile the other 32 clerk jobs grew by 17%.

The records of the office study group, which followed the clerks into the 1990s, give the reason. Computers took over tasks such as typing clean copies, sorting cards and copying ledgers. The clerks did other tasks: they answered more questions from the public, checked more records, and dealt with more cases, because offices could now handle more cases with the same staff. Some typists became data clerks, and some filing clerks became records clerks. The tasks moved; the people mostly stayed.

[[table:backtest|Table 8]]

[[figure:fig3.png|Figure 3|The test on the past. Grey: the forecast for 2000 made with the 1985 list (jobs above 0.7 count as lost). Blue: the change in the number of clerks from 1985 to 2000 in the city's staff counts.]]

## 4.8 Who labelled the tasks

Table 9 shows the three main runs with the labels of only one adviser. With the labels of the first adviser, the forecasts are 6%, 23% and 51% of workers; with those of the second, 5%, 22% and 53%. The settled labels give lower forecasts than either adviser alone at the two lower thresholds, because the third adviser more often chose the lower of two labels, as the labelling guide asked. The differences are a few points, much smaller than the differences between the thresholds. Who labelled the tasks matters, but less than the guess about the threshold.

[[table:advisers|Table 9]]

## 4.9 Jobs that shrink instead of vanish

Table 10 shows the rule under which jobs shrink in proportion to their score in 2035. If firms cut all the hours that the tools free, the forecast is 188,870 jobs, or 46% of all workers, almost the same as the main run with a threshold of 0.5. If they cut half of the freed hours, it is 23%, and if they cut a quarter, 11%. The guess has changed its form, from a threshold to a share of freed hours, but not its weight: the forecast still moves by a factor of four with a guess that cannot be checked.

[[table:hours|Table 10]]

## 4.10 The test on the past with other thresholds

Table 11 repeats the test on the past with all three thresholds. With a threshold of 0.9, the method would have forecast the loss of the 3 clerk jobs with the highest computer-open shares, with 2,076 clerks, or 7% of all clerks. These three jobs did shrink sharply, by 70%, to 613 clerks in 2000. With a threshold of 0.5, the method would have forecast the loss of 33 clerk jobs, with 24,574 clerks, or 79% of all clerks. In 2000 these jobs had 24,858 clerks, 1% more than in 1985.

So a high threshold picked out jobs that really shrank, but it missed the growth elsewhere and still counted every worker in them as lost, while 613 remained. A low threshold gave a forecast of mass loss that did not happen at all. No threshold made the forecast for 2000 come true for clerk work as a whole, which grew.

[[table:past|Table 11]]

# 5. Discussion

## 5.1 One guess, three futures

The method in this paper is simple, but it is not unusual. Many published forecasts start from a measure of which tasks a tool can do, add a guess about future progress, and turn the result into lost jobs with a threshold or a similar rule. Our results show that the last step alone can move the result by a factor of nine, from 5% to 46%. A rule in which jobs shrink rather than vanish does not remove the problem; it only moves the guess from the threshold to the share of freed hours that firms cut (Table 10). Two further guesses, about progress and about how many firms use the tools, move it between 0% and 46%. None of these guesses can be checked today.

This does not mean that all forecasts are useless. It means that a forecast is only as good as its guesses, and that a reader cannot judge it without them. A forecast that gives one number without its guesses gives the reader no way of telling a careful calculation from an arbitrary one.

## 5.2 Why the test on the past failed

The test on the past failed clearly. The method forecast a loss of 30% of clerk jobs, and the city gained 4%. The reason was not that the 1985 list was wrong about the computers. The tasks that it marked were, by and large, taken over. The method failed because it assumed that a job vanishes when most of its tasks can be done by a machine. In fact, the clerks did other tasks, offices did more work, and new kinds of clerk jobs appeared. The method had no place for any of this.

The same blind spot is built into our forecasts for 2035. The rule counts only what the tools take away. It does not count tasks that change, work that grows, or jobs that appear. A careful forecast would need guesses about these as well, and they would be no easier to make.

## 5.3 Is AI different?

The past need not repeat itself. Chat assistants may be different from office computers. They can do tasks that computers of 1985 could not, such as writing and answering questions in ordinary language. They spread faster. And they reach tasks in many jobs at once, not only in clerk jobs. All of this may mean that the next decades will see more lost jobs than the years after 1985.

Our point is not that few jobs will be lost. It is that this method cannot tell. It failed on the one past case that we could check, and on the present case its answer depends almost entirely on guesses.

## 5.4 Limits

First, our rule is simpler than the models that forecasters use. More complex models may avoid some of its weaknesses, such as treating a job as either fully lost or fully kept. But they need guesses of the same kind, and their results are harder for readers to trace.

Second, the openness scores are themselves a judgment, made by two advisers about the tools of spring 2023 [@s-r09]. Any error in the scores passes into every forecast that uses them. The labels of the two advisers alone moved our forecasts by a few points (Table 9); a different pair of advisers, or a later labelling with newer tools, could move them more.

Third, our test on the past uses one city, one group of jobs and one earlier technology. It shows that the method can fail badly. It does not show how often it fails.

Fourth, the staff counts of 1985 and 2000 link old and new job names. Some clerks who moved into new jobs with different names may have been counted as leaving clerk work. If so, the true growth of clerk work was larger than 4%, not smaller.

## 5.5 What a better forecast would need

A forecast that deserves trust would need more than a measure of what the tools can do. It would need to say what happens to the tasks that remain, whether firms will do more work when work becomes cheaper, which new tasks and jobs may appear, and how fast all of this happens. Each of these is a guess today. The honest form of such a forecast is therefore not a number but a range of futures, each tied to its guesses, as in our Tables 5, 6 and 10.

A second approach is to stop forecasting and start counting. If the tools change work, the first signs should appear in the jobs with high openness scores: fewer new hires, changed tasks, new job titles, different pay. These can be counted year by year, as they happen. Counting will not tell us what 2035 will look like, but it will tell us much sooner than 2035 whether any of the forecasts is on the right path. The test on the past shows how much that matters: a count of clerks in 1990 would have shown that the forecast of 1985 was going wrong.

## 5.6 What to ask of a forecast

From our results we draw five questions that readers can ask of any forecast of jobs lost to AI:

- What measure of the tools does it start from, and from which year?
- What does it assume about how the tools will improve?
- How much of a job must be open before workers are counted as lost, and how many of them?
- How many firms does it assume will use the tools, and by when?
- Has the method been tested on the past, and what happened?

A forecast that answers these questions can be judged. A forecast that does not should be read as one possible future among many.

# 6. Conclusion

With one register, one set of scores, one group of workers and one rule, a forecast of the jobs that AI will take in our city by 2035 can be 5%, 19% or 46%, depending only on a guess that nobody can check. The same method, applied to office computers in 1985, forecast that 30% of clerk jobs would be lost by 2000; the number of clerks grew by 4%. When a report says that AI will take a certain share of jobs, the first question should be: what did they assume?

# Statements

**Data.** The openness scores and task labels come from [@s-r09]; the staff counts and the list of 1985 are kept by the City Work Office. *(Made up for the game: the made-up data set from which every table and figure in this paper was made is in the folders papers/src/s-r09 and papers/src/s-r10 of the game. The folder for this study contains the generation code, summary tables and figures; the underlying records are not supplied as a separate CSV file.)*

**Funding.** Tin Roof College research budget. No outside funding.

**Author contributions.** NE designed the study, carried out the forecasts and wrote the paper. MC found and prepared the list of 1985 and the staff counts and wrote Section 4.7. Both authors read and approved the paper.

**Competing interests.** None. Neither author worked on the openness scores [@s-r09], which we have tried to use exactly as published.

**Thanks.** We thank the staff count office of the City Work Office for the counts of 1985 and 2000, and the archive of the city's office study group for the list of 1985.

[[references]]

[[pagebreak]]

# Appendix A. The rule step by step

The forecast for a given threshold is made in five steps.

- Take the label of every task in the register: yes, partly or no.
- For each job, compute its score in 2035 as the share of its working hours in tasks labelled yes, plus the share in tasks labelled partly times a weight. In the main runs the weight is 1; in the further runs it is 0.5 or 0.75.
- Mark every job whose score in 2035 is above the threshold as lost.
- Add up the workers of 2024 in all lost jobs. If only a share of firms uses the tools, multiply the sum by that share.
- Divide by the 412,000 workers of 2024 to get the share of all workers.

For the test on the past, the second step uses the computer-open share of 1985, which has no partly tasks, the third step uses a threshold of 0.7, and the fourth step uses the clerks of 1985.

# Appendix B. Ten jobs under the three main runs

Table B1 shows what the three main runs do to ten well-known jobs. Under a threshold of 0.9, only jobs whose work is almost entirely writing, entering and checking information count as lost: translators, payroll clerks, call centre workers and data entry clerks. Under a threshold of 0.7, bank clerks and journalists join them. Under a threshold of 0.5, all 10,006 school teachers of the city count as lost, because their score in 2035 would be 0.53 if every task labelled partly could be done by the tools. Few readers would accept that forecast for teachers, which shows how strongly the result depends on the threshold. Nurses, electricians and roofers are kept under every threshold.

[[table:examples|Table B1]]

# Appendix C. The 46 clerk jobs of 1985

Table C1 lists the 46 clerk jobs of the 1985 list, from the highest to the lowest computer-open share, with the number of clerks in 1985 and in 2000.

[[table:clerks|Table C1]]

# Appendix D. The 57 statements

Table D1 lists the 57 statements in the city's papers and broadcasts that gave a share of jobs that AI would take or put at risk, with the month, the kind of outlet, the share stated and the guesses that the statement named. We do not name the outlets or the people quoted, because our aim is to describe how forecasts reach readers, not to judge single reports. The full texts are available from the authors.

[[table:statement_list|Table D1]]
