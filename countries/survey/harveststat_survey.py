"""Which HarvestStat Africa countries have a real loss record (planted AND harvested area)?

Usage: git clone --depth 1 https://github.com/HarvestStat/HarvestStat-Africa CLONE   (1.4 GB)
       python countries/survey/harveststat_survey.py CLONE
Reads CLONE/data/crop_raw_data/*.csv, writes harveststat_survey.csv next to this file. Counts only.
Only rows marked `data_usage_policy` = Public are read.
A "copied year" is a year in which at least 95% of a country's pairs have harvested exactly equal
to planted: the area was written down once and entered twice. It says nothing about loss.
"""
import sys
from pathlib import Path

import pandas as pd

KEEP = ["country", "fnid", "geographic_unit_name", "admin_1", "admin_2", "product", "season_name",
        "crop_production_system", "season_year", "indicator", "value", "data_usage_policy"]
UNIT = ["region", "product", "season_name", "crop_production_system"]


def pairs(raw):
    """One row per region, crop, season, system and year that has both areas (planted > 0)."""
    d = raw[(raw.data_usage_policy == "Public") & raw.indicator.isin(["Area Planted", "Area Harvested"])]
    d = d.dropna(subset=["value"]).copy()
    d["year"] = d.season_year.astype(str).str[-4:].astype(int)
    # names, not codes: the codes change with every redrawing of borders
    d["region"] = d.admin_1.fillna(d.geographic_unit_name)
    if d.admin_2.notna().any():
        d["region"] = (d.region + "/" + d.admin_2.fillna("")).str.rstrip("/")
    p = d.pivot_table(index=UNIT + ["fnid", "year"], columns="indicator", values="value", aggfunc="first")
    if p.shape[1] < 2:
        return pd.DataFrame(columns=UNIT + ["year", "planted", "harvested", "loss"])
    p = p.dropna().rename(columns={"Area Planted": "planted", "Area Harvested": "harvested"})
    p = p.groupby(UNIT + ["year"])[["planted", "harvested"]].sum().reset_index()
    p = p[p.planted > 0].copy()
    p["loss"] = 100 * (1 - p.harvested / p.planted)
    return p


def copied_years(p, share=0.95):
    same = (p.planted == p.harvested).groupby(p.year).mean()
    return sorted(int(y) for y in same.index[same >= share])


def summarise(country, p):
    row = {"country": country, "pairs": len(p)}
    if not len(p):
        return row
    copied = copied_years(p)
    q = p[~p.year.isin(copied)]
    row.update(copied_years=len(copied), usable_pairs=len(q))
    if len(q):
        years = q.groupby(UNIT).year.nunique()
        row.update(first_usable=q.year.min(), last_usable=q.year.max(), usable_years=q.year.nunique(),
                   longest_series=years.max(), series_25_years=int((years >= 25).sum()),
                   harvested_above_planted_pct=round(100 * (q.harvested > q.planted).mean(), 1),
                   no_loss_pct=round(100 * (q.loss == 0).mean(), 1),
                   loss_median=round(q.loss.median(), 1), loss_p95=round(q.loss.quantile(.95), 1))
    return row


def main(clone):
    rows = []
    for f in sorted(Path(clone, "data/crop_raw_data").glob("adm_crop_data_raw_*.csv")):
        d = pd.read_csv(f, usecols=lambda c: c in KEEP, low_memory=False)
        if "data_usage_policy" not in d:
            print("left out, not in the common layout:", f.name)
            continue
        rows += [summarise(c, pairs(g)) for c, g in d.groupby("country")]
    t = pd.DataFrame(rows).sort_values(["series_25_years", "usable_pairs"], ascending=False)
    ints = [c for c in t if c.endswith(("years", "usable", "series")) or c == "usable_pairs"]
    t[ints] = t[ints].astype("Int64")
    t.to_csv(Path(__file__).with_name("harveststat_survey.csv"), index=False)
    print(t.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
