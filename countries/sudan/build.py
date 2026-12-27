"""Yearly loss of rainfed crops in Sudan, from the raw FEWS NET rows kept in HarvestStat Africa.

Usage: git clone --depth 1 https://github.com/HarvestStat/HarvestStat-Africa CLONE   (1.4 GB)
       python countries/sudan/build.py CLONE
Writes sudan_loss.csv and left_out.csv (rows with harvested above planted) next to this file.
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = "data/crop_raw_data/adm_crop_data_raw_SDSS.csv"
CROPS = {"Sorghum": "sorghum", "Millet": "millet", "Sesame Seed": "sesame", "Groundnuts (In Shell)": "groundnut"}
SYSTEMS = {"traditional_rainfed": "traditional rainfed", "mechanized_rainfed": "mechanized rainfed",
           "Semi-Mechanized (PS)": "mechanized rainfed"}   # the name used in the 2021-2023 reports
# In these years harvested equals planted in every row: one number entered twice.
COPIED = [*range(1975, 1990), 2020]
# States whose borders moved after 1990, joined so that a region means the same land in every year.
JOIN = {s: ("SD-KOR", "Kordofan (North, South, West)") for s in ("North Kordofan", "South Kordofan", "West Kordofan")}
JOIN |= {s: ("SD-DAR", "Darfur without North Darfur") for s in ("South Darfur", "West Darfur", "Central Darfur", "East Darfur")}
PARTS = {"SD-KOR": [(1990, 2004, 3), (2005, 2012, 2), (2013, 2099, 3)],
         "SD-DAR": [(1990, 2011, 2), (2012, 2099, 4)]}
SOUTH_SUDAN = {"Upper Nile"}


def parts(code, year):
    return next((n for a, b, n in PARTS.get(code, []) if a <= year <= b), 1)


def load(clone):
    d = pd.read_csv(Path(clone, RAW), low_memory=False)
    d = d[(d.country == "Sudan") & (d.data_usage_policy == "Public") & d["product"].isin(CROPS)
          & d.crop_production_system.isin(SYSTEMS) & (d.season_name == "Main")
          & d.admin_1.notna() & ~d.admin_1.isin(SOUTH_SUDAN)].copy()
    d["year"] = d.season_year.str[-4:].astype(int)
    # pair the two areas inside one original row name first: 2016 has two versions of the mechanized
    # sector, neither with a planted area
    key = ["admin_1", "product", "crop_production_system", "year"]
    w = d.dropna(subset=["value"]).set_index(key + ["indicator"]).value
    if w.index.duplicated().any():
        raise ValueError("two values for the same state, crop, system and year")
    w = w.unstack("indicator").rename(columns={"Area Planted": "planted", "Area Harvested": "harvested",
                                               "Quantity Produced": "production"}).reset_index()
    w = w[w.planted.gt(0) & w.harvested.notna() & ~w.year.isin(COPIED)]
    w["crop"] = w["product"].map(CROPS) + ", " + w.crop_production_system.map(SYSTEMS)
    if w.duplicated(["admin_1", "crop", "year"]).any():
        raise ValueError("two complete records for the same state, crop and year")
    return w[["admin_1", "crop", "year", "planted", "harvested", "production"]]


def build(state):
    bad = state[state.harvested > state.planted]
    s = state.drop(bad.index).copy()
    codes = [JOIN.get(a, ("SD-" + a.upper().replace(" ", "-"), a)) for a in s.admin_1]
    s["region_code"], s["region"] = zip(*codes)
    g = s.groupby(["region_code", "region", "crop", "year"])
    t = g[["planted", "harvested"]].sum()
    t["production"] = g.production.sum(min_count=1).where(g.production.count() == g.size())
    t["states"] = g.size()
    t = t.reset_index()
    # a joined region needs every state that existed in that year
    t = t[[n == parts(c, y) for n, c, y in zip(t.states, t.region_code, t.year)]]
    t["loss_percent"] = (100 * (1 - t.harvested / t.planted)).round(6)
    t.insert(0, "country", "Sudan")
    cols = ["country", "region_code", "region", "crop", "year", "planted", "harvested", "production", "loss_percent"]
    return t[cols].sort_values(["region_code", "crop", "year"]), bad


def summary(t):
    g = t.groupby(["crop", "region"])
    return g.agg(years=("year", "size"), first=("year", "min"), last=("year", "max"),
                 median=("loss_percent", "median"), sd=("loss_percent", "std"), max=("loss_percent", "max")).round(1)


if __name__ == "__main__":
    out, bad = build(load(sys.argv[1]))
    out.to_csv(HERE / "sudan_loss.csv", index=False)
    bad.to_csv(HERE / "left_out.csv", index=False)
    print(len(out), "rows"); print(bad.to_string()); print(summary(out).to_string())
