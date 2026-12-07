id: s-b03
received: 9 February 2023
accepted: 26 July 2023
keywords: harbor flu; breath; gas sensors; electronic nose; learning program; test accuracy
correspondence: Tomas Quillon
authors: Tomas Quillon [1]; Ravi Coldbrook [2]; Lena Brindlecombe [1]; Dario Kettlewick [2]
affiliations: Department of Chemistry, Neon School of Science | Department of Computing, Neon School of Science
idea: breath-lab | SUPPORTS | In the lab, a sensor machine with AI found 88 of 100 breath samples from people with the virus. | the machine found 88 of the 100 samples from people with the virus
---
# Abstract
**Background.** A lab test for harbor flu takes about a day. A fast test at the door of a clinic or a school would help. Breath contains hundreds of gases, and an infection may change them. We built a machine with 16 gas sensors and a learning program, and tested whether it can tell breath samples of people with the harbor flu virus from those of people without it.

**Methods.** The program was trained on 1,200 breath samples collected at the testing area of Lantern Hill Hospital from October 2021 to January 2022, 400 of them from people with a positive lab test. The cut-off of the machine was fixed before the test. From February to March 2022 we collected a test set of 400 samples from other people: 100 with a positive lab test and 300 with a negative one. The staff who ran the machine did not know the lab results. Each person blew two bags: one was measured on a machine that was set anew every week, the other on a second machine that was not set anew. In addition, 30 people with a negative lab test who had smoked within the last hour gave a sample.

**Results.** In the test set, the machine found 88 of the 100 samples from people with the virus (88.0%; 95% interval 80.2% to 93.0%) and missed 12. It gave a false alarm for 27 of the 300 samples from people without the virus (9.0%; 6.3% to 12.8%). A result took two minutes. The machine found 73 of 78 samples from people with symptoms, but only 15 of 22 from people without symptoms. Among the 30 smokers, it gave 12 false alarms. The second machine, which was not set anew, worked as well as the first for three weeks and then made clearly more mistakes: 66 in weeks 4 to 6, against 19 for the first machine.

**Conclusions.** Under lab conditions, a sensor machine with a learning program found most breath samples from people with the virus. The test took place in one hospital in one winter, with strict rules for giving a sample, and did not include people with other illnesses of the lungs. The machine is not a home test and does not replace the lab test. A positive result would still need a lab test.

**Keywords:** harbor flu; breath; gas sensors; electronic nose; learning program; test accuracy

# Summary in plain words
Holding your breath says nothing about whether you have the harbor flu virus. But the air we breathe out contains hundreds of different gases, and an illness can change them. Some animals can be trained to smell certain illnesses, so the signs must be there.

We built a machine with 16 small gas sensors. A person blows into a bag, and the machine draws the air over the sensors. Each sensor reacts to a different group of gases. A learning program then compares the pattern of the 16 signals with the patterns that it has learned from the breath of people with and without the virus.

We taught the program with 1,200 breath samples. Then we tested it with 400 new samples from other people. 100 of these people had the virus according to a lab test, and 300 did not. The machine found 88 of the 100 samples from people with the virus. It also wrongly sounded the alarm for 27 of the 300 people without the virus. A result took two minutes.

The machine did worse in some situations. It missed more samples from people with the virus who had no symptoms. It often sounded a false alarm for people who had just smoked. And when its sensors were not set anew every week, it made many more mistakes after three weeks.

These are results from careful lab conditions. The machine is not a home test, and it does not replace the lab test. Only a lab test shows whether you have the virus.

# 1. Introduction
During the harbor flu, the lab test was the only reliable way to find out whether a person had the virus. It examines a swab from the nose and throat, and in most places in the Harbor Lands the result came the next day, in busy weeks later. A faster test would have many uses: at the door of a clinic, before a visit to a care home, at a school when a pupil feels ill. Fast tests that look for parts of the virus in a swab exist, but they, too, need a swab and some minutes of waiting, and they cost money for every test.

The wish for a fast answer also gave rise to many home tips. Chat messages told people to hold their breath, to smell garlic or to press a fingernail. An overview found 14 such tips and no study that supported any of them [@s-b02]. The best known of them, holding the breath for 10 seconds, was checked in 62 hospital patients with the virus; 57 of them held their breath for longer than 10 seconds and would have been told that they were healthy [@s-b01]. Holding the breath measures how long a person can bear the urge to breathe, which has little to do with a virus in the nose and throat.

The breath may nevertheless carry a real signal. The air that we breathe out contains hundreds of gases in tiny amounts. Some of them come from the lungs and airways, some from the blood, some from the mouth and the stomach. An infection changes the work of the cells it affects, and these changes may alter the mixture of gases. Animals with a keen sense of smell have been trained to pick out samples from people with certain illnesses, which suggests that such changes can be large enough to detect.

Machines that "smell" use an array of gas sensors. Each sensor reacts to a group of gases, not to a single one, so the signal of one sensor alone says little. But the pattern of signals across many sensors can be distinctive, in the same way that a nose recognises a smell from the combined response of many receptors. A learning program can be trained to recognise the pattern that goes with an illness, if it is shown enough samples from people with and without the illness.

Such a machine has clear attractions. A breath sample is easy to give and causes no discomfort. The result comes within minutes. The machine needs no chemicals for each test, so a test costs little once the machine has been bought. But a machine of this kind can also fail in many ways. The sensors react to many gases, including those from food, drink, smoke and cleaning products. The sensors change slowly over time. And a learning program may learn a pattern that is specific to the samples it was trained on, rather than to the illness.

We therefore built a machine and tested it in a way that we hoped would give a fair first answer. We trained the program on one set of samples and tested it on a second set from other people, collected later. We fixed the cut-off before the test. The staff who ran the machine did not know the lab results. And we tested three situations in which we expected the machine to do worse: people without symptoms, people who had just smoked, and a machine whose sensors were not set anew.

# 2. Methods

## 2.1 The machine
The machine has a chamber with 16 gas sensors, a small pump, and a computer that runs the learning program (Appendix A). The sensors are of four types that react to different groups of gases; within each type, the four sensors differ in their coating and in the temperature at which they work. When air from a breath bag is drawn into the chamber, each sensor changes its electrical resistance. The machine records the change of each sensor over 60 seconds and turns it into one number per sensor. Before each sample, the chamber is flushed with clean air for 60 seconds. A result is ready two minutes after the bag is connected.

Sensors of this kind change slowly with time, use and the air around them. To keep their signals stable, the machine is "set anew" by measuring a bag of reference gas with a known mixture and adjusting the numbers so that the reference gas always gives the same pattern. This takes about ten minutes.

## 2.2 The learning program
The program receives the 16 numbers of a sample and gives a score between 0 and 1. A high score means that the pattern resembles the patterns of samples from people with the virus. The program is a weighted sum of the 16 numbers, turned into a score; it learns one weight for each sensor from the training samples (Appendix C). We chose this simple kind of program on purpose. A more complex program might have fitted the training samples better, but with 1,200 samples it would also have been more likely to learn patterns that are specific to these samples and that do not hold for new ones.

Because there were twice as many samples from people without the virus as from people with it, the program gave each sample from a person with the virus twice the weight during training. Before the test, we fixed the cut-off at a score of 0.5: a score of 0.5 or more is reported as a virus signal.

## 2.3 The rules for giving a sample
People were asked not to eat, drink anything but water, smoke or brush their teeth for two hours before giving a sample (Appendix B). Staff asked about this before taking the sample, and people who had not kept the rules were asked to come back or were not included. People sat quietly for five minutes, then breathed out normally into a clean bag through a mouthpiece with a filter. The bag was connected to the machine within ten minutes.

## 2.4 The training samples
From 4 October 2021 to 28 January 2022 staff at the testing area of Lantern Hill Hospital asked adults who had come for a lab test whether they would also give a breath sample. People with a known long-term illness of the lungs were not asked. The breath sample was taken before the swab for the lab test. We collected samples until we had 400 from people whose lab test was positive and 800 from people whose lab test was negative.

## 2.5 The test samples
From 7 February to 20 March 2022, the same staff asked other adults coming for a lab test to give a breath sample, under the same rules. Nobody who had given a training sample was included. Collection stopped once the lab had confirmed 100 samples from people with a positive test. From the larger number of samples from people with a negative test collected in the same six weeks, a colleague who had no other role in the study drew 300 by lot. The lot was drawn before anybody looked at the results of the machine.

The staff who ran the machine did not know the lab results, and the staff who ran the lab did not know the results of the machine. The two sets of results were joined only after all 400 samples had been measured.

## 2.6 Two machines
We built two identical machines, A and B. Both were set anew at the start of the test. During the test, each person blew two bags in a row. The first bag was measured on machine A, which was set anew every Monday. The second was measured on machine B, which was not set anew during the six weeks. The main result comes from machine A. Machine B was used to see how quickly the machine gets worse without a new setting.

## 2.7 Samples from smokers
In March 2022, we asked 30 adults with a negative lab test who said that they had smoked within the last hour to give a breath sample, against the rules. These samples were measured on machine A in the same way as the test samples, by staff who knew that they came from smokers but not their lab results.

## 2.8 Staff and safety
Four students of chemistry, trained for two weeks by two of us (TQ and MB), ran the machines. They followed a written procedure for every sample and recorded every step on a form. Breath bags and mouthpieces were used once and then destroyed. The mouthpieces carried a filter that holds back droplets, so that no virus could reach the machine. The room was aired every hour.

## 2.9 Measures
The **main measure**, fixed before the test, was the share of the 100 samples from people with the virus that the machine found, with its 95% interval. The second measure was the share of the 300 samples from people without the virus for which the machine gave a false alarm. Further measures were these shares in groups of the test set (people with and without symptoms, three age groups, women and men), the false alarms among smokers, the mistakes of machine B week by week, and the results at other cut-offs.

## 2.10 Number of samples
With 100 samples from people with the virus, a share of about 85% found would be estimated within about 7 percentage points on either side. We thought that this was enough for a first test.

## 2.11 Analysis
We report shares with 95% intervals computed with the Wilson score method. The groups within the test set are small, and we did not test differences between them for significance.

## 2.12 Ethics and funding
The review boards of the Neon School of Science and of Lantern Hill Hospital approved the study on 14 September 2021. All people gave written consent. The breath samples were destroyed after measurement. The study was paid for by the Neon School of Science.

# 3. Results

## 3.1 The samples
Table 1 describes the samples. The training set had 1,200 samples, 400 of them from people with a positive lab test. The test set had 400 samples from other people, 100 of them with a positive lab test. The people in the test set had a median age of 39 years, and 51% were women. 78 of the 100 people with the virus had symptoms on the day of the sample, as had 99 of the 300 people without it.

[[table:samples|Table 1]]

## 3.2 Main result
Table 2 shows the results of machine A in the test set. The machine found 88 of the 100 samples from people with the virus, which is 88.0% (95% interval 80.2% to 93.0%), and missed 12. Among the 300 samples from people without the virus, it gave 27 false alarms, which is 9.0% (6.3% to 12.8%). Each result took two minutes.

[[table:main|Table 2]]

Figure 1 shows the scores of all 400 samples. Most samples from people with the virus had high scores and most samples from people without it had low scores, but the two groups overlapped over a wide range of scores.

[[figure:fig1.png|Figure 1|Scores of the 400 test samples. The dashed line marks the cut-off of 0.5, fixed before the test.]]

## 3.3 Other cut-offs
The cut-off decides the balance between the two kinds of mistake (Table 3, Figure 2). With a lower cut-off of 0.3, the machine would have found 94 of the 100 samples from people with the virus, but it would have given 58 false alarms. With a higher cut-off of 0.7, it would have given only 10 false alarms, but found only 79 samples from people with the virus. The cut-off of 0.5 that we fixed in advance lies between these.

[[table:cuts|Table 3]]

[[figure:fig2.png|Figure 2|Share found and share of false alarms for every possible cut-off. The red dot marks the cut-off fixed before the test.]]

## 3.4 Groups
Table 4 shows the results in groups of the test set. The clearest difference concerned symptoms. The machine found 73 of the 78 samples from people with the virus who had symptoms (93.6%), but only 15 of the 22 from people with the virus who had none (68.2%). False alarms were about equally common in people with and without symptoms: 9 of 99 and 18 of 201.

[[table:groups|Table 4]]

Table 5 splits the samples from people with the virus by the days since their first symptoms. Among people with symptoms, the machine found nearly all samples, whether the symptoms had begun one or two days before (19 of 20) or five or six days before (29 of 31). The median score was 0.95 or higher in all three groups with symptoms, against 0.70 for people without symptoms.

[[table:days|Table 5]]

The machine found somewhat fewer samples from older people with the virus: 51 of 55 under 40, 31 of 37 aged 40 to 59, and 6 of 8 aged 60 and over. The oldest group is very small. Results for women and men were similar.

## 3.5 Smokers
Among the 30 people without the virus who had smoked within the last hour, the machine gave 12 false alarms (40.0%; 95% interval 24.6% to 57.7%), compared with 27 of 300 among people who had kept the rules (Table 6). Smoke changes several of the gases to which the sensors react, and some of these changes resemble the pattern that the program had learned for the virus.

[[table:smokers|Table 6]]

## 3.6 A machine that was not set anew
Table 7 and Figure 3 compare the two machines week by week. In the first three weeks, machine B, which was not set anew, made about as many mistakes as machine A: 21 against 20. In weeks 4 to 6 it made clearly more mistakes: 66 against 19. All of machine B's mistakes in these three weeks were false alarms; it found every sample from people with the virus, because the slow change of its sensors pushed the scores of all samples upwards. In week 6, machine B gave a false alarm for 35 of the 50 samples from people without the virus, while machine A gave one.

[[table:drift|Table 7]]

[[figure:fig3.png|Figure 3|Mistakes of the two machines in each week of the test, on samples from the same people.]]

## 3.7 Which sensors mattered
Figure 4 shows the weight that the program gave to each sensor. Four sensors carried most of the signal: sensors 3, 8, 5 and 11, in this order, followed by sensor 14. They belong to all four sensor types, so no single group of gases carried the signal alone. The other sensors received small negative weights; they helped the program to correct for differences between people that have nothing to do with the virus, such as how much air a person breathed out.

[[figure:fig4.png|Figure 4|The weight of each sensor in the learning program. Large positive weights mean that a high signal of this sensor makes a virus signal more likely.]]

# 4. Discussion

## 4.1 Main findings
Under lab conditions, our machine found 88 of the 100 breath samples from people with the virus and gave a false alarm for 27 of 300 samples from people without it. It did so within two minutes, without a swab and without chemicals. It did worse for people without symptoms, for people who had just smoked, and when its sensors were not set anew for more than three weeks.

## 4.2 What the result means
A machine that finds 88% of people with the virus and gives a false alarm for 9% of people without it is not a perfect test, but it carries real information. For comparison, the breath-holding tip from the chat messages would have told 57 of 62 hospital patients with the virus that they were healthy [@s-b01]. Our machine, in contrast, measures something that changes with the infection.

How useful such a machine would be depends on where it is used. Consider a clinic where 5 of every 100 people who come have the virus. Of 1,000 people, 50 would have the virus. The machine would find about 44 of them and miss about 6. Of the 950 people without the virus, it would give about 86 false alarms. So about 130 people would get a virus signal, and only about one in three of them would actually have the virus. Every person with a virus signal would therefore need a lab test. Of the 870 or so people without a virus signal, about 6 would have the virus. A machine like ours could thus be used to decide who should get a lab test first, but not to tell people that they are free of the virus.

## 4.3 People without symptoms
The machine missed almost a third of the samples from people with the virus who had no symptoms. This is not surprising: people without symptoms probably carry less virus, or the infection has changed their body less. But it is important, because people without symptoms are exactly those who do not know that they might have the virus. A test at the door of a school or a care home would meet many of them. Our test set included only 22 such people, so the result is uncertain, but it suggests that the machine would do worse in places where most people have no symptoms.

## 4.4 Smoking and other things in the breath
Smoking within the last hour led to many false alarms. The rules of our test excluded people who had smoked, eaten or drunk within two hours. In daily use, these rules would be hard to keep: people come to a clinic after breakfast, a coffee or a cigarette. We tested only smoking, and only in 30 people. We did not test food, drink, mouthwash or toothpaste, all of which put gases into the breath. Each of them could cause false alarms or hide a real signal.

## 4.5 Setting the machine anew
Without a new setting, the machine worked well for three weeks and then gave many false alarms. The cause is the slow change of the sensors, which shifts the pattern of all samples in the same direction. In our test, machine A was set anew every Monday by trained staff. In a busy clinic, this step might be forgotten or done carelessly. A machine for daily use would need a way to set itself anew, or at least to warn its users when a new setting is due.

## 4.6 Limits
Our study has important limits.

**Lab conditions.** The machine stood in a quiet room next to the testing area and was run by trained staff who followed a written procedure for every sample. People had kept strict rules before giving a sample. These are not the conditions of a busy clinic.

**One hospital, one winter.** All samples came from the testing area of one hospital, from October 2021 to March 2022. The people who came there, the strains of the virus that were common at the time and the air of the rooms may all have shaped the patterns that the program learned. The program might do worse with samples from other places or other times.

**Other illnesses.** We did not include people with long-term illnesses of the lungs, and we did not know which of the people without the virus had other infections of the airways. Such illnesses may change the breath in ways that the machine confuses with harbor flu. This could cause false alarms in exactly the people who come to a clinic with a cough.

**Small groups.** The test set had only 100 samples from people with the virus. The groups within it, such as the 22 people without symptoms, are small.

**Our own machine.** We built and tested the machine ourselves. Although the staff who ran it did not know the lab results and the cut-off was fixed in advance, a test by others, of a machine they did not build, would be more convincing.

## 4.7 Why we kept the program simple
Learning programs can be made as complex as one wishes, and more complex programs can find subtler patterns. With 1,200 training samples, however, a complex program runs a large risk of learning patterns that hold only for these samples: the particular people, the particular weeks, even the particular bags. Such a program looks excellent on the samples it has learned from and disappoints on new ones. Our program has only 16 weights and a constant. Its weights can be read and checked, and they show that the signal came mainly from a few sensors (Figure 4). On the training samples it found 356 of 400 samples from people with the virus, and on the new test samples 88 of 100, a small difference that suggests that it did not learn much that was specific to the training samples.

A simple program has a second advantage. When it makes a mistake, one can see which sensors pushed the score up or down. This was useful in the test with smokers: the scores of the smokers were pushed up mainly by sensors 8 and 5, and to a lesser degree by sensor 11. These sensors react to some of the gases in smoke, and they also carry part of the virus signal.

## 4.8 How a clinic might use such a machine
If a machine like ours passed tests in ordinary clinics, how might it be used? Not as a replacement for the lab test, and not to tell people that they are free of the virus. The most promising use is to decide quickly who should be tested first, or who should wait in a separate room while waiting for the lab result. A person with a virus signal would be asked to wait apart from others and would get a lab test. A person without a virus signal would still get a lab test if they had symptoms or had been near somebody with harbor flu.

Even in this limited role, the machine would need care. It would need a separate place where people can sit quietly before giving a sample, staff who ask about food, drink and smoking, a fixed day for setting it anew, and a plan for what to do when it breaks down. Clinics would also need to explain to people that the machine's result is not a diagnosis. These needs are not trivial, and a clinic might reasonably decide that the effort is not worth it.

## 4.9 What we would do differently
Looking back, we would change three things. First, we would include more people without symptoms. They are the group in which the machine did worst, and they are the group that matters most for a test at the door of a school or a care home. Our 22 such people are too few for a firm answer. Second, we would test more of the things that people do before they come to a clinic: eating, drinking coffee, brushing the teeth, using mouthwash. We tested only smoking, because it was the easiest to arrange. Third, we would ask people about other illnesses of the airways and lungs and test whether the machine confuses them with harbor flu. This would require a lab test for other viruses as well, which we could not afford.

We would keep the separation of training and test samples, the cut-off fixed in advance, and the rule that the staff who run the machine do not know the lab results. Without these, a test of a learning program can easily look better than it is.

## 4.10 What is needed next
Before a machine like ours could be used in daily life, it should be tested in ordinary clinics, by ordinary staff, with people who have not kept any rules about food, drink or smoking, and with people who have other illnesses of the airways and lungs. It should be tested in several places and over several months, with a fixed plan for setting it anew. We expect that its results will be worse under such conditions than in our test, and the size of this drop is the most important open question.

## 4.11 What this is not
The machine is not a home test. It needs a controlled setting, trained staff and regular setting anew. A virus signal from the machine does not show that a person has the virus, and the absence of a signal does not show that they are free of it. Only a lab test can show this. Our results should not be read as support for any home test that uses the breath.

# 5. Conclusion
Under good lab conditions, a machine with 16 gas sensors and a learning program found 88 of 100 breath samples from people with the harbor flu virus and gave false alarms for 9% of samples from people without it, within two minutes. It did worse for people without symptoms, for smokers and when it was not set anew. These are results from one hospital, one winter and strict rules. The machine does not replace the lab test, and a positive result would still need one.

# Statements
**Funding.** The study was paid for by the Neon School of Science. No maker of sensors or machines was involved.

**Competing interests.** None. The design of the machine is not protected and may be used freely.

**Data.** The made-up results of all 1,630 samples, with the lab result, the group, the week and the scores of both machines, are in the file samples.csv that accompanies this paper.

**Author roles.** TQ built the sensor chamber and led the study. RC wrote the learning program. LB organised the collection of samples at Lantern Hill Hospital and wrote the rules for giving a sample. DK did the analysis. TQ and DK wrote the paper. All authors approved the final text.

**Acknowledgements.** We thank the staff of the testing area of Lantern Hill Hospital, who collected the samples alongside their own work, and the 1,630 people who gave them.

[[references]]

[[pagebreak]]

# Appendix A. How the machine works

### A.1 Parts
- A sample port with a valve, to which the breath bag is connected.
- A small pump that draws air from the bag through the chamber at a steady rate.
- A chamber of stainless steel with 16 gas sensors, kept at a constant temperature.
- A filter for clean air, used to flush the chamber before each sample.
- A computer that records the sensor signals and runs the learning program.

### A.2 The sensors
The 16 sensors are of four types, four of each. Sensors of the first type (1 to 4) react mainly to gases that contain sulphur, those of the second type (5 to 8) and of the third type (9 to 12) to small, light molecules with oxygen in them, and those of the fourth type (13 to 16) to larger molecules with carbon rings. Within each type, the four sensors differ in their coating and in their working temperature, so that each reacts somewhat differently. No sensor reacts to only one gas.

### A.3 One measurement
1. The chamber is flushed with clean air for 60 seconds.

2. The bag is connected and the valve opened. The pump draws breath through the chamber for 60 seconds.

3. The computer records the resistance of each sensor every half second and computes, for each sensor, the largest change from its value in clean air.

4. The 16 changes are adjusted with the factors from the last setting (A.4) and passed to the learning program.

5. The program gives a score between 0 and 1. If the score is 0.5 or more, the screen shows "virus signal"; otherwise it shows "no virus signal".

### A.4 Cleaning
After each sample, the sample port is wiped and the chamber flushed with clean air. The filters in the mouthpieces keep droplets out of the machine, so the inside of the chamber does not need to be disinfected. Once a day, the outside of the machine and the table are wiped with a cleaning cloth that contains no alcohol or scent, because the gases from such products can reach the sensors. We learned this in the first week of collecting training samples, when a scented cleaning spray used in the room changed the signals of several sensors for hours.

### A.5 Setting the machine anew
Each setting uses a bag of reference gas, a mixture of six gases in known amounts that is bought in sealed bottles. The bag is measured like a breath sample. The computer compares the 16 changes with those recorded for the same reference gas when the program was trained, and computes a factor for each sensor that brings them back to the trained values. These factors are used for all samples until the next setting. A setting takes about ten minutes, including flushing.

# Appendix B. Rules for giving a sample
These rules were given to every person in writing and read out by the staff.

- Do not eat, drink anything but water, smoke, chew gum, brush your teeth or use mouthwash for two hours before giving the sample.
- Tell the staff if you have broken any of these rules. You may come back later.
- Sit quietly for five minutes before giving the sample.
- Breathe in normally. Put your lips around the mouthpiece and breathe out slowly and evenly into the bag until your lungs feel empty.
- The bag will be measured within ten minutes.
- The breath sample is not a test of your health. You will receive the result of your lab test as usual. The result of the machine will not be given to you, because the machine is still being tested.

The last rule was important. During the study, the results of the machine were not given to anybody, so that nobody could rely on them instead of the lab test.

### B.1 The sample form
For every sample, staff filled in a short form. The form had the following parts.

- Study number of the sample, date and time.
- Has the person eaten, drunk anything but water, smoked, chewed gum, brushed the teeth or used mouthwash in the last two hours? (yes / no; if yes, what and when)
- Does the person have any of these symptoms today: cough, sore throat, fever, tiredness? If yes, on which day did the first symptom begin?
- Does the person have a known long-term illness of the lungs? (If yes, the person was thanked and not included.)
- Age and sex.
- Time the person sat down; time the sample was given; time the bag was connected to machine A and to machine B.
- Name of the staff member; any problem with the bag or the machine.

The lab result was added to the form by a different person after all samples had been measured, using only the study number.

### B.2 Problems during the study
Some bags leaked or were not filled well enough. Such samples were not measured, and the person was asked to blow into a new bag. We list these problems because they would be more frequent in daily use.

# Appendix C. The learning program

### C.1 How it works
For each sample, the program first subtracts from each of the 16 numbers its average in the training set and divides by its spread, so that all sensors are on the same scale. It then multiplies each number by the weight of its sensor, adds the products and a constant, and turns the sum into a score between 0 and 1 with a smooth S-shaped curve. A sum of zero gives a score of 0.5.

### C.2 How it learned
The program started with all weights at zero. It then went through the 1,200 training samples 1,500 times. Each time, it changed every weight a little in the direction that made the scores of samples from people with the virus higher and the scores of the others lower. Samples from people with the virus counted twice, so that the two groups had the same total weight. A small penalty kept the weights from growing very large, which makes the program less likely to learn patterns that hold only for the training samples.

### C.3 The cut-off
We fixed the cut-off at 0.5 before measuring the test set. Because the two groups had the same total weight during training, a score of 0.5 is the point at which the program considers both answers equally likely. On the training samples themselves, the program found 356 of the 400 samples from people with the virus and gave 75 false alarms among 800 samples from people without it. Results on the training samples are always somewhat better than on new samples; the test set is the fair measure.

### C.4 Reading a score
The score is not the chance that a person has the virus. It shows how closely the pattern of a sample resembles the patterns that the program learned for samples from people with the virus, in a training set in which both groups had the same total weight. What a score means for a person depends on how common the virus is among the people who are tested. In the test set, 88 of the 100 samples from people with the virus and 27 of the 300 samples from people without it had a score of 0.5 or more. Of the 115 samples with a virus signal, 88 came from people with the virus. In a place where the virus is rarer than in our test set, a larger part of the virus signals would be false alarms (Section 4.2).

Scores close to the cut-off are the least certain. A clinic using such a machine might decide to treat scores between, say, 0.4 and 0.6 as "unclear" and to test these people first. Table 3 shows how many samples in our test set had scores in this range: 40 of the 300 samples from people without the virus had a score of 0.4 or more, and 13 had a score of 0.6 or more, so 27 lay between 0.4 and 0.6; of the samples from people with the virus, 93 had a score of 0.4 or more and 86 of 0.6 or more, so 7 lay in this range.
