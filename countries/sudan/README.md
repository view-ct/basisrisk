# Sudan: yearly loss of rainfed crops, 1990-2023
[ภาษาไทย](README_TH.md)

`sudan_loss.csv`: 1,208 rows, 12 regions, four crops (sorghum, millet, sesame, groundnut) under traditional and mechanized rainfed farming. 36 region-crop series have 25 years or more. Areas in hectares, production in tonnes. `loss_percent` = 100 x (1 - harvested / planted). Made by `build.py`.

**Source.** Federal Ministry of Agriculture and Forestry, Sudan, up to 2015; from 2015 on mostly tables of the FAO/WFP crop assessment missions (CFSAM). Collected by FEWS NET, kept as raw rows in [HarvestStat Africa](https://github.com/HarvestStat/HarvestStat-Africa) (`data/crop_raw_data/adm_crop_data_raw_SDSS.csv`, commit c80b451, 2026-09-30). Cite: Lee et al. (2025), Scientific Data 12, 690, https://doi.org/10.1038/s41597-025-05001-z.

**May it be passed on?** The repository says "available for free and unrestricted use", its licence file is MIT, and every row used is marked "Public". On this basis the table is included. The terms on the FEWS NET site itself could not be read from here.

## Read this before using it
- **1975-1989 and 2020 are left out.** In those years harvested equals planted in every row of the source: one number entered twice, not "no loss". First usable year: 1990.
- **Gaps.** No sorghum or millet for 2016-2020, no sesame for 2020, no groundnut after 2016.
- **Loss has many causes**: drought, flood, pests, birds, war, no labour or fuel for the harvest, low prices. It is not drought loss. It also misses fields that were harvested with a poor yield. Fighting (Darfur from 2003, much of the country in 2023) can raise the loss without any lack of rain, and can make the figures themselves poor.
- **Loss is high in normal years** (median 25% for traditional sorghum in Blue Nile, 40% in North Darfur). Farmers here sow more than they expect to reap; a good year is not a year without loss.
- **Many figures are round estimates**, not measurements.
- **Changed borders.** West Kordofan was dissolved in 2005 and came back in 2013; Darfur was split further in 2012. North, South and West Kordofan are joined into one region, and so are South, West, Central and East Darfur. A joined region has a value only when every state of that year has one. South Sudan (Upper Nile, Renk, "Southern Region") is left out.
- **Changed names.** "Mechanized" is called "semi-mechanized" in the 2021-2023 reports; both are treated as one. In 2020 and 2021 the source holds near-identical figures under both names.
- **Five rows are left out** because harvested is above planted (`left_out.csv`), among them West Kordofan millet in 2022 and 2023, where the planted area is clearly wrong.
- **Irrigated crops are left out.** Their loss hardly moves (median 3 to 7% in most schemes) and cannot test a rain index.

## Checks
Three figures read from the source with separate code: Gedaref, mechanized sorghum 2015, 2,712,000 ha planted and 1,179,000 harvested, loss 56.5%; North Darfur, traditional millet 2000, 890,820 and 396,060, loss 55.5%; Kordofan, traditional sesame 2010, North 626,220 + South 94,920 planted and 559,440 + 75,600 harvested, loss 11.9%. All agree.
Against another publication: the FAO/WFP mission of January 2015 is quoted as saying that about 80% of the planted area was harvested, against 53% the year before. This table gives 82% for 2014 and 54% for 2013. The quote was seen in a search result only, the report was not opened, and the two do not cover exactly the same crops.

## Proposal: regions to keep back
Made before any weather was looked at. Take the regions with 25 years or more of traditional sorghum, in alphabetical order, and keep back the second, fifth and eighth: **Darfur without North Darfur, Kordofan, White Nile**. To test an index on: Blue Nile, Gezira, Kassala, North Darfur, Sinnar. The rule uses neither loss nor weather, but the loss of all regions was seen while this table was made. Loss moves together between regions (mean correlation 0.35), so eight regions count for fewer than eight. **Accepted by the project on 2026-12-26, for all crops** (`held_back.txt`). This is an agreement, not a lock: the figures are in the table.
