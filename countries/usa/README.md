# US crop insurance claims as loss data (USDA RMA)

**Verdict: usable, by state and crop, 1989-2025, with the right denominator.** Drought claims can be separated from other causes as reported by loss adjusters, but not cleanly from heat, irrigation failure and price. The clean file is **not in this repository**, because permission to pass the data on is not established. Two scripts rebuild it in a few minutes.

No weather and no index has been joined with these data.

## 1. Rebuild

```bash
python countries/usa/scripts/usa_fetch.py /tmp/rma
```
```bash
python countries/usa/scripts/usa_loss.py /tmp/rma
```
```bash
python -m pytest -q tests/test_country_usa.py
```
The first downloads about 230 MB. The second writes `data/usa_loss_open.csv` (2.6 MB) and `data/usa_loss_held_back.csv` (0.7 MB, see section 7; do not open it). Git ignores both. `scripts/usa_report.py /tmp/rma` prints every other number on this page.

Columns: `country, region_code` (FIPS)`, region, crop, year, cause_group, indemnity, liability` (US dollars)`, loss_percent`. Crops: corn (RMA code 0041), soybeans (0081), wheat (0011), rice (0018). Relatives with their own code, such as sweet corn or hybrid seed, are left out. An insured state without claims in a group has 0. A state without insured liability in a year has no row.

This is another kind of loss than in the other country files, so the columns differ and `--region` and `--crop` of the command do not read it. To hold an index against it, cut out one series. The index here is made up, so its result means nothing:
```bash
awk -F, 'NR==1{print "year,loss"} $3=="NE"&&$4=="corn"&&$6=="drought"{print $5","$9}' countries/usa/data/usa_loss_open.csv > /tmp/ne_corn_drought.csv
```
```bash
python -m basisrisk test examples/my_index.csv --bad low --loss /tmp/ne_corn_drought.csv --tries 1
```
A cut-out file no longer knows which states are kept back: take open states only.

## 2. Terms of use (read on 2026-12-25): not established

| Official page | What it says |
|---|---|
| [data.gov record of 2026-08-01, cause of loss](https://catalog.data.gov/harvest_record/5ccf4dd4-82b5-4374-ba09-2e426e194d9e) | `"license":"https://creativecommons.org/publicdomain/zero/1.0/"` (CC0) |
| [data.gov record of 2026-12-02, same dataset, the one now shown](https://catalog.data.gov/harvest_record/1f904d11-d552-4231-a072-6ece6ec21a53) | `"accessLevel":"public"`; the licence field is gone |
| [data.gov, Summary of Business](https://catalog.data.gov/dataset/summary-of-business) (our denominator) | "Access Level public"; no licence |
| [RMA copyright page](https://www.rma.usda.gov/about-rma/website-policies-important-links/copyright-information) | speaks only of software images, not of data |

"Public" says who may read the data, not who may pass them on. Work of the US government is generally free of copyright inside the US, and a search summary says that USDA calls most of its web content public domain, but [USDA's policy page](https://www.usda.gov/policies-and-links) refused our automated request, so it was not read. On 2026-12-26 the page refused again, and the newer data.gov record still names no licence. Hence: scripts and a few totals here, no data. If a person reads that page and is satisfied, the two CSV files can be committed.

## 3. What the files are

| | Cause of loss (`colsom_YYYY.zip`) | Summary of Business (`sobcov_YYYY.zip`) |
|---|---|---|
| Page | [cause-loss](https://www.rma.usda.gov/tools-reports/summary-of-business/cause-loss) | [state-county-crop](https://www.rma.usda.gov/tools-reports/summary-of-business/state-county-crop-summary-business) |
| One row | claims of one county, crop, insurance plan, coverage category, stage of the crop, cause and month of loss | all policies of one county, crop, plan, coverage category, delivery type and coverage level |
| Cause, month | yes; year of loss filled from 2003 | no |
| Liability, premium, indemnity | yes, but only of policies with a claim | yes, of all policies |

Both have one layout in all 37 years, 1989-2025: 30 and 28 fields in every row. Within that layout the content changes: cause names are blank in 1989 and 1990 (codes are there), the price cause appears in 1997-1998, "all other causes" from 2011.

`year` is RMA's commodity year, the year of the normal harvest. For winter wheat the damage can lie in the autumn before.

data.gov says that the past five years are still updated and older years are static. The files for 2022-2025 were in fact changed in December 2026. **Treat 1989-2021 as final (33 years) and 2022-2025 as provisional.**

### The denominator
The suspicion was right: the cause-of-loss file holds claims only. In 99% of its rows (four crops) a policy was paid. Its liability is 6% to 44% of all insured liability, depending on the year. It also repeats policies that had several causes: adding up its rows gives 1.3 to 1.6 times as many paid policies as there were.

So: **loss cost = indemnity of the cause (cause-of-loss file) / liability of all policies (Summary of Business)**.

| Drought, four crops, open states | 1996 | 2002 | 2012 | 2014 | 2017 |
|---|---:|---:|---:|---:|---:|
| Right: all liability | 1.6% | 8.0% | 11.4% | 1.8% | 0.9% |
| Wrong: liability in the claims file | 14.3% | 33.5% | 31.3% | 4.0% | 6.0% |

The error is not a constant factor (2 to 16 times), so it would also change which years look worst.

Total indemnity in the two files agrees within $1,000 in all 3,691 state-crop-years of the open states. In the kept-back states six state-crop-years, all of 2019, differ, by at most 0.4% (section 7).

## 4. One total worked out a second way

Corn, Nebraska, 2012, from the raw rows, without our code:
```bash
unzip -p /tmp/rma/colsom_2012.zip | awk -F'|' '$2=="31"&&$6=="0041"{a+=$29; if($12=="11")d+=$29} END{printf "drought %.2f all %.2f\n",d,a}'
```
```bash
unzip -p /tmp/rma/sobcov_2012.zip | awk -F'|' '$2=="31"&&$6=="0041"{l+=$21;i+=$27} END{printf "liability %.0f indemnity %.0f\n",l,i}'
```

| | awk on raw rows | our file |
|---|---:|---:|
| Drought indemnity ($) | 944,729,714.07 | 944,729,714.07 |
| Indemnity, all causes ($) | 1,197,226,914 (both files) | 1,197,226,914 |
| Liability ($) | 5,926,603,362 | 5,926,603,362 |
| Drought loss cost | 15.94% | 15.94% |

On 2026-12-26 all files were fetched anew and the table rebuilt. The figures above came out the same, and two more series-years read with awk equal the file: wheat, Kansas, 2014 (drought indemnity 295,322,250.12, liability 1,681,406,068) and wheat, Texas, 2011 (156,522,611.66 and 454,265,047).

## 5. Causes to groups

The full table with notes is `cause_groups.csv`. An unknown code stops the build.

| Group | RMA codes | Share of indemnity: corn / soybeans / wheat / rice |
|---|---|---|
| drought | 11 drought, 10 drought deviation (to 1993) | 41 / 42 / 48 / 0% |
| excess_moisture_flood | 31 excess moisture, 32 poor drainage, 51 flood | 25 / 32 / 14 / 40% |
| heat | 12 heat, 62 hot wind, 22 excess sun | 7 / 5 / 4 / 7% |
| irrigation_failure | 13 supply, 14 equipment, 15 land not prepared | 1 / 0 / 1 / 40% |
| cold | 41-45 frost, freeze, cold winter, cold wet weather, chilling | 2 / 3 / 13 / 1% |
| storm_wind_hail | 21, 46, 47, 61, 63, 64, 92 | 10 / 7 / 14 / 7% |
| pest_disease_wildlife | 09, 71, 72, 81, 82, 93 | 1 / 1 / 2 / 1% |
| price | 01 decline in price, 02 price difference | 8 / 7 / 4 / 1% |
| area_plan_cause_unknown | 55 | 5 / 4 / 1 / 4% |
| other | the rest, with XX "all other causes" | under 1% each |
| all | every row | 100% |

Open states, 1989-2025, in dollars. In rice, drought is almost never the recorded cause: a dry year shows up as "failure of irrigation supply". For rice, use that group or leave drought out.

## 6. Can drought really be separated? And other traps

**By recorded cause, yes. As a physical event, only partly.** The adjuster's cause is one label on a mixed event. Heat, hot wind and failed irrigation supply often belong to the same drought. Decide before any test whether these are added; do not try both and keep the better one.

- **Price.** Revenue policies pay when price falls (own code, 8% of corn indemnity) but also raise a drought payment when price rises, and that part stays under "drought". Corn drought loss cost in 2012: 15.8% under revenue plans, 6.6% under yield plans. The two groups of farmers and places differ too, so the gap is not all price. Revenue plans hold about 90% of corn liability since 2012, none before 1997.
- **Who is insured, and how well.** Insured corn acres in farm-level plans doubled from 21 to 42 million between 1994 and 1995, when a basic cover was introduced. The basic cover (50% level) was half of the acres in 1995 and 1% in 2025. The mean coverage level rose from 0.61 (1995) to 0.77. Subsidy rose from about 26% to 62% of premium. The same drought therefore costs a different percentage in 1990 and in 2020. A check on 2001-2021 alone is advisable; it must be written down beforehand.
- **Selection.** Farmers choose whether and how to insure, so insured land need not be like all land, above all before 1995.
- **Deductible.** Only loss above the deductible counts (on average 23% or more). Small and medium losses read as 0 or nearly 0.
- **County-level plans.** Group and add-on plans (code 55) record no weather cause. Their share of indemnity was 1% to 2% in 2011-2019, but 8% in 2024 and 21% in 2025: drought is increasingly understated. These plans hold up to 14% of corn liability (2006; 6% in 2025), and the add-on kind counts land again that is already insured.
- **Fields never planted.** 29% to 57% of excess-moisture indemnity is for prevented planting. The insured value is then a fixed share, not a harvest loss.
- **Negative rows.** RMA has rows with negative indemnity (corrections and similar; the layout allows them without explaining). They are kept so that totals agree; 56 of 40,480 cells come out below zero, none under -0.6%.
- **Small states.** With little liability one bad farm makes a big percentage; one cell exceeds 100%. For tests use the states that pass section 7.

### Beside Thailand's loss

| | Thailand (this repository) | USA (here) |
|---|---|---|
| Measures | 1 - harvested/planted area | insurance money paid per dollar insured |
| Cause | all mixed | recorded, one label per claim |
| Covers | all planted area | insured farms only |
| A poor harvest on harvested land | not seen | seen, above the deductible |
| Price | none | partly inside |

It can stand for: in which years insured farmers in a state had large drought claims, and how large beside other years. It cannot stand for yield loss, for the loss of uninsured farms, for a farmer's own basis risk, or for a percentage to be compared with Thailand's. Compare ranks and scores within a country only. Because the measure is itself an insurance payment, a good score means "pays like the present US insurance", not "pays the true damage".

## 7. States kept back for one later test

Decided by the project on 2026-12-26, for all crops, before any weather was looked at. The project worked the rule out again separately and got the same nine states.

Rule, which reads liability and postal codes only, never loss or weather:
1. A state counts for a crop if it was insured in every year 1989-2021 and has at least 0.5% of that crop's liability over those years. 27 states pass (corn 19, soybeans 18, wheat 22, rice 5).
2. In each US census region, order these states by SHA-256 of `usa-held-back-1|` + postal code and keep back the first third (rounded). A state is kept back for all crops, with all its counties.

**Kept back: AR, ID, IL, IN, MS, MT, ND, OK, SD** (`held_back.txt`, with their FIPS codes). Open for development: CA, CO, IA, KS, KY, LA, MI, MN, MO, NC, NE, OH, OR, PA, TN, TX, WA, WI, and the small states that failed step 1.

What was already seen, stated openly: before the rule was run, checks printed national totals by cause with all states in them, and the all-cause 2019 claims of six state-crops, all now kept back (Arkansas corn, rice and soybeans; Illinois corn; Indiana corn and soybeans), and a handful of single sample rows. No yearly series and no drought loss of a kept-back state was looked at. All tables above use open states.

Weakness: kept-back states share the same years and often the same drought as their neighbours. The test has about 33 years of evidence, not 9 x 33, and is not independent of what is learned on the open states. That is also why this holds back whole states rather than counties. The drought of 2012 is known to everybody.

## 8. Still open

1. A person reads USDA's policy page and decides whether the CSV files may be committed (section 2).
2. Before anyone looks at a result: fix crop, cause group (drought alone, or with heat and irrigation supply), years and season.
