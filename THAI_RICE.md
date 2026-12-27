# The Thai rice study

This is the study the project began with. The tool that grew out of it, for any crop and any country, is on the [front page](README.md). The sources and terms of all data are listed [there](README.md#data) as well.

## First study: which rainfall ruler?

Rainfall index insurance pays a farmer when a rain figure falls below a limit, without anyone inspecting the field. The first study asks how much the price and the payouts change when that figure comes from a different open rainfall dataset, judged against official losses of Thai in-season rice.

![The interactive page: a rice farm, the payout under three rainfall datasets, a map of measured rain, and a map of Thailand](web/preview.webp)

Same province, same year, three datasets. In 2019 official figures put 42.2% of the planted rice area of Nakhon Ratchasima (Korat) as not harvested. A contract that pays for a long dry run would have paid 38% of the insured sum with CHIRPS, 0% with NASA POWER and 100% with ERA5-Land.

This year was picked because the datasets disagree. The choice of contract matters too: one that pays for the driest 30 days would have paid in full with all three that year. With the dry-run contract the three do not all agree on whether to pay in 7 of 44 years; with each of the two other contracts on the page it is 8 of 44.

## Open the page of the Thai study
Download the whole repository (about 200 MB), or after the small download described on the [front page](README.md) run `git sparse-checkout add web/dist`. Then open `web/dist/index.html` in a browser. Nothing needs to be installed.

1. The page opens in Thai: press EN at the top right first. Then press "See 2019" and watch the season.
2. Choose another dataset and see whether the farmer is still paid.
3. Move the slider to set your own terms.
4. Zoom out to the province's rain map, the region and the country, and pick one of ten provinces.

New to index insurance? "Learn step by step" on the first screen explains how the premium is worked out, in eight short steps.

The landscape is invented. The numbers come from the data, but they are for whole provinces, and the payout terms were set on the same 44 years that the page replays.

Keep the `web/dist/data/` folder beside `web/dist/index.html`: other provinces and the maps read from there.

## What the results say so far
The question this project now asks is which open index really lowers the risk of paying in the wrong years, and by how much. It is open: nothing tried so far has been shown to do so.

From nine provinces in north-east Thailand, 1981 to 2024, and a single test on six others that had been set aside. Details and limits: [REPORT.md](REPORT.md).

- Years in which the driest 30 days had less rain tended to have more loss, but the link is weak, and with CHIRPS rain it did not pass a stricter test that keeps the order of the years.
- On the six provinces set aside, the driest 30 days passed one of two checks, which is weak evidence. A dry October and very wet years were not confirmed. That does not show that there is no link. "Set aside" is an agreement within this project, not a lock: the figures are public at the source.
- Simulated contracts there caught hardly more of the worst years than payments placed at random: 13 against about 12 for the driest 30 days with CHIRPS, 16 against about 12 for total rain.
- No dataset is shown to be better than another.
- Using terms from one dataset with rain from another can change how often the contract pays, and so its price.
- Loss here includes flood, pests and disease, not only dry weather. Province figures say nothing about a single field.

## Run the analysis again
Only needed to rerun the study or to change something. Download the whole repository first:

    pip install -r requirements.txt
    pip install -e .
    python code/korat_check.py
    python code/korat_contract.py

To compare two rainfall datasets on made-up data: `python examples/compare_datasets.py`.
