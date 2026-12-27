# The files in this folder

Raw inputs of the project: rain from three datasets, rice areas by province and the province outlines.
"Not stated" means that neither the scripts in `code/` nor the files say it, and that it was not checked elsewhere.

| Data | Files | What is inside: array, shape, type, order of the axes | Unit and factor | No data | Period | Day boundary | Source and licence |
|---|---|---|---|---|---|---|---|
| `chirps_v3_pentad` | 1056 files `YYYY_MM_P.npy` (year, month, pentad 1 to 6) and `grid.json` | one unnamed array per file, (60, 110) float32; latitude north to south, longitude west to east | mm per pentad, factor 1 | no missing cell in these files | July to October, 1981-2024 | not stated in our scripts, not checked | CHIRPS v3, Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P; licence text not read at the source |
| `chirps_v3_wide` | 44 files `chirps_YYYY.npz` and `grid.json` | `mm` (42, 92, 110) float32; five-day period, latitude north to south, longitude west to east | mm per period, factor 1 | NaN (one sea cell, 18.6N 105.95E) | May to November, 1981-2024 | not stated in our scripts, not checked | as `chirps_v3_pentad` |
| `nasa_power` | 44 files `power_YYYY.npz` and `sources.json` | `mm` (214, 10, 10) float32: day from 1 May, latitude, longitude; `lat` (10,) float64, south to north; `lon` (10,) float64, west to east | mm per day, factor 1 | no missing value in these files | 1 May to 30 November, 1981-2024 | `LST` (field `time_standard` kept in `sources.json`); its hours are not stated in our scripts, not checked | NASA POWER daily PRECTOTCORR (MERRA-2), 0.5 x 0.625 degree; licence not stated; acknowledgement under "Data" in `REPORT.md` |
| `era5_land_pentad` | 44 files `era5land_YYYY.npz` | `v` (42, 47, 56) uint16: five-day period, latitude, longitude; `lat` (47,) float32, north to south; `lon` (56,) float32, west to east | mm = `v` x 0.02 | 65535 (water) | 1 May to 30 November, 1981-2024 | UTC day, 07:00 to 07:00 in Thailand | ERA5-Land hourly data, Copernicus Climate Change Service, doi:10.24381/cds.e2161bac, CC BY 4.0; summed and cut to an area here |
| `wet_rice_product.csv` | 1 file | columns `year`, `crop_year`, `prov_dsc` (province, in Thai), `commodity`, `subcom`, `item`, `data`, `unit`; one row per province, year and item | per row, column `unit`: rai (areas), tonnes (production), kg per rai (yields) | empty `data` cell | crop years 1981-2024 | does not apply | Office of Agricultural Economics, Thailand, https://catalog.oae.go.th/dataset/wet_rice_product ; CC BY-NC, non-commercial use only |
| `wet_rice_plant_month.csv` | 1 file | as above, with a column `month` (in Thai) | per row, column `unit`: rai, or percent of the planted area | empty `data` cell | crop years 1992-2025 | does not apply | Office of Agricultural Economics, Thailand; web address and licence of this file not stated |
| `tha_adm1_simplified.geojson` | 1 file | 77 province outlines; the name is the property `shapeName` | longitude and latitude, in degrees | does not apply | not stated | does not apply | geoBoundaries THA ADM1, from OpenStreetMap contributors, ODbL 1.0 |

Notes:

- **Years.** The column `year` in both rice files is in the Buddhist era. Subtract 543 to get the common era: 2524 is 1981.
- **Five-day periods.** Each month has six: five of five days and a sixth with the days that are left. In the yearly files (`chirps_v3_wide`, `era5_land_pentad`) period 0 starts on 1 May, so July to October is `[12:36]`.
- **Where the grid is.** For the CHIRPS files, `grid.json` holds the transform (cell size and the north-west corner). The other two rain datasets carry `lat` and `lon` in each file; these are cell centres in ERA5-Land.

## Example

Run from the top folder of the repository. It prints the July to October rain of 2011 in ERA5-Land, averaged over the cells that are not water.

```python
import numpy as np
v = np.load('data_raw/era5_land_pentad/era5land_2011.npz')['v']
mm = np.where(v == 65535, np.nan, v * 0.02)
total = mm[12:36].sum(axis=0)
print(round(float(np.nanmean(total))), 'mm')
```
