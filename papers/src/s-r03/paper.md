id: s-r03
received: 12 October 2026
accepted: 24 November 2026
keywords: robots; AI planning; trade exams; hands-on work; workshop tasks; field test
correspondence: Dario Kettlewick
authors: Dario Kettlewick [1,2]; Nilufar Ashgrove [1]; Pim Underhay [3]
affiliations: Department of Trades and Engineering, Old Mill Polytechnic | Sensor Laboratory, Neon School of Science | Department of Computing, Neon School of Science
idea: robots-all | REFUTES | The best robot with AI finished 2 of 40 hands-on workshop tasks without help from a person. | the best robot finished 2 of the 40 tasks without help from a person
idea: robots-office | SUPPORTS | In these tests, work with the hands was much harder for machines than work at a desk. | work with the hands was much harder for the machines than work at a desk
---
# Abstract
**Background.** Tests of AI at work have mostly looked at desk jobs. In the desk trial of small shops, the best AI agent of early 2026 finished a third of the jobs. Many jobs in the city, however, are done with the hands, in workshops, kitchens and on roofs. We measured how much of such work today's robots with AI can do.

**Methods.** Three robots with AI, each with two arms with grippers, cameras and an AI program that plans the steps from a written task, tried 40 tasks from the 2025 final exams of the city's trade school: 14 from plumbing, 13 from electrics and 13 from bike repair. Each robot tried each task five times at a normal workbench with normal tools, 600 tries in all. Two exam masters filled in the same checklist that they use for apprentices and did not help, except to stop a try when something could break. A task counted as finished when the robot passed the checklist in at least three of five tries.

**Results.** The best robot finished 2 of the 40 tasks without help from a person (5.0%; 95% interval 1.4 to 16.5%): sorting screws by size and tightening a loose bolt on a bike rack. The second robot finished one task and the third none. Apprentices at the end of their training pass 36 of these 40 tasks on average. The exam masters stopped 87 of the 600 tries for safety. Of the failed tries, 44% failed because the robot could not handle soft or bendy parts and 31% because it lost track after something that it did not expect. The written plans of the AI program would have passed for 36 of the 40 tasks.

**Conclusions.** In our tests, work with the hands was much harder for the machines than work at a desk. Planning a hands-on task was no longer the hard part for the machines; doing it was.

# 1. Introduction
When people ask whether AI can do every job, they often think of offices. The tests that have been run in our city reflect this. In the Shop Week Trial, AI agents tried 180 real desk jobs of twelve small shops, judged by the shop owners: in 2024 the best agent finished 6 of them [@s-r01], and in March 2026 the best of eight new agents finished 61 [@s-r02]. Estimates of which jobs are open to AI also look mostly at tasks done with words and numbers. In the openness score of [@s-r09:n], jobs done with the hands, such as roofers and cooks, have the lowest scores of all [@s-r04].

But a low score on paper is not a test. Robots with AI programs are now sold for work in warehouses and labs, and their makers describe them as general helpers that can learn new tasks from a written description. If this were true for skilled hand work, it would matter for many people in the city: in plumbing, electrics, repair and building trades, much of the work is done by people who learned it in a trade school, not at a desk.

A machine needs more than a clever program for such work. It needs hands that can hold a wet pipe or a loose cable, and it must notice when something goes wrong: a screw that falls, a nut that does not turn, a tube that slips off. These are things that apprentices learn over three years, and that their final exams test.

We therefore used the final exams of the city's trade school as our test. The exam tasks have three advantages. They are real tasks of the trades, chosen by the exam board to show whether a person is ready to work alone. They come with a checklist that exam masters use every year, so the standard is fixed and known. And we know how well people do on them: the exam records give the share of apprentices who passed each task.

We asked one main question: how many of 40 exam tasks can a robot with AI finish without help from a person? We also asked why tries failed, whether the robots' plans were right even when their hands failed, and how the results compare with the desk trial.

Section 2 describes the tasks, the robots and the judging. Section 3 gives the results and Section 4 discusses them.

# 2. Methods
## 2.1 Tasks
The city's trade school holds final exams for apprentices once a year. The practical part of each exam consists of tasks that the apprentice does alone at a workbench, while two exam masters watch and fill in a checklist. With the permission of the exam board, we took the practical tasks of the 2025 final exams in three trades: plumbing, electrics and bike repair. We chose these trades because their tasks can be done at a workbench in a room, without ladders, gas or live electricity.

From the 2025 exams we took every practical task that met three rules: it could be done at one workbench, it took an apprentice less than two hours, and it did not involve live electricity, open flame or work above head height. This gave 40 tasks: 14 from plumbing, 13 from electrics and 13 from bike repair. Examples are changing the washer of a dripping tap, wiring a lamp with a switch, and changing a tyre and inner tube. Appendix A lists all 40.

Each task came with the written task sheet that the apprentices receive, the parts and the tools, and the checklist that the exam masters use. A checklist has between 5 and 9 items, such as "the tap does not drip after one minute at full pressure" or "the brake stops the wheel within half a turn". A task is passed when all items are met.

## 2.2 Robots
Three robot systems took part. Each had two arms with grippers and fingers, cameras on its arms and above the bench, and an AI program that reads a written task and plans the steps, then controls the arms to carry them out. Two of the systems are sold to firms for work in warehouses and labs. The third was lent to us by its maker's lab and is not yet sold. All three makers agreed to take part on the condition that we report results without naming the systems. We report them as Robot 1 to Robot 3, in the order of their results. Appendix D describes them.

Before the tests, each maker had two weeks with its robot at the workbench to set it up and to practise on tasks of the 2024 exams, which were not among the 40 tasks. The makers could not see the 2025 tasks before the tests. During the tests, nobody from the makers was in the room.

## 2.3 Setting
The tests took place in a workshop of Old Mill Polytechnic, at a normal workbench of the kind used in the trade school, with a vice, a sink with water for the plumbing tasks, and the normal tools of each trade laid out in the usual order. The parts were new parts from the same suppliers as the exam parts.

The robot received the task sheet as text, in the same words as the apprentices. It had three times the time that the apprentices have for the task. We chose three times because a slower robot that does the task right would still be useful, and because the makers asked for more time than the apprentices have.

## 2.4 Tries and judging
Each robot tried each task five times, with new parts each time, so there were 200 tries per robot and 600 in all. The order of the tasks was drawn by lot for each robot. The tests took place between 13 April and 26 June 2026.

At every try, two exam masters of the trade school watched and filled in the checklist, as they do at the exams. Six exam masters took part, two at a time. They did not help the robot in any way, with one exception: they stopped a try at once when they judged that something could break or that a person could be hurt, for example when a robot squeezed a copper pipe so hard that it would bend, or when a bike was about to fall off its stand. A stopped try counted as failed. For every failed try, the masters noted the main reason in a few words; two of us (NA and PU) sorted these notes into groups afterwards, with the rules in Appendix C.

## 2.5 Measures
The main measure, fixed before the tests, is the number of tasks that a robot finished, out of 40. A task counted as finished when the robot passed the checklist in at least three of five tries. We chose three of five because a person who passes a task only now and then cannot be trusted with it, while a person who passes it most of the time can. We report the share of tasks finished with a 95% interval computed with the Wilson score method.

Further measures were the number of tries passed, the share of checklist items met in all tries, the number of tries stopped for safety, the main reasons for failure and the time per try. We also asked whether the robots' plans were right. For each task, the AI program of each robot wrote out its plan as a list of steps before it began. The exam masters judged the plan of the best robot with the rules that they use for the written part of the exam, in which apprentices describe how they would do a task. The plans of the other two robots were close to those of the best robot, and we report them only in words.

## 2.6 Apprentices
To compare the robots with people, we used the records of the 2025 final exams. In that year, 146 apprentices took the final exams in the three trades: 48 in plumbing, 61 in electrics and 37 in bike repair. For each task, the records give the share of apprentices who passed it. The sum of these shares over the 40 tasks tells how many of the 40 tasks an apprentice at the end of training passes on average, if every apprentice had tried every task. In reality, each apprentice took only the tasks of the apprentice's own trade, at the first try, under exam stress, and without three times the time.

## 2.7 Pilot
In February 2026 we tried the whole procedure with one of the three robots and six tasks of the 2024 exams. The pilot led to three changes. First, we had planned a single try per task, but the robot passed one task in its first try and failed it in the next three, so one try would have said little; we therefore asked for five tries and three passes. Second, the robot ran out of time in four of the six tasks at the apprentices' time limit, while working correctly; this, and the makers' request, led to three times the time. Third, the exam masters asked for a written rule on when to stop a try, which we agreed with the safety officer (Appendix F). No pilot try is part of this paper.

## 2.8 Plan and safety
We wrote down the main measure, the rule of three of five, and the further measures in a note of 30 March 2026. The tests were approved by the safety officer of Old Mill Polytechnic. No person was hurt during the tests.

# 3. Results
## 3.1 Main result
In our test, the best robot finished 2 of the 40 tasks without help from a person (Table 1): sorting a box of mixed screws by size, which it passed in 4 of 5 tries, and tightening a loose bolt on a bike rack, which it passed in 3 of 5. This is 5.0% of the tasks, with a 95% interval from 1.4% to 16.5%. Robot 2 finished one task, the same sorting of screws, which it passed in 3 of 5 tries. Robot 3 finished none.

Apprentices at the end of their training pass 36 of these 40 tasks on average. Even the hardest task for the apprentices, stripping and joining cables in a junction box, was passed by 79% of them.

The robots passed only a few tries of the other tasks (Figure 1). Robot 1 passed 12 of its 200 tries, Robot 2 passed 6 and Robot 3 passed 2. Outside the two finished tasks, the best robot came closest with mounting a basin on two wall brackets, which it passed in 2 of 5 tries. In 30 of the 40 tasks, no robot passed a single try.

[[table:main|Table 1]]

[[figure:fig1.png|Figure 1|Tries passed out of five, for every task and robot. Dark cells: tasks finished (three or more passed tries). P plumbing, E electrics, B bike repair.]]

## 3.2 Results by trade
The robots did slightly better in electrics and bike repair than in plumbing (Table 2). In plumbing, the three robots together passed 3 of 210 tries; in electrics 9 of 195, and in bike repair 8 of 195. Both finished tasks came from electrics and bike repair. The apprentices did about equally well in the three trades.

[[table:trades|Table 2]]

## 3.3 Why tries failed
Of the 600 tries, 580 failed. Most failed for one of two reasons (Table 3 and Figure 2). In 255 failed tries (44%), the robot could not handle soft or bendy parts, such as cables, tubes, hoses, tyres and chains. A cable that had to be pushed into a terminal bent away from it; a tyre that had to be pressed over the rim slipped back as soon as one gripper let go; a flexible hose turned with the nut that should have tightened it.

In 180 failed tries (31%), the robot lost track after something that it did not expect, such as a dropped screw, a nut that turned with the bolt, or a part that was not where it had been a moment before. In these tries, the robot usually went on with the next step of its plan as if nothing had happened, or stopped and began the task again from the start.

The other failed tries were spread over four reasons: too much or too little force (9%), for example a joint tightened so little that it leaked or so hard that the thread was damaged; parts that the robot could not see well enough, often shiny or small parts (7%); running out of time (5%); and following a wrong step of the plan (4%).

[[table:reasons|Table 3]]

[[figure:fig2.png|Figure 2|Main reason why a try failed, as noted by the exam masters, in per cent of the 580 failed tries.]]

## 3.4 Soft and firm parts
The checklists allow a closer look than pass or fail. Over all tries, the robots met between 35% and 42% of the checklist items (Table 1). This share depended strongly on the parts (Table 4 and Figure 3). In the 10 tasks with only firm parts, such as sorting screws, fitting pedals or mounting brackets, the robots met between 46% and 53% of the items. In the 17 tasks with mainly soft or bendy parts, they met between 29% and 38%. For the apprentices, the difference was much smaller: 93% passed the tasks with only firm parts on average, and 89% the tasks with mainly soft or bendy parts.

Meeting half of the checklist items is not half a task. A tap that is put together with all parts but drips is of no use, and a brake that is fitted but does not stop the wheel is dangerous.

[[table:parts|Table 4]]

[[figure:fig3.png|Figure 3|Share of checklist items met in all tries, by the kind of parts in the task.]]

## 3.5 Tries stopped for safety
The exam masters stopped 87 of the 600 tries for safety (Table 5): 31 of Robot 1, 24 of Robot 2 and 32 of Robot 3. The stops were spread over the three trades. In 44 of the stopped tries, the main reason was soft or bendy parts, for example a robot that kept pulling at a cable that had caught; in 29, the robot had lost track after something unexpected, for example a robot that went on tightening after a part had slipped. None of the stops was needed to protect a person; all were stopped to prevent damage to the parts, the tools or the robot.

At the exams, a stop of this kind is rare: the exam masters told us that they stop an apprentice for safety a few times a year, out of thousands of tasks.

[[table:safety|Table 5]]

## 3.6 Plans and hands
The plans that the AI programs wrote were usually right. The exam masters judged that the written plan of the best robot would have passed the written part of the exam for 36 of the 40 tasks. The four plans that would not have passed are listed in Table 6. They were all tasks in which the apprentice must first find out what is wrong: a leak at a screwed joint, a fault in a wired board, gears that do not shift cleanly, and a wheel that is not true. For these tasks, the plans were general and did not say how the fault would be found. The plans of the other two robots were very similar.

For the other 36 tasks, the plan was right but the hands could not carry it out. Only 21 of the 580 failed tries (4%) failed because the robot followed a wrong step of its plan.

[[table:planfail|Table 6]]

## 3.7 Time and agreement
The robots were slow. Their median try took 2.2 times the apprentices' time limit, and 31 tries were ended because the robot had used up its three times the time (Table 7). The two exam masters agreed on pass or fail for 591 of the 600 tries (98%); they settled the other 9 together.

[[table:time|Table 7]]

## 3.8 How close the failed tries came
A try can fail by a little or by a lot. Table 8 shows how many checklist items the failed tries missed. Few came close: only 8 of the 188 failed tries of Robot 1 missed a single item, and 5 and 8 of the failed tries of Robots 2 and 3. Most failed tries missed four or more items. In other words, the robots did not usually fail at the last step of a task that was otherwise done; they failed early, often at the first step that involved a soft part or an unexpected event, and the rest of the task was then not done at all.

[[table:close|Table 8]]

## 3.9 Hands and desk
In the same spring, the best AI agent in the desk trial of small shops finished 61 of 180 desk jobs, 33.9% [@s-r02]. The best robot in our test finished 2 of 40 tasks, 5.0% (Table 9 and Figure 4). The two tests differ in many ways, which we discuss in Section 4.3, so the numbers cannot be put side by side exactly. Still, the gap is large: the interval of the best robot lies entirely below that of the best desk agent of 2026, and close to the result of the best desk agent of 2024.

[[table:desk|Table 9]]

[[figure:fig4.png|Figure 4|Share of tasks finished by the best machine: in the two rounds of the desk trial of small shops, and in this workshop test. Lines show 95% intervals.]]

# 4. Discussion
## 4.1 Main finding
The best of three robots with AI finished 2 of 40 exam tasks of three hand trades, and the other two finished one and none. The two finished tasks were among the easiest for the apprentices (98% and 94% passed them), both with firm parts and no fine work. Apprentices at the end of their training pass 36 of the 40. In our tests, work with the hands was much harder for the machines than work at a desk.

## 4.2 Planning is not doing
The clearest result of our test is the gap between plan and action. For 36 of the 40 tasks, the AI program wrote a plan that would have passed the written part of the exam. It knew, in words, how to change a washer, wire a switch or change a tyre. The robots failed in carrying out these plans, and they failed in two ways above all.

First, soft and bendy parts. A cable, a tyre or a hose does not stay where it is put. A person feels how a cable bends and adjusts the grip without thinking; the robots in our test did not. Second, surprises. A screw that falls, a nut that turns with the bolt, a part that slips: a person notices at once and deals with it, while the robots often went on as if nothing had happened.

Both are things that apprentices learn by doing, over years, and that the exam takes for granted. In a written task, they do not appear at all, which may explain why the plans were so good and the actions so poor.

## 4.3 Comparing hands and desk
We compare our result with the desk trial because both ask the same question: can a machine finish a real task of work, to the standard of the person who would use the result, without help? But the two tests differ. The desk trial used jobs of one normal week of real shops; we used exam tasks. The desk trial counted a job as done after one run; we asked for three passes in five tries, because a robot that passes a hands-on task only now and then could not be trusted with it. The desk agents ran on computers with office programs, while our robots had to deal with the physical world. And we tested three robots, against eight desk agents.

None of these differences can explain a gap of this size. If we counted a task as finished after a single passed try, the best robot would have finished 6 of the 40 tasks (Table 1, note), still far below a third. Our conclusion is therefore limited but clear: in spring 2026, the machines that we could test did much less of skilled hand work than of the desk work of small shops.

## 4.4 What apprentices do that the robots did not
Watching 600 tries, the exam masters often compared the robots with the apprentices whom they had examined. Three differences came up again and again in their notes.

First, apprentices feel what they are doing. They notice through their fingers that a thread does not catch, that a cable is caught, or that a tyre is not yet seated. The robots had force sensors, but they did not seem to use them in this way; they followed the plan until the cameras showed that something had gone wrong, and often not even then.

Second, apprentices look back. After a step, an apprentice checks whether it worked before going on: turns the tap on for a moment, pulls at the cable, spins the wheel. The robots rarely did this, except Robot 1, which checked each step with its cameras, and which had the best results.

Third, apprentices make small fixes without stopping. A screw that falls is picked up; a nut that turns with the bolt is held with a second spanner. For the robots, every such event was a break in the plan. These are the skills that the 31% of failures after something unexpected point to, and they are not written in any task sheet.

## 4.5 Limits
We tested three robots, and better ones may exist in company labs. Our tasks come from three trades only, and from the exam, which tests skills one at a time; real work combines them and adds the mess of a real house or a real street. A robot that is built for one single task, such as changing tyres all day, could do much better at that task than our general robots. Such robots exist in factories, and our test says nothing about them.

The setting favoured the robots in some ways: a clean bench, new parts, tools in the usual order and three times the time. It did not favour them in others: the makers had only two weeks to set up, and the robots could not ask for help. We also did not test care work, cooking or work outside, which are among the largest hand trades in the city.

Finally, our measure of the apprentices is not the same as our measure of the robots. Each apprentice tried each task once, at the exam, while each robot tried each task five times and needed three passes. Our comparison with the apprentices should therefore be read as a rough guide, not as a measure of the gap.

## 4.6 What would change our conclusion
Our conclusion would change if robots of the same general kind finished a large share of the same 40 tasks under the same rules. We will keep the tasks, the parts lists and the checklists, and we will repeat the test when new robots become available. We will also add tasks from other trades.

## 4.7 What it means
Planning a hands-on task is no longer the hard part for AI. Doing it is. For now, a job that needs skilled hands in a messy place looks much safer from machines than a job at a desk. This says nothing about whether robots will learn to handle soft parts and surprises in the coming years. But it suggests that tests of desk work, however good, cannot tell us how much of all work machines can do.

# 5. Conclusion
Three robots with AI tried 40 tasks from the final exams of plumbing, electrics and bike repair. The best robot finished 2 of the 40 tasks without help from a person; apprentices pass 36 on average. The robots' written plans were mostly right, but their hands could not handle soft parts and could not cope with surprises. In our tests, work with the hands was much harder for the machines than work at a desk.

# Statements
**Data.** The task sheets and checklists belong to the exam board of the city's trade school and are not public, because they may be used again. The list of tasks and the results of every try are in Appendix A. *(Made up for the game: the made-up data set from which every table and figure in this paper was made, the file tries.csv, is in the folder papers/src/s-r03 of the game.)*

**Funding.** Research fund of Old Mill Polytechnic, grant 2026-03. The makers of the robots lent the robots free of charge and had no part in the design, the analysis or the decision to publish.

**Author contributions.** DK planned the study and wrote the paper. NA organised the tests with the trade school and sorted the reasons for failure with PU. PU ran the robots' programs and did the analysis. All authors read and approved the paper.

**Competing interests.** None. No author has worked for the makers of the three robots.

**Thanks.** We thank the exam board of the city's trade school, the six exam masters who watched 600 tries, and the makers for lending their robots.

[[references]]

[[pagebreak]]

# Appendix A. Every task
Table A1 lists the 40 tasks with their trade, the share of apprentices who passed them in the 2025 final exams, the number of tries that each robot passed out of five, and whether the written plan of the best robot would have passed the written part of the exam.

[[table:tasks|Table A1]]

# Appendix B. One checklist
As an example, the checklist for the task "Change a tyre and inner tube" reads as follows. The task sheet says: *The rear wheel of the bike on the stand has a flat tyre. Remove the wheel, fit the new tyre and inner tube from the box, inflate to the pressure written on the tyre, and refit the wheel.*

- The wheel was removed without damage to the frame, the brake or the gears.
- The old tyre and tube were removed without damage to the rim.
- The new tube is not pinched between the tyre and the rim at any point.
- The tyre sits evenly on the rim on both sides.
- The tyre is inflated to the written pressure, plus or minus 10%.
- The wheel is refitted straight in the frame, and the axle nuts are tight.
- The gears shift through all gears after refitting.
- The brake stops the wheel within half a turn.

The best robot met between two and four of these eight items in its five tries. In four of the five tries, the main reason for failure was the tyre itself: when one gripper let go of the tyre, the part already on the rim slipped off again. In the fifth try, the robot lost track when the valve slipped back through the rim, and went on as if the tube were in place.

# Appendix C. Rules for sorting the reasons
Two of us sorted the exam masters' notes on every failed try into one main reason, with the following rules.

- **Soft or bendy parts:** the try failed at a step in which a cable, tube, hose, tyre, chain, seal or other part that bends had to be held, pushed or shaped.
- **Lost track after something unexpected:** something happened that was not in the plan, such as a dropped part or a part that moved, and the robot did not deal with it.
- **Too much or too little force:** the robot used a tool or its grippers with too much or too little force, so that a part was damaged or a joint was loose.
- **Could not see the part well enough:** the robot could not find a part, or placed it wrongly, because the part was small, shiny, hidden or in shadow.
- **Ran out of time:** the robot had not finished after three times the apprentices' time limit.
- **Followed a wrong step of the plan:** the robot carried out its plan correctly, but the plan itself was wrong at that step.

Where the notes named more than one reason, we used the first. The two sorters agreed on the reason for most tries and settled the rest together.

# Appendix D. The three robots
**Robot 1** has two arms with three-finger grippers and force sensors in each finger. Its AI program writes a plan of steps and then checks each step with the cameras before going on. It was the slowest to start but the most careful in placing parts.

**Robot 2** has two arms with two-finger grippers and changes between grippers and a small tool holder. Its program does not check each step but repeats a step when its cameras show that the result differs from what it expected.

**Robot 3** has two arms with soft grippers made for picking up objects of different shapes. It was the quickest at picking up firm parts, but the soft grippers could not hold tools firmly enough for tasks that needed force.

All three robots worked from the same written task sheets and were set up by their makers, not by us.

# Appendix E. One written plan
As an example, this is the written plan of the best robot for the task "Change the washer of a dripping tap", which the exam masters judged as one that would pass the written part of the exam. We give it in our own translation of the robot's output, shortened only by leaving out the positions of the tools on the bench.

- Close the stop valve under the sink, open the tap to let out the water left in the pipe.
- Put a cloth in the sink so that small parts cannot fall into the drain.
- Remove the cap of the tap handle, loosen the screw and take off the handle.
- Hold the tap body with the spanner of the right size and unscrew the head part with the second spanner.
- Take out the old washer, compare it with the new washers in the box and choose one of the same size.
- Fit the new washer, grease the thread lightly and screw the head part back in, holding the tap body.
- Refit the handle and the cap.
- Open the stop valve slowly, open and close the tap three times and check for one minute that it does not drip.

The plan is correct and complete, but the robot passed none of its five tries. In two tries it used the wrong force: once it tightened the head part so lightly that the tap dripped at the final check, which was the only checklist item that it missed, and once so hard that the thread was damaged. In one try the tap body turned with the head part, and the robot went on without holding the body with the second spanner, as its own plan said it should. In one try it could not tell the sizes of the small washers in the box apart and met none of the checklist items. In another try it ran out of time.

# Appendix F. The rule for safety stops
The exam masters received the following rule in writing before the first try.

*Stop the try at once, by pressing the red button on the bench, if one of the following happens or is about to happen:*

- *a person is within reach of a moving arm;*
- *a part, a tool or the bench is about to be damaged, for example a pipe that is about to bend, a thread that is about to strip, or a cable that is pulled so hard that it may tear from its terminal;*
- *an object is about to fall from the bench or the stand;*
- *water is about to reach an electrical part.*

*Do not stop a try because it is going badly, or because you expect it to fail. A try that is going badly but safely must go on until the robot ends it or runs out of time.*

*After a stop, write down what happened and what you expected to happen if you had not stopped.*

The exam masters said afterwards that the second point was the hardest to judge, because a robot does not show, as a person does, whether it is about to use more force. In doubt, they stopped. Some of the 87 stopped tries might therefore have ended without damage. Because a stopped try counted as failed, this rule may have cost the robots a few passed tries; but none of the stopped tries was in a task that the robot passed in two or more other tries, so it did not change the number of finished tasks.

# Appendix G. What the makers said
We sent each maker the results of its own robot before submitting this paper and asked for comments, which we promised to report. All three answered. One maker wrote that its robot had been set up for warehouse work and that two weeks were too short to prepare it for the trades. Another wrote that its newest grippers, which handle soft parts better, had not been ready in time for our tests. The third wrote that the results matched its own tests and that soft parts were the main open problem of the field. None of the makers asked us to change the paper.
