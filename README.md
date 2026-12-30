# basisrisk

[![tests](https://github.com/view-ct/basisrisk/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/view-ct/basisrisk/actions/workflows/tests.yml) [![pypi](https://img.shields.io/pypi/v/basisrisk)](https://pypi.org/project/basisrisk/) [![python 3.11 to 3.14](https://img.shields.io/badge/python-3.11_%7C_3.12_%7C_3.13_%7C_3.14-blue)](https://github.com/view-ct/basisrisk/actions/workflows/tests.yml) [![code: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE) [![try it: in your browser](https://img.shields.io/badge/try_it-in_your_browser-blue)](https://view-ct.github.io/basisrisk/)

**Some crop insurance pays whenever one yearly number, such as the season's rain, turns bad, and nobody visits the field. Would yours have paid in the years when the harvest really failed?**

Here you can check that against past years. You bring one number per year (rain, heat, greenness seen by satellite, river level or anything else) and a record of how much of the crop was lost each year. You see in which years the insurance would have paid, whether those were the bad ones, and whether the same payments in years drawn by lot would have done as well.

It is meant for students, researchers, insurers and farmer groups who have such a number and must decide whether to drop it, or to test it further before any insurance rests on it. Any crop and any country will do, as long as the number and the losses come from the same place.

In insurance the yearly number is called an index. The gap between what it pays and what was really lost is called basis risk, which gave the project its name. The project works with open data, and loss records of Sudan and Brazil are included to try. It began with a study of rainfall and rice in Thailand, which has [its own page](THAI_RICE.md).

## Try it in your browser
![The test page as it opens: the question "Is your index really good, or just lucky?" with two buttons, over a river valley of many fields in low sunlight](web/bench.webp)

**Open it here: https://view-ct.github.io/basisrisk/**. There is nothing to install, and your own file stays on your computer.

If you would rather have a copy that also works without internet, take `web/dist/bench.html`. On GitHub, go to the folder `web/dist`, open the file, press "Download raw file" and double-click what you downloaded. It needs no installation and no internet connection, and your own file stays on your computer. The film of farmland on the start page and the 3D land of the example come from a second file, `land.js`. Put it in the same folder if you want to see them; without it the page shows a still picture and flat fields, and everything else works the same.

"See a 1-minute example" shows twelve made-up seasons: you set how little rain makes the insurance pay, and the harvest then shows how many of the bad years it paid in and how many random payments would have reached. To test your own number, press "Test my index" and follow five short steps: drop a file with one row per year, or download one from the page and fill it in. If you have no record of crop losses, you can choose a region in Brazil or Sudan, as long as your number comes from the same region.

New to the idea? `web/dist/field.html` shows it in one minute: a field through 44 made-up years, with and without a payment. You download it in the same way, and the two pages link to each other when they lie in the same folder.

## Test your own index
The same test as a command. It runs on your own computer and sends your files nowhere. Bring one number per year. The command sets it against yearly crop losses and against the same payments made in random years.

With Python 3.11 or newer, one line installs it:

    pip install basisrisk

The example files are not in that download. To try the example below, take them from here with git instead. This fetches only the command and its examples, under 1 MB:

    git clone --depth 1 --filter=blob:none --sparse https://github.com/view-ct/basisrisk basisrisk
    cd basisrisk
    git sparse-checkout set basisrisk examples
    python3 -m venv .venv
    . .venv/bin/activate
    pip install .
    python -m basisrisk test examples/my_index.csv --bad low --province "Khon Kaen" --tries 1

On Windows, replace the two `.venv` lines by `py -m venv .venv` and `.venv\Scripts\activate`. They make a separate Python environment, because the Python of Ubuntu and Debian refuses to install without one; there you may first need `sudo apt install python3-venv`.

The small download leaves out `results/`, `notes/`, `web/` and `submissions/`: links on this page that lead there need the whole repository or the GitHub page.

The command prints a table of the years, then this, then notes on what the result cannot tell:

```text
Paid in 9 years. Hits: 1 of the 9 worst years; by chance 1.8.
Worst years without payment: 8
Share of the money paid outside the worst years: 81%

Floor to ceiling (RIB): -0.356, 95% interval -1.016 to +0.100
  0 = as good as no insurance, at a premium without costs or profit
  the same payments in random years: mean -0.246, 95th percentile +0.146
  chance that a useless index scores this high: about 66.0%
  1 = pays on the province's true loss, but only the part above its worst-20% level, for the same premium
A real premium is higher, because it also pays for costs and profit. On these years the contract that scores 1 is no longer better than no insurance once the premium is about 26% above the average payment.
Not shown to be better than no insurance.
Not clearly better than paying in random years.

Base premium: 12.23% of the sum insured (mean payment, no loading)
```

How to read RIB: 0 is as good as no insurance, and below 0 the insured is worse off than without it. The score compares contracts at a premium that equals the average payment. A real premium also pays for costs and profit, so a score a little above 0 can still mean a bad purchase: the output says how far the premium may rise before the gain is gone. 1 is as good as a contract that pays the part of the province's true loss above its worst-20% level, the level passed in about one year in five, for the same premium. It is not a contract that pays the whole loss: in the example that one would score only +0.40, because the same premium would then also have to pay for the small losses of ordinary years. Even an index equal to the loss usually scores below 1, because its payment stops rising at the 95th percentile. The line on random years shows what the same payments score in years drawn by lot; an index that is not clearly above it has shown nothing.

The score says whether the money comes in the right years. It does not say whether the money is enough to live on after a lost harvest: that depends on how large a sum is insured, and a larger or smaller cover can score very differently.

The example index is made up; the losses are official figures for the whole province, from all causes. A good score is not evidence that an index works: the ten Thai provinces in the package have been looked at many times in this project. Their loss data are for non-commercial use only.

### What is a usual result?
Most useless indices score below 0, and none of the real indices tried in this project so far has been shown to be better than no insurance. So "Not clearly better than paying in random years" does not mean that you did something wrong. Check that `--bad` names the right side and that both files cover the same place. Then think about what really harms the crop, and in which months, before you try another number, and count every number you try. If the result does look good, test the same number, unchanged, on years or places you have not looked at yet. Only then does it begin to count.

A chart or a correlation in a spreadsheet is a good first look, but it treats all years alike. This test looks at the payments: whether they come in the few bad years, what they cost in the others, and whether luck and the number of versions you tried could explain the result.

### Your own files
You need two tables, saved as CSV, with one row per year. These are made-up values:

| `year` | `value` | | `year` | `loss` |
|---|---|---|---|---|
| 2021 | 412.5 | | 2021 | 3 |
| 2022 | 187 | | 2022 | 12 |
| 2023 | 390 | | 2023 | 5.5 |

The left one is your yearly number, here rain in mm, with years in the common era (2024, not 2567). The right one is the loss: the percentage of the planted area that was not harvested. If 1,000 hectares were planted in 2022 and 880 were harvested, the loss is 12. Amounts of money cannot be used as they are.

If your record holds yields, such as tonnes per hectare, put them into a file with the header `year,yield` and give it with `--loss` in the same way. The command works out a loss for each year from them. That loss is an estimate, and [Prepare your files](CONTRIBUTING.md#prepare-your-files) says when it can mislead. Do not put yields under `loss`, because a high yield would be read there as a high loss. The test page in the browser takes the same file.

- `--bad` says which side of your number is bad for the crop: `--bad low` for rain if you fear drought, `--bad high` for heat.
- `--tries` says how many versions you have looked at, this one included. With only one, enter 1. The best of many looks good by luck alone, and the test allows for that. Every other number you test against the same losses counts as one more: for your second number enter 2, for the third 3.
- `--loss FILE` takes the place of `--province` when you use your own losses.
- `--start` and `--full` are for a contract you already have: the value at which payment starts and the value at which it is full, for example `--start 100 --full 60`. Give both or neither. Without them payment starts at the worst 20% of the other years and is full at the worst 5%, and the output prints both levels in the unit of your number.

Two series that both slowly rise or fall over the years can seem to belong together for that reason alone. When the index or the loss drifts like this, the output adds a second result, under "With the drift over the years taken out", in which the slow change has been removed. The first result stays the main one, because insurance pays on real losses.

**No yearly number yet?** For rain, there are two places to look: the records of a weather service, or free rainfall estimates from satellites, such as [CHIRPS](https://doi.org/10.15780/G2JQ0P). A weather service that hands out its records as a table is the easier way. Satellite rainfall comes as maps, not as a table: somebody needs mapping software, or a program that averages the maps over your area, before there is anything to add up. Then add up the rain of the growing season, so that each year has one number. It must describe the same place as your losses: if the losses are for a whole province, use the rain of that province. CHIRPS is named here only as an example, because no rainfall dataset has been shown to be better than another in this project. If you try several datasets on the same losses, each of them counts as one more version for `--tries`.

**From daily rain.** The command also turns a table with the columns `date,mm` into one number per year:

    python -m basisrisk RAIN.csv --yearly T.csv --season 5-9 --index total

`T.csv` then goes into the test. This example adds up all rain from May to September. If you leave out both choices, you get the rain of the driest 30 days in a row between July and October, the rice season in Thailand, which may be wrong for your crop.

A year is left out when even one day of the season has no rain value, because a missing day is not a dry day. Days without rain must stand in your file as 0. The records of weather stations often have gaps, so even a long record can end with fewer than the ten years the test needs. At six stations in north-east Thailand, for example, only 6 to 8 of the 44 years from 1981 to 2024 have rain for every day from July to October.

How to save the tables in Excel, and what to do with daily or monthly data and with insurance claims, is explained in [Prepare your files](CONTRIBUTING.md#prepare-your-files). More on the test itself is in [the guide](CONTRIBUTING.md#test-your-own-index). Which parts of the method follow published work, and which were chosen in this project, is told in [Where the method comes from](METHOD.md).

### Losses of other countries

No loss record of your own? The command also reads the loss files of other countries in `countries/`, where you choose a region and a crop with `--region` and `--crop`. So far these are [Sudan](countries/sudan/README.md) and [Brazil](countries/brazil/README.md); read their limits first. For the [United States](countries/usa/README.md) there are only scripts that build the files, and `--region` does not read them, because they hold another kind of loss: insurance paid, by cause. The small download leaves the folder out: `git sparse-checkout add countries` brings it. An example command is in [CONTRIBUTING.md](CONTRIBUTING.md#test-your-own-index).

### Results so far, and how to cite
Indices tried so far, with the hits expected by chance and the number of versions tried: [results table](results/results_table.md). None of them is shown to be better than no insurance.

There is no paper to cite yet. In a report, give the name (basisrisk), the address of this repository and the date on which you used it. Add your years, the source of the losses and the number of versions you tried, so that others can repeat the test. A result is no basis for selling insurance: nothing here tests whether the terms suit a single farm.

## Why a test is needed
The project began with rice in Thailand. In 2019, 42.2% of the rice area of one province was not harvested. The same insurance contract, paying for a long dry run, would have paid 38% of the insured sum with one open rainfall dataset, 0% with a second and 100% with a third.

On six provinces set aside for a single test, contracts on rainfall caught 13 or 16 of the bad years, depending on the contract. Payments in years drawn by lot would have caught about 12. Nothing tried so far is shown to be better than no insurance, and that is why this project turned into a tool for finding out.

The whole story, with an interactive page: [the Thai rice study](THAI_RICE.md). Details and limits: [REPORT.md](REPORT.md).

This is work in progress, published by view-chulachak, the name in the [licence file](LICENSE). The code is under the MIT licence, so anyone may read it, run it and change it. No independent expert has checked it. It is not insurance or investment advice.

## Change it or add to it
Download the whole repository (about 200 MB) and run the tests first:

    pip install -r requirements.txt
    pip install -e .
    python -m pytest -q

More: [adding a dataset, a region or an index](CONTRIBUTING.md) · [the pages and how to extend them](web/README.md) · method and limits in [notes/](notes/) · [Thai version](README_TH.md)

## Data
- Rice area and production by province: Office of Agricultural Economics, Thailand, https://catalog.oae.go.th/dataset/wet_rice_product (CC BY-NC, non-commercial use only)
- Rainfall: CHIRPS v3, Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P
- Second rainfall dataset: NASA POWER daily corrected precipitation (MERRA-2). The data was obtained from the National Aeronautics and Space Administration (NASA) Langley Research Center (LaRC) Prediction of Worldwide Energy Resource (POWER) Project funded through the NASA Earth Science/Applied Science Program.
- ERA5-Land rain: Muñoz Sabater, J. (2019), ERA5-Land hourly data from 1950 to present, Copernicus Climate Change Service Climate Data Store, doi:10.24381/cds.e2161bac, CC BY 4.0. Contains modified Copernicus Climate Change Service information; summed to 5-day totals and cut to north-east Thailand here.
- Greenness and surface temperature: blended vegetation health, weekly means by province, NOAA Center for Satellite Applications and Research (STAR), https://www.star.nesdis.noaa.gov/smcd/emb/vci/VH/index.php (terms not read at the source)
- Daily rain at ten weather stations in north-east Thailand: Global Historical Climatology Network - Daily (GHCN-Daily), NOAA National Centers for Environmental Information, https://www.ncei.noaa.gov/pub/data/ghcn/daily/ (NOAA asks to be cited; no explicit licence was found)
- Crop losses in other countries: calculated from Produção Agrícola Municipal of IBGE for [Brazil](countries/brazil/README.md), and from ministry and FAO/WFP figures collected by FEWS NET and HarvestStat Africa for [Sudan](countries/sudan/README.md). Sources and terms are on those pages.
- Boundaries: geoBoundaries THA ADM1, from OpenStreetMap contributors (ODbL 1.0)
- Neighbouring countries on the page's maps: Natural Earth 1:50m (public domain)

The code is under the MIT licence (`LICENSE`): use it, change it and pass it on, also commercially, as long as the copyright notice stays with it. The data files are not covered by it. They keep the terms of their sources listed above; the Thai rice data that comes with the package, for example, may not be used commercially.

Interface: shadcn/ui (MIT). 3D: three.js (MIT, web/THREE_LICENSE.txt). Font: Anuphan (SIL Open Font License). The licence texts of everything inside the three pages are in `web/dist/THIRD_PARTY_NOTICES.txt`.
