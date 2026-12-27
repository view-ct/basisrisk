# Whole country without the South: design (planner review 8, 2026-12-26)
Written before any rain of these provinces was joined with their loss. This is the design, NOT the freeze and NOT a permission to open. The freeze (notes/10_country_freeze.md) comes after P16 and P17 are reviewed; the opening (notes/11_country_opening.md) in a later planner run than the freeze. No worker creates these two files.

## What was known when this was written
Planting months and planted area (P15). The first feasibility check looked at the national rice file to pick Korat, so it cannot be ruled out that mean or maximum loss of some of these provinces was seen. Their link between rain and loss was never looked at. The years are the same as in all earlier tests. The loss of Phetchabun was read by a script during a page trial.

## Provinces (notes/09_country_units.csv)
Candidates: not used before, not in the South, outline inside the data box. Left out before any loss is read: planted area under 100,000 rai (mean 2015-2024); more than half of the planting after July in 1992-2004 or in 2015-2024, because a July-October window does not cover that crop (Phrae, Kanchanaburi, Phetchaburi, Ratchaburi); Phetchabun. Prachin Buri and Sa Kaeo are one unit, because Sa Kaeo was split off in 1993.
The 27 units left were ranked by planted area within each region, and in each pair of neighbours a coin (numpy default_rng, seed 2027 for the North and 2028 for the Central region, one draw a pair) decided:
- group "rain": 8 North, 6 Central. For the rain test below, once.
- group "reserve": 7 North, 6 Central. Kept for one later test of an index that is not rain (plant health or soil water). If none is good enough on the training provinces, it stays closed.
Regions: the common four-region grouping used on the page (web/LOG.md, W3d); "Central" includes the east.

## Season
July-October everywhere, as before. Reasons: in both periods at least half of the planting is done by the end of July in every unit kept, so the crop stands in the field in these months; and it makes this a repetition of an earlier finding instead of a new search. A separate season for each region or an added May-June part would be a further try with no reason from our own results. Weakness: a failed start of the season is not seen, and planting moved earlier between the two periods in many provinces.

## Test: does the driest-30-days link hold outside the north-east?
CHIRPS, I2 only (lowest sum of 6 consecutive 5-day periods, July-October), 1981-2024. Reason for one index: it is the only one with any support in the first held-out test. Two tests, North and Central, never pooled, because their farming and water supply differ. Mean Spearman over the units of the region, one-sided (drier = more loss), 20,000 whole-year permutations (seed 1) and 43 circular shifts.
- "confirmed": permutation p < 0.025 AND circular p < 0.05.
- "weakly supported": permutation p < 0.025 only.
- "not confirmed": otherwise.
0.025 is 0.05 shared between two regions. The circular limit is 0.05 because 44 shifts cannot give less than 0.0227, so "confirmed" rests on the permutation limit for the two-region correction.
Expected beforehand: much of the Central region is irrigated and has river floods, so no link there would be no surprise. With 6 to 8 units that share their years a real link of the size seen so far (about -0.2) can be missed. "Not confirmed" is not "no link".

## Contracts there: descriptive, no pass rule
I1 and I2, CHIRPS and NASA POWER, own terms, leave-one-year-out, 80th and 95th percentile, premium = mean + 0.2 sd, by region: paid, hits among the 9 worst years, hits by chance, money share, mean premium. ERA5-Land joins only if its country files are on main when the freeze is written.
Differences in price between datasets need no loss and may be computed for all 27 units at any time.

## Dated note, 2026-12-26 (planner review 9), before any loss there was read
P16 and P17 are reviewed, but the freeze is put off. The main question is now which index lowers basis risk (notes/08_owner_requests.md, point 11), and these provinces can be used once. P21 first estimates what a test there can detect. After it the planner either freezes this design as it stands, replaces it by one comparison of a candidate from P20 with rain, or leaves the provinces closed. Any change is made and dated here before loss is read.

## Dated note, 2026-12-26 (planner review 10), before any loss there was read
P20 gave no candidate. P21: a RIB difference from rain must be about 0.4 to 0.9 to be seen with 80% power, and the rain link test would find a real rho of -0.20 in 62 to 67% of cases per region. Decision: both groups stay closed. Opening "rain" now would spend it on a question that is no longer the main one, with a one in three chance of missing the link even if it is real. Soil water (P22) is judged on the training provinces first. The design above is kept unchanged, unused.
