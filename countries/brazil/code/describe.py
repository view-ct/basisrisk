"""Checks, a description of the loss, and the proposed regions to keep back.

    python countries/brazil/code/describe.py            # numbers used in the README
    python countries/brazil/code/describe.py --recheck  # three values against the live API

No weather is read here, and none may be before a test is fixed in writing.
"""
import sys

import numpy as np
import pandas as pd

from build_loss import DATA, FIRST_YEAR, read
from fetch_ibge import get, url

# "Enough signal" for a crop in a state. Chosen for this file, not taken from a source.
MIN_AREA = 50_000   # hectares, median planted area
MIN_YEARS = 35      # years with a loss value
BAD = 10            # percent; a bad year
MIN_BAD = 5         # bad years needed


def table(d):
    """One row per crop and state."""
    d = d[d.loss_percent.notna()]
    g = d.groupby(["crop", "region_code", "region"])
    t = g.agg(years=("year", "size"), area=("planted", "median"),
              mean=("loss_percent", "mean"), median=("loss_percent", "median"),
              max=("loss_percent", "max"),
              ge5=("loss_percent", lambda s: int((s >= 5).sum())),
              ge10=("loss_percent", lambda s: int((s >= 10).sum())),
              ge20=("loss_percent", lambda s: int((s >= 20).sum())))
    t["worst_year"] = d.loc[g.loss_percent.idxmax(), "year"].to_numpy()
    t["signal"] = (t.area >= MIN_AREA) & (t.years >= MIN_YEARS) & (t.ge10 >= MIN_BAD)
    return t.reset_index()


def keep_back(t):
    """States with signal in any crop, in order of IBGE code; every third one is kept back."""
    states = sorted(t[t.signal].region_code.astype(str).unique())
    return states, states[2::3]


def same_years(d, crop, states):
    """Mean Spearman correlation of yearly loss between pairs of states."""
    w = d[(d.crop == crop) & d.region_code.isin(states)].pivot(index="year", columns="region_code", values="loss_percent")
    r = w.corr("spearman").to_numpy()
    return r[np.triu_indices(len(r), 1)].mean()


def hidden_by_area(d):
    """Years with area loss under 5% although the yield fell at least 30% below the
    median of the five years before and the five after."""
    d = d[(d.year >= FIRST_YEAR) & (d.harvested > 0)].copy()
    d["yield"] = 1000 * d.production / d.harvested
    out = []
    for (crop, code), g in d.groupby(["crop", "region_code"]):
        if g.planted.median() < MIN_AREA:
            continue
        y = g.set_index("year")["yield"]
        for year in y.index:
            near = y[(abs(y.index - year) <= 5) & (y.index != year)]
            if len(near) >= 5 and y[year] <= 0.7 * near.median():
                r = g[g.year == year].iloc[0]
                out.append((crop, r.region, year, r.loss_percent, y[year], near.median()))
    return pd.DataFrame(out, columns=["crop", "region", "year", "loss_percent", "yield", "usual"])


def recheck(d):
    for code, crop, cat, year in (("43", "soybean", "2713", 2005), ("26", "beans", "2702", 2012),
                                  ("24", "maize", "2711", 1998)):
        live = {v["id"]: v["resultados"][0]["series"] for v in get(url("1612", cat, year, year, "N3"))}
        val = {k: int(next(s["serie"][str(year)] for s in live[k] if s["localidade"]["id"] == code))
               for k in ("109", "216", "214")}
        r = d[(d.region_code == code) & (d.crop == crop) & (d.year == year)].iloc[0]
        ok = (val["109"], val["216"], val["214"]) == (r.planted, r.harvested, r.production)
        print(r.region, crop, year, "live", val, "file loss %.2f%%" % r.loss_percent,
              "live loss %.2f%%" % (100 * (1 - val["216"] / val["109"])), "SAME" if ok else "DIFFERENT")
        if not ok:
            raise SystemExit("A value differs from the live API.")


def main():
    d = pd.read_csv(DATA / "brazil_loss.csv", dtype={"region_code": str})
    if "--recheck" in sys.argv:
        return recheck(d)
    pd.set_option("display.width", 200)
    v = d[d.year >= FIRST_YEAR]
    print("Rows with planted area before", FIRST_YEAR, ":", int(d[d.year < FIRST_YEAR].planted.notna().sum()))
    print("Harvested above planted:", int((v.harvested > v.planted).sum()))
    print("\nShare of state-years with harvested equal to planted")
    period = pd.cut(v.year, [1987, 1992, 2002, 2012, 2025], labels=["1988-92", "1993-2002", "2003-12", "2013-25"])
    print((v.harvested == v.planted).groupby([v.crop, period], observed=True).mean().unstack().round(2))
    n = pd.DataFrame(read("1612", "N1"))
    n = n[n.year >= FIRST_YEAR].set_index(["crop", "year"])[["planted", "harvested", "production"]].astype(float)
    s = v.groupby(["crop", "year"])[["planted", "harvested", "production"]].sum()
    print("\nLargest gap between the sum of the states and the national figure:", (s - n).abs().max().max())
    q = pd.read_csv(DATA / "brazil_loss_seasons.csv", dtype={"region_code": str})
    q["crop"] = q.crop.str.split("_").str[0]
    q = q.groupby(["crop", "region_code", "year"])[["planted", "harvested"]].sum()
    gap = (q - v.set_index(["crop", "region_code", "year"])[["planted", "harvested"]]).dropna()
    gap = gap[(gap != 0).any(axis=1)]
    print(f"\nSeasons added up against the yearly total: {len(q)} compared, {len(gap)} differ")
    print(gap)
    t = table(v)
    print("\nBrazil, pooled: loss percent"); print((100 * (1 - s.harvested / s.planted)).groupby("crop").describe().round(1))
    pooled = 100 * (1 - s.harvested / s.planted)
    print("Worst years:", {c: int(y) for c, y in pooled.groupby("crop").idxmax()})
    m = v[(v.crop == "maize") & v.region_code.isin(["24", "27"])]
    print("Maize, mean loss by period"); print(m.groupby(["region", pd.cut(m.year, [1987, 1999, 2012, 2025])], observed=True).loss_percent.mean().unstack().round(1))
    for crop, g in t.groupby("crop"):
        print("\n" + crop, f"- {int(g.signal.sum())} of {len(g)} states with enough signal")
        print(g.drop(columns="crop").round(1).to_string(index=False))
    states, held = keep_back(t)
    name = t.drop_duplicates("region_code").set_index("region_code").region
    print("\nStates with signal:", [f"{c} {name[c]}" for c in states])
    print("Kept back:", [f"{c} {name[c]}" for c in held])
    for crop in ("maize", "beans"):
        use = t[(t.crop == crop) & t.signal].region_code.tolist()
        print(f"{crop}: mean rank correlation of loss between pairs of the {len(use)} states {same_years(v, crop, use):.2f}")
    h = hidden_by_area(v)
    low = h[h.loss_percent < 5]
    print(f"\nYears with yield at least 30% below usual: {len(h)}; area loss under 5% in {len(low)} of them")
    print(h.groupby("crop").loss_percent.agg(["size", lambda x: int((x < 5).sum())]))
    print(low[low.crop.eq("soybean")].round(1).to_string(index=False))


if __name__ == "__main__":
    main()
