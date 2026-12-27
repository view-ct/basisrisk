# Contributing
[ภาษาไทย](CONTRIBUTING_TH.md)

## Run the checks
From the repository root:

    pip install -r requirements.txt
    pip install -e .
    python -m pytest -q

To see how two rainfall datasets are compared, on made-up data:

    python examples/compare_datasets.py

## Try your own rainfall file
With a `date,mm` (daily) or `year,value` (yearly) CSV; the loss file (`year,loss`, in percent) is optional. On the made-up example:

    python -m basisrisk examples/my_rain.csv --loss examples/my_loss.csv

The terms are set on the same years they are judged on, so real results would look worse.

## Prepare your files
**One number per year.** The test needs a table with two columns, `year` and `value`, and one row per year, for example `1995,412.5`. Write years in the common era (2024, not 2567).

**From Excel.** Give the two columns the headings `year` and `value`, then choose Save As and the type "CSV UTF-8". An `.xlsx` file cannot be read. For daily rain the headings are `date` and `mm`, and the dates must look like 1995-07-01: select the column, open Format Cells, choose Custom and type `yyyy-mm-dd` before you save.

**From daily rain.** `python -m basisrisk RAIN.csv --yearly T.csv` turns a daily file into one number per year and writes `T.csv`, which the test below can read. If you choose nothing, it takes the rain of the driest 30 days in a row between July and October, the rice season in Thailand. That may be the wrong season for your crop: `--season 5-9` takes May to September, and `--index total` takes all rain of the season. A season that runs over the new year is not possible yet. The choice can change the result completely, so choose for a reason and count every choice you look at in `--tries`. Monthly rain is not read: add up the months of your season in a spreadsheet, so that each year has one number, and leave a year empty when one of these months has no value. A year is left out when even one day of its season has no rain value, because a missing day is not a dry day and would look like drought. Days without rain must therefore stand in the file as 0. Station records often have gaps: at six stations in north-east Thailand, only 6 to 8 of the 44 years from 1981 to 2024 have a value for every day from July to October, and the test needs at least 10.

**Loss in percent.** The loss file has the columns `year` and `loss`. Loss is the share of the planted area that was not harvested: if 1,000 hectares were planted and 880 harvested, the loss is 12. This is how the loss records in this project are measured. A yield (tonnes per hectare, kg per rai) is something else. It goes into a file of its own with the header `year,yield`, in one unit throughout and with at least 15 years. Never put it under `loss`: a high yield would be read there as a high loss, and the result would be upside down. Money does not work as it is either. Claims paid divided by the sum insured, in percent, can be entered, but the result then speaks about claims, which leave out uninsured fields and small losses, and not about the harvest. Claims divided by the premium (the loss ratio) cannot be used.

**Yields.** A yield file is given with `--loss`, like a loss file, and the tool works out the loss from it. On yields that are made up, tested with the made-up index:

    python -m basisrisk test examples/my_index.csv --bad low --loss examples/my_yields.csv --tries 1

The loss worked out this way is an estimate: it is how far each harvest falls short of what the years around it suggest was to be expected, and the output prints it year by year so that you can compare it with what you remember. If yields jumped at one point, for example with a new variety or irrigation, good years just before the jump can look like bad ones. A yield per harvested area leaves out the fields that were given up, so the loss comes out too small; a yield per planted area is better.

## Test your own index
Give one value per year (`year,value`), say whether low or high values are bad, and how many versions you have tried. On the example for Khon Kaen:

    python -m basisrisk test examples/my_index.csv --bad low --province "Khon Kaen" --tries 1

The example index is made up and says nothing about Khon Kaen. Instead of `--province` you can give your own loss file with `--loss` (`year,loss`, in percent). On a loss file that is made up as well:

    python -m basisrisk test examples/my_index.csv --bad low --loss examples/my_yearly_loss.csv --tries 1

A country file from `countries/` also works; choose the region and the crop. `examples/my_index.csv` is made up and says nothing about Sudan:

    python -m basisrisk test examples/my_index.csv --bad low --loss countries/sudan/sudan_loss.csv --region Gedaref --crop "sorghum, mechanized rainfed" --tries 1

If you already have a contract, for example "payment starts below 100 mm and is full at 60 mm", give its two levels with `--start` and `--full`, always together. Without them the tool sets the levels itself from the other years and prints them above the table. With `--bad low` the full level is the lower of the two, with `--bad high` the higher; two equal levels mean all or nothing:

    python -m basisrisk test examples/my_index.csv --bad low --province "Khon Kaen" --tries 1 --start 100 --full 60

With your own levels the output also lists what the contract really pays in each of the worst years beside the loss. Read this next to the score: the score shows whether the money comes in the right years, not whether it is enough. Decide on the levels before you look at the losses. Each pair of levels you tried afterwards counts as one more version in `--tries`, because the best of many pairs looks good by luck.

Leave the cell of a missing year empty. Some codes for a missing value, such as -99 or 9999, are refused when they stand far outside the other values; any other value far outside the rest gets a warning and is still scored, and a code of the same size as real values cannot be told apart. For `--tries`, count every window, threshold, data source and trend correction that was looked at, because the chance figure depends on it. Places, crops, first years and both directions of `--bad` count too, if you looked at them. An index whose weights or model were fitted to these same losses cannot be judged this way, whatever number you state: test it on years that were not used for the fit.

How to read RIB ("floor to ceiling"): 0 is as good as no insurance, and below 0 the insured is worse off than without it. The score compares contracts at a premium that equals the average payment. A real premium also pays for costs and profit, so a score a little above 0 can still mean a bad purchase: the output says how far the premium may rise before the gain is gone. 1 is as good as a contract that pays the part of the true loss in the file or province above its worst-20% level, the level passed in about one year in five, for the same premium. It is not a contract that pays the whole loss: in the first example that one would score only +0.40, because the same premium would then also have to pay for the small losses of ordinary years. Compare it with its interval and with the same payments in random years before saying anything about the index. The interval shows how far the score moves when the same years are drawn again by lot; the score of new years falls outside it more often than 1 time in 20. Even an index equal to the loss usually scores below 1, because its payment stops rising at the 95th percentile; the notes under the output give that score. Which parts of this test follow published work, which are choices of this project, and how much a score depends on them is written in [METHOD.md](METHOD.md).

Sometimes the index or the loss slowly rises or falls over the years, and two series that both drift can seem to belong together for that reason alone. The output then adds a second result, under "With the drift over the years taken out", in which the slow change has been removed (from the index only, when the loss was worked out from yields, because that loss has none left). If it says "Good only while the drift is in", the index beat random years with the drift and no longer does without it. It may just follow the years, although some useful indices end up there too. The first result stays the main one, because insurance pays on real losses. With your own `--start` and `--full` there is no second result, since your levels hold for the real values.

The province loss data shipped with the package are for non-commercial use only (CC BY-NC, Office of Agricultural Economics).

## Add a row to the results table
Put `index.csv` and `about.json` in `submissions/NAME/` as described in [submissions/README.md](submissions/README.md), then run:

    python code/results_table.py

## Add a rainfall dataset
1. Write a fetch script in `code/`. Use open data that needs no login where possible. Write the licence and the citation in README.md.
2. Add one loader to `code/panel.py` in the style of `era5_rain`. It returns rain in mm with shape (year, 24 five-day periods of July-October, unit). `weights` gives the area weights. Periods 1-5 of each month have 5 days and the sixth takes the rest.
3. Check the loader:
   - the units are mm;
   - days and years line up with a dataset that is already here;
   - no cell without data lies inside any unit.
4. Add one test like `tests/test_era5.py`.
5. Report rank correlations with the other datasets before looking at any loss.

## Add a province or an index
- Loss is 1 - harvested/planted area.
- Provinces that were split need constant boundaries, as in `code/units.py`.
- Count and report every index you try, including those that fail.

## Rules for claims
- The held-out provinces could be used only once, and that has been done. Anything new tried on these data is exploratory and must say so.
- Loss is not only weather. It also includes flood, pests and disease.
- Results at province level say nothing about a single field.

## Licence
The code is under the MIT licence (`LICENSE`). By sending a change you agree that it is published under the same licence. Data files keep the terms of their sources.
