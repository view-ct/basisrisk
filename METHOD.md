# Where the method comes from

This page says, for each part of the test, whether it follows published work or is a choice made in this project, and how much a result can change with another choice. It is meant for readers who want to use or question a score.

## What follows published work

**The score.** A scale on which 0 is as good as no insurance and 1 is as good as a contract that follows the true loss was used before by Kenduiywo, Carter, Ghosh and Hijmans (2021, PLOS ONE, [doi:10.1371/journal.pone.0258215](https://doi.org/10.1371/journal.pone.0258215)), under the name Relative Insurance Benefit (RIB). In both, the contract that scores 1 pays only the part of a loss above a certain level. This tool differs in three ways. That level is the worst-20% level of the other years, where they use a fixed loss of 23 percent. The premium is the plain average payment, where they add 25 percent. And both contracts are scaled to the same premium, where theirs each cost what they pay. On 1,000 made-up records with a moderately useful index, the score worked out in their manner, but with this tool's starting level for the loss and no addition to the premium, typically differed by 0.22 from the score here, and in one record out of twenty by more than 0.48. The middle score was 0.05 in their manner and 0.30 here, mostly because contracts made in their manner paid much less on these records ([results/published_score.txt](results/published_score.txt)). Their published program has not been run beside this tool. Do not set a score from here beside one from their paper.

**The farmer in the calculation has a relative risk aversion of 2.** The higher this number, the more one very bad year weighs against several small losses. Kenduiywo and others use 2 as well, and Kapphan (2011, [MPRA paper 35861](https://mpra.ub.uni-muenchen.de/35861/)) takes it as the main case. With 1 or 3 the score typically moved by less than 0.03, so this choice matters little here.

**Payment rises in a straight line between two levels.** Kapphan describes this as the shape that earlier designs share, and argues that another shape can protect better. This tool tests the simple shape only.

**The levels are set without the year being judged.** A contract tested on the same years it was made from looks better than it is; both works above name this danger. Leaving out one year at a time is this project's own way of dealing with it.

**Bad years without a payment.** Counting how often a bad year goes unpaid, and how much of the money arrives in bad years, follows the idea in Morsink, Clarke and Mapfumo (2016, World Bank Policy Research Working Paper 7744). They work with probabilities and with the price a customer pays. This tool simply counts years.

## What this project chose itself

No source was found, or none has been read yet, for the choices below. They are not recommendations.

**Payment starts at the worst 20% of the other years and is full at the worst 5%.** On 1,000 made-up records, starting at 10% and paying in full at 3%, or 30% and 10%, typically moved the score of a record by 0.08 to 0.22, and in one record out of twenty by more than 0.24 to 0.54 ([results/level_choice.txt](results/level_choice.txt)). You can enter the levels of your own contract with `--start` and `--full`.

**The contract that scores 1 starts to pay at the worst-20% level.** It starts where the tested contract starts, so both are covers for bad years. Starting it at the worst 10% or 30% instead typically moved a score by 0.03 to 0.25. If it paid the whole loss, small losses of ordinary years included, scores would typically be 2 to 4 points lower, and even the loss itself, used as the index, would score far below 0 ([results/ceiling_choice.txt](results/ceiling_choice.txt)). A score therefore speaks only about a cover for bad years. It does not say whether that cover is large enough.

**Both contracts cost the same before they are compared.** Otherwise an index could look better just by paying more. The premium in the comparison is the average payment, without costs or profit. A real premium is higher, and that can remove the whole benefit: in the ten Thai provinces shipped with the package, the contract that scores 1 is no longer better than no insurance once the premium is 13 to 37 percent above the average payment, and in seven of the ten the limit is 21 percent or less. The command prints this limit for your own files.

**The worst years are the worst fifth of the record.** In 44 years that is 9 years.

**A year of daily rain is left out when even one day of the season has no value.** A missing day counted as dry would look like drought. We could not open a source for how many missing days are acceptable, so this strict rule is our own choice. We tried it on 1,000 made-up records, built from the rain of six weather stations, in which half of the seasons lost days. With one missing day, filled in with the average of the other days, the score typically moved by less than 0.01, and typically by 0.06 for total rain if the missing day was the wettest of the season. With one or two missing days the figure for that worst case was 0.11, about as much as leaving the years out (0.10). Allowing one missing day would have brought only one of the six stations to the ten years the test needs.

**The limits behind the warnings** (when losses look like yields, when a value lies far from the others, when index and loss both drift) were set in this project, partly after trying the tool on difficult files. A warning never changes the score.

## Luck

The same payments are moved to random years 10,000 times or more, and the tool reports how often they score at least as high as your index. Shuffling the data many times and counting the real result along with the shuffled ones is described by Kulldorff and others ([2005](https://doi.org/10.1371/journal.pmed.0020059)). If you tried several versions, the figure is raised for that with the Sidak correction, as given by Menyhart and others ([2021](https://doi.org/10.1371/journal.pone.0245824), table 1), on the assumption that the tries are independent of each other and that the years are too. Neither is quite true for real data. When index and loss both change slowly over the years, luck alone reaches a high score more often than the figure says.

## Drift over the years, and yields

Two parts of the tool need to know how a series slowly changes over the years. One is the second result, printed beside the first when the index or the loss follows the years, in which that change is taken out. The other is a yield file, where the yield to be expected in a year has to be estimated before a loss can be worked out: the loss is the share by which the harvest falls short of it.

In both, the slow level is followed by robust locally weighted straight lines. Locally weighted regression is what [Lu, Carbone and Gao](https://repository.library.noaa.gov/view/noaa/48467) 2017 use for maize yields in the United States, and the abstract of Ye and others (2015) favours it, in its robust form, over straight lines through the whole record. Of the second work only the abstract was read.

The rest are choices of this project: local straight lines instead of the parabolas of Lu and others, one width of two thirds of the years for every record, leaving the judged year out when the expected yield is worked out, and asking for at least 15 yields. So are two limits. A series is said to follow the years when its rank correlation with the calendar year is beyond 0.3, and two scores that differ by 0.25 or less are called about the same.

How well this works was tried on made-up records, where the truth is known. Without a jump, that is with a usual yield that is flat, rises evenly or bends, the method found 0.90 to 0.92 of the true worst years with 44 years of yields and 0.88 to 0.90 with 30. With one jump of 40 percent in the yields it found only 0.68 and 0.67, because good years just before the jump look bad ([results/yield_level.txt](results/yield_level.txt)). For the drift, a useless index that rises over the years was wrongly told from luck in 13 to 16% of the records before the drift was taken out, and in 4 to 5% after ([results/trend_trial.txt](results/trend_trial.txt)). Real yields and real drifts can behave differently from made-up ones. If bad harvests really become more frequent, the expected yield sinks with them, so part of that worsening is taken for a normal change and the losses of the later years come out too small.

## What is not settled

No independent expert has checked the method.
