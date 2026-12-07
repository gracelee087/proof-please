id: s-r14
received: 15 November 2023
accepted: 12 March 2024
keywords: chest pictures; AI; doctors; rare findings; reading test; mistakes; time
correspondence: Kofi Lanternau
authors: Kofi Lanternau [1]; Greta Wintermere [1]; Sefa Kilnworth [1]; Mei Brackenfold [1]; Soraya Ashcombe [2]
affiliations: Department of X-ray Pictures, Lantern Hill Hospital | Office for Studies, Lantern Hill Hospital
idea: robots-xray | REFUTES | On its own, the AI missed far more rare findings than doctors did, so it could not take the doctors' place. | the AI alone missed 21% of the rare findings
idea: robots-help | SUPPORTS | Doctors who read with the AI made fewer mistakes and were faster than doctors who read alone. | doctors with the AI made 18% fewer mistakes than doctors alone
---
# Abstract

**Background.** AI programs that read chest pictures are often tested on common findings, where they do well. In a hospital, the findings that matter most are often rare. We tested an AI program alone, doctors alone and doctors with the AI on the same pictures, with many rare findings among them.

**Methods.** We took 12,000 chest pictures from the hospital's archive of 2019 to 2022 whose correct answer was known from later records: 8,300 without a finding, 3,400 with one of four common findings and 300 with one of ten rare findings. Each rare kind is seen in fewer than one in 500 pictures in ordinary work, so rare findings were added to the test on purpose. The AI read every picture. Between February and September 2023, 26 doctors each read about 920 of the pictures, half alone and half with the AI's answer on the screen; which picture a doctor read in which way was decided by lot.

**Results.** On common findings, the three ways of reading did about equally well: the AI found 94%, doctors alone 93% and doctors with the AI 95%. On rare findings they did not. The AI alone missed 21% of the rare findings (63 of 300), doctors alone 9% (27) and doctors with the AI 6% (18). Counting all missed findings and false alarms, doctors alone made 7.4 mistakes per 100 pictures and doctors with the AI 6.1: doctors with the AI made 18% fewer mistakes than doctors alone (95% interval 10% to 24%). They were also faster, with 85 seconds per picture against 96. In 41 pictures, a doctor with the AI followed a wrong answer of the AI where the doctor reading alone had been right.

**Conclusions.** The AI could not replace the doctors: it missed rare findings that doctors saw. As a second reader next to a doctor, it reduced mistakes and saved time. Tests that leave out rare findings will make such programs look better on their own than they are.

# 1. Introduction

Doctors who read chest pictures do two kinds of work. Most of the time they look for common findings, such as a patchy shadow in the lung or fluid around the lung, which they see many times a week. Now and then they find something rare: a small round spot behind the heart, a broken rib at the back, a tube in the wrong place. Rare findings are hard because they are rare. A doctor may see one only a few times a year, and so may a program that has learned from pictures.

AI programs that read chest pictures have become good at common findings. Tests published by their makers often report that a program finds as many common findings as doctors do, and this has led to talk of programs that could read chest pictures on their own. Such tests usually contain few rare findings, because rare findings are, by definition, rare in any set of pictures drawn at random. A program can do very well in such a test while missing most of the rare findings, because they hardly count in the result.

In 2022 our hospital bought such a program, which we call the AI. Before putting it to use, we wanted to know three things. How well does the AI do on its own, on common and on rare findings? Do doctors make fewer mistakes when they read with the AI's answer on their screen? And what happens when the AI is wrong: do doctors notice, or do they follow it?

To answer these questions, we built a test with many more rare findings than ordinary work would bring, and we had each picture read three ways: by the AI alone, by a doctor alone and by another doctor with the AI. Section 2 describes the pictures, the doctors and the test. Section 3 gives the results. Section 4 discusses what they mean for the use of such programs. Appendix A describes how the correct answers were set, and Appendix B gives the results of each doctor.

# 2. Methods

## 2.1 The pictures

We took chest pictures of adults from the hospital's archive of 2019 to 2022. For each picture we needed the correct answer, which we call the known answer. We set it from the report written at the time and from what happened afterwards: later pictures and scans, and the patient's records over the following six months. Where these did not agree, a panel of three senior doctors who did not take part in the test decided. Appendix A describes this in detail.

We chose three kinds of pictures. First, 8,300 pictures without any finding, drawn at random. Second, 3,400 pictures with one of four common findings, also drawn at random: a patchy shadow in the lung, fluid around the lung, an enlarged heart shadow, or a collapsed part of a lung. Third, 300 pictures with one of ten rare findings. Each of these rare kinds is seen in fewer than one in 500 chest pictures in the hospital's ordinary work. To get 300 of them, we searched the archive of all four years for every picture with one of these findings whose known answer was certain, and took between 18 and 44 of each kind.

So the test is enriched: rare findings make up 2.5% of its pictures, many times more than in ordinary work. We did this on purpose, because a test with the ordinary share of rare findings would contain too few of them to say anything.

## 2.2 The AI

The AI is a program that reads a chest picture, marks each finding it detects with a box and names the kind of finding. For each finding it also gives a score between 0 and 100. The maker sets a threshold above which a finding is shown; we used the maker's standard threshold and did not change the program in any way. The maker supplied the program but had no part in planning the test, analysing the results or writing this paper. We do not name the program, because our results apply to the way it was used here, not to the program in every setting.

## 2.3 The doctors

Twenty-six doctors of the hospital took part: 8 doctors in training, 11 with 5 to 15 years of experience in reading chest pictures, and 7 with more than 15 years. All doctors of the department who read chest pictures as part of their work were asked, and all but three agreed. The doctors were told that the test contained some rare findings, but not how many.

## 2.4 The test

Each picture was read three times: once by the AI, once by a doctor alone and once by a different doctor with the AI's answer on the screen. Which two doctors read a picture, and which of them read it with the AI, was decided by lot. Each doctor read about 920 pictures, half alone and half with the AI, mixed in a random order.

The doctors read in sessions of at most 60 pictures, on the screens they use in ordinary work, between February and September 2023. For each picture, the doctor marked every finding and named its kind, or marked the picture as normal. A doctor reading with the AI saw the AI's boxes and names on the screen from the start and could accept, change or ignore them. The doctors had no other information about the patient, as is common for first readings in our hospital.

## 2.5 What we counted

A finding counted as found if the reader marked it in the right place; it counted as missed otherwise. A false alarm is a finding marked in a picture whose known answer was normal. A mistake is a missed finding or a false alarm. We report mistakes per 100 pictures. We also measured the time from opening a picture to closing it.

For the readings with the AI, we counted how often the doctor's answer was right when the AI was right and when it was wrong. We say that a doctor followed a wrong answer of the AI when three things were true for a picture: the AI was wrong, the doctor with the AI gave the same wrong answer, and the doctor who read the same picture alone was right.

## 2.6 Statistics

Each picture was read both alone and with the AI, so we compared the two ways on the same pictures. To show how much the results could vary by chance, we drew the 12,000 pictures again 1,000 times, with replacement, and report the range that contains the middle 95% of the results. We planned the main comparison, mistakes per 100 pictures alone and with the AI, before the test began, and registered the plan with the hospital's office for studies.

## 2.7 Consent

The pictures were used without names. The hospital's review board for studies with patients approved the use of the archive for this test in December 2022 and waived consent from each patient, because no patient was contacted and no care was changed. The doctors gave written consent and were told that their own results would not be shown to the department.

# 3. Results

## 3.1 Pictures and readings

Table 1 shows the pictures by known answer. Of the 12,000 pictures, 8,300 (69.2%) were normal, 3,400 had a common finding and 300 a rare finding. The most frequent rare kind was a small round spot behind the heart (44 pictures), and the least frequent a thin line of fluid at the lung base (18).

Table 2 shows the doctors and their readings. Every picture was read once alone and once with the AI, which makes 24,000 readings by doctors. Each doctor read 922 to 924 pictures.

[[table:pictures|Table 1]]

[[table:doctors|Table 2]]

## 3.2 Main results

Table 3 and Figure 1 show the main results. On common findings, the three ways of reading did about equally well. The AI found 3,196 of the 3,400 common findings (94%), doctors alone 3,162 (93%) and doctors with the AI 3,230 (95%).

On rare findings, the results were very different. The AI alone missed 21% of the rare findings: it found 237 of 300 and missed 63. Doctors alone missed 27 (9%), and doctors with the AI 18 (6%). The AI missed 12 points more of the rare findings than doctors alone (95% interval 6 to 17 points).

The AI also gave more false alarms: it marked a finding in 712 of the 8,300 normal pictures (8.6%), against 623 (7.5%) for doctors alone and 544 (6.6%) for doctors with the AI.

Counting all missed findings and false alarms, the AI alone made 8.2 mistakes per 100 pictures, doctors alone 7.4 and doctors with the AI 6.1. In other words, doctors with the AI made 18% fewer mistakes than doctors alone: 732 mistakes against 888 (95% interval for the reduction 10% to 24%). They were also faster: a picture took 85 seconds on average with the AI and 96 seconds alone, 11 seconds less (10.1 to 11.9 seconds).

[[table:main|Table 3]]

[[figure:fig1.png|Figure 1|Common findings found, rare findings found, and false alarms per 100 normal pictures, for the AI alone, doctors alone and doctors with the AI.]]

## 3.3 Rare findings by kind

Table 4 and Figure 2 show the rare findings by kind. The AI did well on some rare kinds: it missed 1 of 22 swallowed objects, 2 of 30 tubes in the wrong place and 3 of 38 cases of air under the diaphragm. These findings are clear on a picture and look alike from one patient to the next.

It did badly on others. It missed 12 of the 26 spots in a bone, 14 of the 44 small round spots behind the heart and 11 of the 36 broken ribs at the back. These findings are small, lie behind or inside other shapes, and vary from patient to patient. Doctors alone missed 3, 6 and 5 of them, and doctors with the AI 2, 4 and 3. For every rare kind, doctors with the AI missed no more than doctors alone.

[[table:rare|Table 4]]

[[figure:fig2.png|Figure 2|Rare findings missed by the AI alone, doctors alone and doctors with the AI, by kind (per cent of the pictures of each kind).]]

## 3.4 Common findings by kind

Table 5 shows the common findings by kind. The AI did best on enlarged heart shadows (96.1% found) and fluid around the lung (95.0%), and worst on collapsed parts of a lung (89.4%), where doctors alone did better (91.2%). Doctors with the AI found more common findings than doctors alone in every kind, by between 1.7 and 2.1 points.

[[table:common|Table 5]]

## 3.5 How doctors used the AI's answers

Table 6 shows what doctors did with the AI's answers. The AI was right in 11,021 of the 12,000 pictures. In these, the doctor with the AI was right in 10,381 and wrong in 640; most of these 640 mistakes were findings the doctor missed although the AI had marked them, or false alarms the doctor added.

The AI was wrong in 979 pictures. In 887 of these, the doctor with the AI was nevertheless right: the doctor found what the AI had missed, or did not accept a false alarm of the AI. In 92, the doctor with the AI was also wrong. In 41 of these 92 pictures, the doctor who read the same picture alone had been right. These are the cases in which a doctor followed a wrong answer of the AI. Of the 41, 4 were rare findings that the AI had missed, 27 were common findings that the AI had missed, and 10 were false alarms of the AI that the doctor accepted.

Against these 41 cases stand many more in which the AI helped. In 607 pictures, the doctor alone was wrong, while the AI and the doctor with the AI were both right.

[[table:use|Table 6]]

Table 7 shows why the two kinds of reader help each other: they mostly made different mistakes. Of the 979 pictures in which the AI was wrong and the 888 in which the doctor alone was wrong, only 118 were the same pictures. The AI alone was wrong in 861 pictures in which the doctor alone was right, and the doctor alone was wrong in 770 pictures in which the AI was right. Among the rare findings, both missed the same finding in only 9 pictures; the AI missed 54 that the doctor alone found, and the doctor alone missed 18 that the AI found.

[[table:overlap|Table 7]]

## 3.6 Experience

Table 8 shows the results by the doctors' experience. Doctors in training made the most mistakes: 10.1 per 100 pictures alone and 8.0 with the AI. Doctors with 5 to 15 years made 6.8 and 6.0, and doctors with more than 15 years 5.2 and 4.2. Every experience group made fewer mistakes with the AI, by between 13% and 21%. With the AI, doctors in training still made more mistakes than experienced doctors made alone.

All groups also read faster with the AI. Doctors in training needed 109 seconds alone and 99 with the AI; doctors with more than 15 years needed 85 and 75 seconds.

[[table:exp|Table 8]]

## 3.7 Each doctor

Appendix B gives the results of each doctor, and Figure 3 compares each doctor's mistakes alone and with the AI. Doctors differed widely: alone, they made between 3.5 and 12.6 mistakes per 100 pictures, and with the AI between 3.0 and 10.6. Of the 26 doctors, 21 made fewer mistakes with the AI than alone, and 5 made more. The five who made more came from all three experience groups. We could not find what set them apart; with about 460 pictures in each way of reading, part of these differences is due to chance.

[[figure:fig3.png|Figure 3|Mistakes per 100 pictures of each of the 26 doctors, alone and with the AI. Points below the dashed line are doctors who made fewer mistakes with the AI.]]

## 3.8 Parts of the test

Table 9 shows mistakes and time in parts of the test. If doctors had learned to trust the AI more over time, or to rely on it less, their results with the AI would have changed during the test. They did not change much: in the first half of each doctor's readings, doctors made 7.5 mistakes per 100 alone and 6.0 with the AI; in the second half, 7.3 and 6.2. The results were also similar for pictures from each year from 2019 to 2022, and for patients aged 70 or more (3,656 pictures) and younger patients. Figure 4 shows the times: reading with the AI shifted the whole spread of times down a little, not only the longest readings.

[[table:checks|Table 9]]

Table 10 shows the times by known answer. Doctors saved time on every kind of picture: 10 seconds on normal pictures, 13 on pictures with a common finding and 11 on pictures with a rare finding. So the AI did not save time only by letting doctors pass quickly over normal pictures.

[[table:times|Table 10]]

[[figure:fig4.png|Figure 4|Seconds per picture for readings alone and with the AI.]]

## 3.9 Would a lower threshold help the AI?

The AI shows a finding only if its score reaches the maker's threshold of 50. A lower threshold would show more findings, so it might catch more of the rare findings it missed, at the cost of more false alarms. Table 11 shows what the AI alone would have done with thresholds of 40, 30 and 20.

Lower thresholds helped with common findings: at 20, the AI would have missed 44 common findings instead of 204. They did little for rare findings: at 40 the AI would still have missed 63 of them, at 30 61, and at 20 53, which is still 18% of the 300 and twice as many as doctors alone. Meanwhile false alarms rose from 712 at the standard threshold to 1,327 at 20. Most rare findings that the AI missed had very low scores: the program did not see them as findings at all. No threshold made the AI alone as good as doctors alone on rare findings.

[[table:thr|Table 11]]

## 3.10 What the results would mean in ordinary work

Our test contains many more rare findings than ordinary work does. To see what the results would mean in ordinary work, we applied the rates of the test for each kind of picture to the shares of ordinary work: 80% normal pictures, 19.5% with one of the four common findings and 0.5% with one of the ten rare findings, as in the hospital's reports of 2022. Table 12 and Figure 5 show the result as mistakes per 1,000 pictures.

In ordinary work, false alarms would make up most mistakes for every reader. Per 1,000 pictures, the AI alone would make about 81 mistakes, doctors alone 74 and doctors with the AI 62. Rare findings missed would be few in number for every reader: about one per 1,000 pictures for the AI alone (1.05), and less than half of one for doctors alone (0.45) and doctors with the AI (0.30). In a department that reads 50,000 chest pictures a year, this would mean about 52 missed rare findings a year for the AI alone, against about 22 for doctors alone and 15 for doctors with the AI. These are small numbers next to all mistakes, but each of them can be a serious illness that is found late.

[[table:ordinary|Table 12]]

[[figure:fig5.png|Figure 5|Estimated mistakes per 1,000 pictures in ordinary work, by kind of mistake, for the AI alone, doctors alone and doctors with the AI.]]

## 3.11 What the doctors thought

After the last session, before they saw any results, we asked the doctors how the AI should be used in ordinary work (Table 13). Nineteen of the 26 said that it should be used as a second reader next to the doctor, two that it could sort out normal pictures so that a doctor reads only the rest, and four that it should not be used. One had no opinion. None said that the AI could read on its own.

[[table:opinion|Table 13]]

# 4. Discussion

## 4.1 Main findings

On common findings, the AI did about as well as our doctors. On rare findings it did much worse: the AI alone missed 21% of the rare findings, more than twice as many as doctors alone. It also gave more false alarms. As a second reader next to a doctor, it helped: doctors with the AI made 18% fewer mistakes than doctors alone and needed 11 seconds less per picture. In 41 of 12,000 pictures, a doctor followed a wrong answer of the AI.

## 4.2 Could the AI read on its own?

Our results do not support letting the AI read chest pictures on its own. It made more mistakes than doctors alone, and its mistakes were concentrated where they matter: small, rare findings such as a spot in a bone or a round spot behind the heart, which can be the first sign of a serious illness.

A test without rare findings would have hidden this. If we count only the common findings and the normal pictures, the AI found 94% of the findings against 93% for doctors alone, and the difference in mistakes is small. The share of rare findings in our test was many times higher than in ordinary work, and this is what made the AI's weakness visible. In ordinary work, the AI would miss these findings less often in total, because they are rare, but it would miss them as often when they occur.

## 4.3 Why the AI misses rare findings

Our test cannot show why the AI missed rare findings, but the pattern suggests an answer. The AI did well on rare findings that are large, clear and alike from one patient to the next, such as a swallowed object or air under the diaphragm. It did badly on rare findings that are small, hidden behind other shapes and different in every patient, such as a spot in a bone. A program learns from examples, and of such findings it can have seen only few. Lowering the threshold did not help much, because the AI gave most of these findings very low scores. A program that has not learned what a finding looks like cannot be made to see it by asking it to be less strict.

Doctors also see rare findings seldom. But doctors know what a chest should look like, and they notice when something does not fit, even if they cannot name it at first. In our test this was enough to find nine in ten rare findings without help.

## 4.4 The AI as a second reader

Next to a doctor, the AI made reading better and faster. The gain came from both kinds of mistake: doctors with the AI missed fewer findings and added fewer false alarms. The AI pointed doctors to common findings they would otherwise have overlooked, and doctors removed most of the AI's false alarms. The two kinds of reader made different mistakes, and together they made fewer than either alone.

The time saved, 11 seconds per picture, is modest for one picture but large for a department. A doctor who reads several hundred chest pictures a week would save an hour or more. Whether the time is used to read more pictures, or to look longer at difficult ones, is a choice the department will have to make.

## 4.5 Following the AI

In 41 pictures, a doctor followed a wrong answer of the AI. This is a real risk, and it must be weighed against the 607 pictures in which the AI helped a doctor to the right answer that another doctor alone had missed. It is also a risk that can be watched. We suggest that doctors who read with the AI are reminded that the program misses small rare findings, and that the department checks a sample of readings each year for cases in which doctors followed the AI.

## 4.6 Limits

First, this was a test, not ordinary work. The doctors knew that they were being tested, read in sessions, and had no information about the patient. In ordinary work, doctors know why the picture was taken, which may change both their own results and how they use the AI.

Second, the share of rare findings was much higher than in ordinary work. This was necessary to study rare findings, but it means that our mistakes per 100 pictures cannot be carried over to ordinary work as they are.

Third, we tested one program in one hospital, with its standard threshold. Another threshold would give fewer false alarms and more missed findings, or the other way round. Other programs may do better or worse on rare findings.

Fourth, the known answers rest on records and, in some pictures, on a panel. Some known answers may be wrong. Because the same known answers were used for all three ways of reading, such errors would affect the comparison less than the levels.

Fifth, each picture was read by one doctor alone and one other doctor with the AI. Differences between doctors therefore add chance to each comparison; we drew the doctors for each picture by lot, so that the differences even out over many pictures.

## 4.7 What we will do

Based on these results and on the doctors' own views, the hospital will use the AI as a second reader next to the doctor, not as a reader on its own. We will repeat the test with new rare findings after the maker's next version, and we will keep a list of rare findings that the AI missed in ordinary work, to see whether the pattern we found holds outside a test.

# 5. Conclusion

On its own, the AI found common findings as well as doctors did, but it missed 21% of the rare findings, against 9% for doctors alone. It could not take the place of the doctors. Next to a doctor, it helped: doctors with the AI made 18% fewer mistakes than doctors alone, and read faster. Tests of such programs should contain rare findings on purpose; without them, the programs look better on their own than they are.

# Statements

**Data.** The pictures cannot be shared, because they come from patients. The known answers, the readings and the times without any patient information are available from the hospital's office for studies. *(Made up for the game: the made-up data set from which every table and figure in this paper was made is in the folder papers/src/s-r14 of the game. The folder for this study contains the generation code, summary tables and figures; the underlying records are not supplied as a separate CSV file.)*

**Funding.** Lantern Hill Hospital research fund. The maker of the AI supplied the program free of charge for the test and had no other part in the study.

**Author contributions.** KL planned the test and wrote the paper. GW chose the pictures and led the panel that set the known answers. SK organised the reading sessions. MB built the reading screens and collected the times. SA carried out the analysis. All authors read and approved the paper.

**Competing interests.** None. The hospital had bought the program before the test.

**Thanks.** We thank the 26 doctors who read the pictures, and the three senior doctors of the panel.

[[references]]

[[pagebreak]]

# Appendix A. How the known answers were set

For each picture, we set the known answer in three steps.

- **The report at the time.** Every chest picture in the archive has a report written by a doctor of the hospital when the picture was taken. We used the findings named in that report as a first answer.
- **What happened afterwards.** We checked later pictures and scans of the same patient and the patient's records over the following six months. A finding that was confirmed by a later scan, by treatment or by a note of a specialist was kept. A finding that later records showed to be wrong was removed, and a finding that the report had missed but later records showed to have been visible was added.
- **The panel.** Where the report and the later records did not agree, or where the later records were not clear, three senior doctors who did not take part in the test looked at the picture together with all records and decided. If they could not agree, the picture was not used.

For the normal pictures, we also required that no later picture within six months showed a finding that should have been visible. For the rare findings, we required that the finding was confirmed by a later scan or by treatment. Pictures with more than one finding were not used, so that each picture had one known answer.

# Appendix B. Results of each doctor

Table B1 gives the results of each of the 26 doctors. The doctors' own results were not shown to the department, as promised.

[[table:perdoc|Table B1]]

# Appendix C. The ten rare findings

The ten rare findings were chosen before the test by two of us, because each is seen in fewer than one in 500 chest pictures in the hospital's ordinary work and each needs action when it is found. We describe them briefly, in the order of Table 4.

- **Small round spot behind the heart.** A spot of one to two centimetres that lies behind the heart shadow and is easy to overlook. It needs a further scan.
- **Air under the diaphragm.** A thin dark crescent below the muscle that separates the chest from the belly. It can mean a hole in the gut and needs a surgeon at once.
- **Widened middle of the chest.** The band between the lungs is wider than it should be. It can follow an injury to a large blood vessel and needs a scan at once.
- **Broken rib at the back.** A fine break in a rib where it meets the spine, often hidden by other ribs. In older patients and in children it can point to a fall or to harm by others.
- **Small air pocket at the lung tip.** A thin rim of air between the lung and the chest wall at the very top of the chest. Large pockets are common and easy to see; small ones at the tip are rare and easy to miss.
- **Tube in the wrong place.** A feeding tube or a breathing tube that ends in the wrong place. It must be moved before it is used.
- **Spot in a bone.** A pale or dark spot in a rib, the spine or a shoulder bone. It can be the first sign of a spreading illness.
- **Swallowed object.** A coin, a battery or another object in the food pipe. It must be removed quickly.
- **Air in the chest wall.** Small dark bubbles in the soft tissue of the chest wall, usually after an injury or a procedure.
- **Thin line of fluid at the lung base.** A small amount of fluid that shows only as a thin line in the lowest corner of the lung field.

# Appendix D. Instructions to the doctors

Before the first session, each doctor read the following instructions and did ten practice pictures that were not part of the test.

- Read each picture as you would read a first chest picture in ordinary work, without information about the patient.
- Mark every finding with a box and choose its kind from the list on the screen, or choose "other" and type a name. If the picture has no finding, press "normal".
- When the AI's answer is shown, its boxes and names appear on the picture from the start. You may accept a box, move it, change its name or delete it, and you may add your own boxes. The final answer is yours.
- Take as much time as you need. The time is measured, but there is no time limit.
- Do not talk about the pictures with other doctors until the test is over.

The practice pictures showed each doctor the AI's boxes once, so that the screen was familiar before the test began. The doctors were not told how well the AI had done in the maker's own tests.
