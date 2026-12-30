# basisrisk

**Some crop insurance pays whenever one yearly number, such as the season's rain, turns bad, and nobody visits the field. Would yours have paid in the years when the harvest really failed?**

`basisrisk` checks that against past years. You bring one number per year (rain, heat, greenness seen by satellite, river level or anything else) and a record of how much of the crop was lost each year. It shows in which years the insurance would have paid, how many of the worst years it reached, and how many the same payments would have reached in random years.

In insurance the yearly number is called an index. The gap between what it pays and what was really lost is called basis risk.

- Try it without installing anything: https://view-ct.github.io/basisrisk/
- Source, full guide and method: https://github.com/view-ct/basisrisk
- คู่มือภาษาไทย: https://github.com/view-ct/basisrisk/blob/main/README_TH.md

## Install

Python 3.11 or newer:

    pip install basisrisk

It runs on your own computer and sends your files nowhere.

## Test your own index

You need two CSV files with one row per year. These are made-up values:

| `year` | `value` | | `year` | `loss` |
|---|---|---|---|---|
| 2021 | 412.5 | | 2021 | 3 |
| 2022 | 187 | | 2022 | 12 |
| 2023 | 390 | | 2023 | 5.5 |

The left one is your yearly number, here rain in mm. The right one is the loss: the percentage of the planted area that was not harvested. Three years only show the layout; a real test needs many more.

    python -m basisrisk test my_index.csv --bad low --loss my_loss.csv --tries 1

- `--bad` says which side of your number is bad for the crop: `low` for rain if you fear drought, `high` for heat.
- `--tries` says how many versions you have looked at, this one included. The best of many looks good by luck alone, and the test allows for that.

If you have no loss record, download [my_index.csv](https://github.com/view-ct/basisrisk/blob/main/examples/my_index.csv), a made-up index, and test it against the official rice losses of a Thai province that come with the package:

    python -m basisrisk test my_index.csv --bad low --province "Khon Kaen" --tries 1

The answer begins like this:

```text
Paid in 9 years. Hits: 1 of the 9 worst years; by chance 1.8.
Worst years without payment: 8
Share of the money paid outside the worst years: 81%
```

It then gives a score with its uncertainty and says how likely a useless index is to score as high. All options are listed by `python -m basisrisk test --help`. The [guide](https://github.com/view-ct/basisrisk#test-your-own-index) explains how to read the result.

## Limits

- A good score is not evidence that an index works, and a result for a province says little about a single field.
- No independent expert has checked this project yet. If you find a mistake, please open an [issue](https://github.com/view-ct/basisrisk/issues).

## Licence

The code is under the MIT licence. The Thai rice losses in the package come from the Office of Agricultural Economics, Thailand ([source](https://catalog.oae.go.th/dataset/wet_rice_product)) under CC BY-NC: non-commercial use only.
