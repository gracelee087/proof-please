id: s-r08
received: 28 April 2025
accepted: 19 August 2025
keywords: AI tools; bookkeeping; experts; experiment; working time; mistakes
correspondence: Pim Underhay
authors: Pim Underhay [1]; Selma Brightmoor [2]; Tariq Lumenby [1]
affiliations: Department of Computing, Neon School of Science | City Work Office
idea: robots-help | REFUTES | Experienced bookkeepers were not faster with an AI tool. They used the saved time to check its work. | with the AI tool the bookkeepers were not faster
---
# Abstract
**Background.** A study of city clerks found that an AI assistant made them faster, and that beginners gained most while the most experienced clerks gained almost nothing. Much office work, however, is done by people who have done it for many years and who must answer for every number. We asked whether such experts gain from an AI tool in work where a single wrong number matters.

**Methods.** 32 bookkeepers with at least eight years in the job each closed the monthly accounts of six small shops, 192 accounts in all. For each account, a coin decided whether the bookkeeper could use an AI tool that reads receipts and bank lines and suggests entries. Everybody had two hours of practice with the tool beforehand. We measured the time per account, an auditor who did not know which accounts were done with the tool counted the mistakes, and two research assistants coded the screen recordings.

**Results.** On average, with the AI tool the bookkeepers were not faster. An account took 3 hours 52 minutes with the tool and 3 hours 47 minutes without it. Allowing for the bookkeeper and the size of the account, time with the tool was 2% longer, and the true value could lie between 6% shorter and 10% longer. The auditor found 1.9 mistakes per account with the tool and 2.1 without it. With the tool, the bookkeepers spent 15% of their time typing entries instead of 41%, but 24% reading and correcting the tool's entries and 9% writing requests to the tool and waiting. Five of the 32 bookkeepers were clearly faster with the tool; they used it only for simple entries that repeat every month.

**Conclusions.** A tool that speeds up beginners need not speed up experts. For people who already work fast and must answer for every number, checking the tool's work can cost as much time as the tool saves.

# 1. Introduction
Tools that suggest the next step of a piece of office work are now built into many of the programs that offices use. Bookkeeping is one of the first fields in which such tools have been offered widely. A small shop's monthly accounts consist of many similar entries: a receipt for flour, an invoice for rent, a line on the bank statement for a card payment. A tool that reads the receipt and suggests the entry, with the right account and amount, seems ideal for this work.

Evidence that such tools save time comes mostly from people who are new to the work. In the city's permit offices, clerks with an AI assistant closed 9% more files per day than clerks without one [@s-r07]. The gain, however, came mainly from clerks in their first year, who closed 22% more files, while clerks with more than five years in the job closed only 1% more. The authors explained this by what the assistant did: it found the rule and wrote the decision in the usual words, which is what experienced clerks already do without help.

Much of the bookkeeping in the city is done by such experienced people. Most small shops send their monthly papers to a bookkeeper who has done the work for many years, often for the same shops. These bookkeepers are fast, and they answer for every number: an entry in the wrong account can cost a shop money at the tax office, and a missing entry can hide a cash problem. If a tool helps them, it must help them without adding mistakes.

There are reasons to expect either result. On the one hand, bookkeeping tasks are, in the openness score of [@s-r09:n], among the tasks that a chat assistant could do with a person only checking the result. On the other hand, a test of AI agents working alone on the desk work of small shops found that they rarely finished tables and number jobs well enough for the shop owners [@s-r01]. A tool whose suggestions must be checked one by one may save little time for a person who could have typed the entry as fast as checking it.

This paper reports an experiment with 32 experienced bookkeepers. Each closed six real monthly accounts, and for each account a coin decided whether the AI tool could be used. We ask three questions. Were the bookkeepers faster with the tool? Did they make more or fewer mistakes? And where did their time go?

# 2. Methods
## 2.1 Bookkeepers
In January 2025 the city's guild of bookkeepers sent our invitation to its members. We asked for bookkeepers who had worked in the job for at least eight years and whose main work was closing the monthly accounts of small firms. 61 members answered. We invited the first 32 who could come on two days in February 2025. Each received 600 crowns for the two days.

The 32 bookkeepers had worked in the job for between 8 and 25 years, with a median of 12 years (Table 1). All used the city's most common bookkeeping program in their daily work. Four had tried an AI tool for bookkeeping before; none used one regularly.

## 2.2 Accounts
The guild keeps an archive of monthly papers of small shops, with names, addresses and bank numbers removed, which it uses for training. From this archive we drew 192 shop-months by lot, from shops of twelve kinds such as bakeries, cafes, florists and hardware shops. Each shop-month contained the receipts, invoices and bank statements of one month, between 97 and 418 documents, with a median of 264. The right accounts for each shop-month were known, because the archive keeps the final accounts that the shop's own bookkeeper had made and that a tax adviser had checked.

Each bookkeeper received six shop-months, drawn by lot from the 192, and closed them in a fixed order over two days, three on each day.

## 2.3 The tool
The AI tool is an add-on to the bookkeeping program that has been offered to bookkeepers in the Harbor Lands since late 2024. We do not name it; its maker had no part in the study. The tool reads the scanned receipts and invoices and the bank lines, and for each document it suggests an entry: the date, the amount, the account and a short text. The bookkeeper can accept a suggestion, change it, or delete it. The bookkeeper can also write requests in words, for example "put all card fees of this month on one line", and the tool then suggests the entries. By default the tool suggests an entry for every document as soon as the month is opened; the bookkeeper can switch this off and instead mark the documents for which a suggestion is wanted. We showed both ways in the practice session and left the choice to each bookkeeper.

Without the tool, the bookkeepers used the same program in the usual way: they read each document and typed the entry.

## 2.4 Procedure
On the day before the experiment, every bookkeeper had two hours of practice with the tool, guided by one of us, using practice accounts that were not among the 192.

For each of the 192 accounts, one of us threw a coin in front of the bookkeeper just before the account started. Heads meant that the tool was switched on for this account; tails meant that it was switched off. The coins gave 97 accounts with the tool and 95 without; every bookkeeper had at least one account of each kind.

The bookkeepers worked in a quiet office room of the Neon School of Science, at the same kind of computer, with paper copies of the documents if they wished. They could take breaks as they liked. An account was finished when the bookkeeper clicked "close month" in the program. The screens were recorded.

## 2.5 Measures
Our main measure was the time per account, from opening the account to the click on "close month", without breaks. Breaks were taken from the recordings.

Mistakes were counted by an auditor from a firm of tax advisers, who compared each closed account with the checked final accounts from the archive. The auditor did not know which accounts had been closed with the tool, because the program does not record whether the tool was on. The auditor sorted each mistake into one of five kinds: an entry in the wrong account, a wrong amount, a missing entry, an entry made twice, and an entry in the wrong month.

To see where the time went, two research assistants coded every screen recording in steps of 30 seconds, using the scheme in Appendix C. They coded the first 20 recordings separately and agreed on 91% of the steps; they then shared the rest.

## 2.6 Number of bookkeepers
We planned the study for 32 bookkeepers with six accounts each, the largest number that the guild could find for two full days and that our budget allowed. Before the study, we used the spread of times between accounts in the guild's training records to judge what such a study could show. With 192 accounts, a difference in time of about 10% would be found with good certainty; a difference of 3% or 4% would not. We wrote this down in our plan, so that a result near zero would be read as "no large difference", not as "no difference at all".

## 2.7 Consent and care
All bookkeepers gave written consent. They were told that they could stop at any time without losing their fee, and that the results of single bookkeepers would only be published under study numbers. The guild's archive had already been stripped of names and bank numbers, and we checked a sample of 20 shop-months again before the study. The study was approved by the research board of the Neon School of Science on 9 January 2025.

## 2.8 Analysis
Accounts differ a lot in size, and bookkeepers differ in speed. To compare like with like, we used a model of the logarithm of the minutes per account with three parts: whether the tool was on, the logarithm of the number of documents, and a separate constant for each bookkeeper. The result for the tool is the time with the tool in per cent of the time without it, for the same bookkeeper and the same size of account. Because the six accounts of one bookkeeper are not independent, we computed the 95% interval with the bookkeeper as the unit (a clustered interval).

We wrote down the main measure, the model and the plan for the mistakes before the experiment, in a note of 20 January 2025. The coding of the recordings and the look at single bookkeepers were planned as description, without tests.

# 3. Results
## 3.1 Bookkeepers and accounts
Table 1 describes the 32 bookkeepers and their accounts. All 32 bookkeepers closed all six accounts; there were no missing data.

[[table:people|Table 1]]

## 3.2 Time
On average, with the AI tool the bookkeepers were not faster (Table 2). An account took 232 minutes, or 3 hours 52 minutes, with the tool, and 227 minutes, or 3 hours 47 minutes, without it. Allowing for the bookkeeper and the size of the account, the time with the tool was 2% longer than the time without it. The 95% interval runs from 6% shorter to 10% longer. A saving of more than about 6% can therefore be ruled out, while a small saving, no difference and a small loss all fit the data.

Figure 1 shows the minutes for every account against its number of documents. Larger accounts took longer, as expected. The accounts with the tool and the accounts without it lie in the same band.

[[table:main|Table 2]]

[[figure:fig1.png|Figure 1|Minutes per account against the number of documents in the account, for the 97 accounts with the tool and the 95 accounts without it.]]

## 3.3 Mistakes
The auditor found 184 mistakes in the 97 accounts closed with the tool and 200 mistakes in the 95 accounts closed without it: 1.9 and 2.1 mistakes per account (Table 3). This is no clear difference (Figure 2).

The kinds of mistakes, however, differed. With the tool there were fewer wrong amounts (28 against 47) and fewer entries in the wrong month (34 against 45). These are the mistakes of typing and reading, which the tool, reading the documents itself, avoided. With the tool there were more entries in the wrong account (61 against 52) and almost twice as many entries made twice (22 against 12). The recordings show where these came from. The tool sometimes suggested a plausible but wrong account, for example "office supplies" for a receipt from a hardware shop that was in fact for a repair, and the bookkeeper accepted it. And when a payment appeared both on a receipt and on the bank statement, the tool sometimes suggested an entry for each, and the bookkeeper did not notice.

[[table:mistakes|Table 3]]

[[figure:fig4.png|Figure 2|Mistakes found by the auditor, by kind, in the 97 accounts with the tool and the 95 accounts without it.]]

## 3.4 Where the time went
The screen recordings show why the tool did not save time (Table 4, Figure 3). Without the tool, the bookkeepers spent 41% of their time typing entries. With the tool, typing fell to 15%. But two new activities took its place. The bookkeepers spent 24% of their time reading and correcting the tool's entries, and 9% writing requests to the tool and waiting for its suggestions. Together these took 33% of the time, more than the 26 percentage points of typing that the tool saved. Reading the receipts and bank papers, matching the bank account and the final checks took slightly smaller shares with the tool, because the total time was a little longer.

In the recordings, the bookkeepers checked the tool's suggestions with great care. They opened the receipt next to almost every suggested entry, and they often re-read the bank statement after accepting a batch of suggestions. Several said afterwards that they could not hand in an account that they had not checked line by line, because they would answer for it.

[[table:shares|Table 4]]

[[figure:fig3.png|Figure 3|How the bookkeepers spent their time per account, with and without the tool, from the coded screen recordings.]]

## 3.5 Differences between bookkeepers
The average hides large differences between bookkeepers (Figure 4; Appendix A). For each bookkeeper we compared the time with the tool and the time without it, for the same size of account. Five of the 32 bookkeepers were clearly faster with the tool, by more than 15%: K10 by 41%, K18 by 38%, K28 by 30%, K32 by 22% and K05 by 21%. At the other end, several bookkeepers were more than 30% slower with the tool.

With only one to five accounts of each kind per person, single results carry much chance, and we do not test them. But the recordings of the five faster bookkeepers share one feature. They used the tool only for simple entries that repeat every month, such as rent, card fees, wages and regular deliveries, and they typed the other entries themselves. They wrote few requests and rarely waited for the tool. The bookkeepers who were much slower with the tool tended to do the opposite: they let the tool suggest every entry and then checked each one.

The program's log of the tool confirms this picture (Table 5). The five faster bookkeepers had switched off the automatic suggestions and marked the documents themselves. In the median account, the tool made 74 suggestions for them, against 241 for the other 27 bookkeepers, and they typed 182 entries themselves, against 41. They accepted 88% of the tool's suggestions unchanged, the others only 58%; the others changed 25% and deleted 17% of the suggestions. In other words, the five asked the tool only for entries that they expected it to get right, and it did.

[[table:suggestions|Table 5]]

[[figure:fig2.png|Figure 4|Time with the tool compared with time without it, for each of the 32 bookkeepers, for the same size of account. Dark bars: the five bookkeepers who were more than 15% faster with the tool.]]

## 3.6 Size of account, years in the job and practice
We had planned three splits of the main result: by the size of the account, by the years in the job, and by the day (Table 6). In accounts with up to 264 documents, the median, time with the tool was 5% longer than without it (95% interval 7% shorter to 18% longer); in larger accounts, there was no difference (10% shorter to 11% longer). Bookkeepers with 8 to 11 years in the job took 3% longer with the tool, those with 12 years or more 1% longer. On the first day, time with the tool was 4% longer than without it; on the second day there was no difference (0%, 95% interval 11% shorter to 12% longer). All intervals are wide and overlap. Neither in small nor in large accounts, and neither among the less nor among the more experienced of our experts, were the bookkeepers clearly faster with the tool.

That the tool did a little better in large accounts would fit the picture of Section 3.5: large accounts contain more of the repeating entries for which the tool's suggestions are easy to check. But the difference is small and could be chance. The same holds for the second day: the bookkeepers may have begun to learn how to use the tool, but one day more of practice did not make them clearly faster.

[[table:groups|Table 6]]

## 3.7 What the bookkeepers said
After the second day, one of us asked each bookkeeper three open questions: what was easier with the tool, what was harder, and whether they would use it in their own work. We report the answers as themes, not as counts.

What was easier, most said, was the typing: the tool read the numbers off the receipts and saved them from looking back and forth. What was harder was trust. Many said that they had to check every suggestion because they could not see why the tool had chosen an account. Some said that the tool's suggestions broke their usual rhythm, in which they sort the documents first and then type them in a fixed order. About the future, the answers were mixed. Several said that they would use the tool for repeating entries; others said that they would not use it until it could show why it suggested an account; a few said that they would not use it at all.

# 4. Discussion
## 4.1 Main finding
On average, with the AI tool the bookkeepers were not faster, and they did not make fewer mistakes. The tool did save typing, but the bookkeepers spent this time, and a little more, reading and correcting its entries and writing requests to it.

## 4.2 Why the experts were not faster
Our results fit the explanation given for the clerks of the permit offices [@s-r07]. There, the assistant helped most where it supplied knowledge that the clerk lacked: the right rule and the usual wording. Our bookkeepers lacked neither. They know the accounts of a small shop by heart, and they type fast. What the tool offered them was speed in a step, typing, in which they were already fast, at the price of a new step, checking, in which they were careful.

The care was not a weakness. A bookkeeper answers for every number, and an account with a wrong entry is a bad account however fast it was made. The recordings show bookkeepers who did not trust the tool's suggestions without checking them, and the auditor's counts show that they were right not to: the tool suggested wrong accounts and double entries that would have slipped through without the checks.

## 4.3 A shift in mistakes
The total number of mistakes hardly changed, but their kind did. With the tool there were fewer mistakes of typing and reading, and more mistakes of judgment: the right amount in the wrong account, or a true payment entered twice. This shift matters for anybody who checks accounts. A checker who is used to looking for typing mistakes may need to look for other things when a tool has been used.

## 4.4 A lesson from the five
The five bookkeepers who gained most used the tool in a narrow way: only for the simple entries that repeat every month. This is the part of the work in which a suggestion is easy to check, because the bookkeeper knows what the entry should be before seeing it. Whether this way of working would make all experts faster, we cannot say from our data; the five chose it themselves, and they may differ from the others in other ways. It would be worth testing in a new experiment in which bookkeepers are asked, by lot, to use the tool only for repeating entries.

## 4.5 How this fits with other studies
Our result does not contradict the study of the permit offices [@s-r07]; it extends it. There, clerks with more than five years in the job closed only 1% more files with the assistant than without it, and the overall gain came from the beginners. Our bookkeepers, all with eight years or more, are like the most experienced clerks, and like them, they did not gain on average. Taken together, the two studies suggest that the gain from such tools depends less on the tool than on what the person already knows.

The test of AI agents on the desk work of small shops found that agents working alone rarely finished jobs with tables and numbers well enough for the owners [@s-r01]. Our tool did not work alone: a bookkeeper checked everything. The mistakes that slipped through even so, wrong accounts and double entries, are a reminder of why such checks were needed.

The openness score rates bookkeeping tasks as tasks that a chat assistant could do with a person only checking the result [@s-r09]. Our study shows what "only checking" costs in practice when the checker is careful: in our accounts, a third of the time.

## 4.6 What this means in practice
For bookkeepers and the shops that pay them, our results suggest three practical points, which we offer as reasonable readings, not as tested advice.

First, a bookkeeper who expects an AI tool to shorten the monthly close should not count on it. In our study, the average expert closed accounts no faster with the tool, and a few were much slower. A shop that pays by the hour should not expect a lower bill simply because its bookkeeper has such a tool.

Second, the way the tool is used seems to matter more than whether it is used. The five bookkeepers who gained asked the tool only for entries that they could check at a glance. Letting the tool suggest everything and then checking everything was, in our study, the slowest way to work.

Third, a tool changes the kind of mistakes, and checks should follow. With the tool, fewer amounts were wrong, but more entries were in the wrong account or made twice. A bookkeeper who checks the work of a tool, or a tax adviser who checks the work of a bookkeeper, may need to look harder for exactly these mistakes. Matching the bank account line by line, which most of our bookkeepers did anyway, catches double entries; only knowledge of the shop catches a plausible but wrong account.

For the makers of such tools, the bookkeepers' own words point in one direction: they wanted to see why the tool suggested an account. A suggestion that comes with its reason, for example "same supplier as last month's entry on shop supplies", may be checked much faster than a bare suggestion. Whether this is so is a question for a further experiment.

## 4.7 Limits
First, we tested experts only, and only 32 of them. Our result says nothing about beginners, who may gain as the clerks in their first year did.

Second, the bookkeepers had two hours of practice. People may get better with a tool after weeks or months, and the tool may become more useful once it has learned a shop's usual entries. Our experiment, with six unknown shops per bookkeeper, could not show this.

Third, we tested one tool in early 2025. Tools change quickly, and a tool that showed why it suggested an account might be checked faster.

Fourth, the setting was not the bookkeepers' own office, the shops were unknown to them, and they knew that they were being recorded. All of this may have made them more careful than usual, with and without the tool.

Fifth, closing accounts is a task in which a single wrong number matters, so careful checking is part of the job. In tasks in which mistakes matter less, the balance between saved typing and added checking may come out differently.

## 4.8 What comes next
We plan two follow-ups: a study with bookkeepers in their first three years, to see whether beginners gain as the clerks did, and a study in which experienced bookkeepers use the tool in their own offices for three months, to see whether the time spent on checking falls as they learn which suggestions to trust.

# 5. Conclusion
32 experienced bookkeepers were not faster with an AI tool that suggests entries, and they made about as many mistakes with it as without it. The tool saved typing, but the bookkeepers spent the saved time checking its work. For people who already work fast and must answer for every number, checking a tool's work can cost as much time as the tool saves. The few who gained used the tool only where its work was easy to check.

# Statements
**Data.** The accounts come from the guild's archive and cannot be shared. *(Made up for the game: the made-up data set from which every table and figure in this paper was made, with one row per account, is in the folder papers/src/s-r08 of the game.)*

**Funding.** The guild of bookkeepers paid the bookkeepers' fees. The City Work Office paid for the auditor. The authors' time was paid by their institutions.

**Author contributions.** PU planned the study and wrote the paper. SB organised the experiment with the guild. TL coded the recordings with two research assistants and did the analysis. All authors read and approved the paper.

**Competing interests.** None. The maker of the tool gave us free licences for the experiment and did not see the paper before publication.

**Thanks.** We thank the 32 bookkeepers, the guild of bookkeepers for its archive, the auditor, and the two research assistants who coded 192 recordings.

[[references]]

[[pagebreak]]

# Appendix A. Results for each bookkeeper
Table A1 gives, for each bookkeeper, the years in the job, the number of accounts closed with the tool, the mean minutes with and without the tool, and the time with the tool compared with the time without it for the same size of account. Bookkeepers are listed by their study numbers K01 to K32. With so few accounts per person, single values carry much chance; they are shown for description only.

[[table:persons|Table A1]]

# Appendix B. Instructions to the bookkeepers
Each bookkeeper received the following instructions in writing on the first morning.

*Thank you for taking part. Over two days you will close the monthly accounts of six small shops, three each day. The papers come from the guild's training archive; names and numbers that could identify a shop have been removed.*

*Please close each account as you would for a client: complete and correct. There is no time limit, and you may take breaks whenever you like. Please tell us when you take a break, so that we can stop the clock.*

*Before each account, we will throw a coin. If it shows heads, the AI tool will be switched on for this account, and you may use it as much or as little as you like. If it shows tails, the tool will be off.*

*When you are finished, click "close month". After that you cannot change the account.*

*Your screen will be recorded. The recordings will only be used for this study and will be deleted after the study.*

# Appendix C. Coding of the screen recordings
The two research assistants watched each recording and, for every step of 30 seconds, chose the activity that took most of the step.

- **Typing entries:** typing an entry, or changing an entry that the bookkeeper had typed.
- **Reading and correcting the tool's entries:** looking at a suggestion of the tool, comparing it with a document, accepting, changing or deleting it.
- **Writing requests to the tool and waiting:** writing a request in words, or waiting for suggestions to appear.
- **Reading receipts and bank papers:** looking at documents on the screen or on paper without typing.
- **Matching the bank account:** comparing the entries with the bank statement and finding differences.
- **Final checks:** going through the closed list of entries, running the program's checks, and correcting.
- **Other:** anything else, such as searching for a file or setting up the screen.

Steps in which the bookkeeper was away from the screen were counted as breaks and left out.

# Appendix D. One account in the recordings
To show what the numbers in Table 4 look like in practice, we describe one account closed with the tool, chosen by lot from the 97: the second account of bookkeeper K24, who had 18 years in the job. It was the monthly papers of a florist, with 261 documents.

When the bookkeeper opened the month, the tool made its suggestions within a few minutes. The bookkeeper first sorted the paper copies of the receipts into piles, as was the bookkeeper's habit, and then went through the suggestions pile by pile. For the wholesale deliveries of flowers, which make up most of a florist's costs, the bookkeeper accepted the suggestions almost without pause after comparing each amount with the receipt. For the smaller receipts, the bookkeeper often stopped. The tool had put a receipt for buckets on "goods for sale" instead of "shop supplies", and a receipt for a van repair on "fuel"; the bookkeeper changed both. When matching the bank account, the bookkeeper found that the tool had entered a card payment for a delivery twice, once from the receipt and once from the bank line, and deleted one. Hand-written receipts, which the tool could not read, the bookkeeper typed.

The account took 4 hours 02 minutes. The auditor later found two mistakes: a small receipt for coffee for the shop, entered by the tool as "goods for sale" and accepted by the bookkeeper, and a delivery at the end of the month that had been put into the wrong month. In the interview, the bookkeeper said that the tool had saved "the boring part" but that one "did not dare to look away for a minute".

# Appendix E. Rules of the auditor
The auditor compared each closed account, entry by entry, with the checked final accounts from the archive, using the following rules.

- A difference counted as a mistake only if it would change a total in the monthly report of the shop, or the tax to be paid. Different wording of the entry text did not count.
- A single entry could contain only one mistake. If an entry had both a wrong amount and a wrong account, it counted as a wrong amount, because this is the mistake that a check of the totals would find first.
- An entry for a document that was missing from the closed account counted as a missing entry. An entry for the same payment made twice counted once as an entry made twice.
- An entry dated in the next or the previous month counted as an entry in the wrong month, even if the amount and the account were right.
- Where the final accounts from the archive were themselves in doubt, the auditor asked a second tax adviser. This happened for 9 entries; in all 9 cases, the archive was found to be right.

The auditor worked through the 192 accounts in an order drawn by lot, so that accounts of the same bookkeeper were not checked one after another.

# Appendix F. The accounts by kind of shop
Table F1 lists the 192 accounts by the kind of shop. The coins gave each kind of shop accounts with and without the tool, though not in equal numbers; because the model compares accounts of the same bookkeeper and allows for the number of documents, these differences do not bias the main result.

[[table:shops|Table F1]]

# Appendix G. Questions after the experiment
After the sixth account, one of us spoke with each bookkeeper for about fifteen minutes. The talks were recorded and written out. We asked three open questions, always in the same words, and followed up only with "can you say more about that?".

- "When you used the tool, what was easier than usual?"
- "When you used the tool, what was harder than usual?"
- "Would you use the tool in your own work, and if so, for what?"

Two of us read the written-out talks separately and noted the themes that came up; we then agreed on the themes reported in Section 3.7. We did not count how often each theme came up, because the talks were short and the follow-up questions differed.

We also asked each bookkeeper, before and after the two days, to guess how much time the tool would save, or had saved, in a typical month of their own work. We report these guesses only in words, because they were not part of our plan: before the experiment, most bookkeepers expected to save time; afterwards, most did not, and several said that they had been faster without the tool than they had expected to be.
