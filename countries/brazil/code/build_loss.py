"""Make the tidy loss files from the saved IBGE answers.

    python countries/brazil/code/build_loss.py

Writes data/brazil_loss.csv (yearly totals) and data/brazil_loss_seasons.csv
(maize and beans by season, from 2003). Only the first is in git, see README.md.

loss_percent = 100 * (1 - harvested / planted). It has every cause: drought,
flood, frost, hail, pests, disease and fields left for economic reasons.
"""
import csv
import json
from pathlib import Path

from fetch_ibge import CROPS, RAW, SEASONS, VARIABLES, jobs

DATA = RAW.parent / "data"
FIELDS = ["country", "region_code", "region", "crop", "year",
          "planted", "harvested", "production", "loss_percent"]
FIRST_YEAR = 1988  # planted area does not exist before


def number(text):
    """IBGE symbols: '-' is a true zero, '...' not available, '..' not applicable, 'X' withheld."""
    if text == "-":
        return 0
    if text in ("...", "..", "X"):
        return None
    return int(text)  # anything else unknown must fail loudly


def loss_percent(planted, harvested):
    """Loss in percent, or None if it is not defined or the two areas contradict each other."""
    if not planted or harvested is None or harvested > planted:
        return None
    return round(100 * (1 - harvested / planted), 4)


def tidy(answer, crop):
    cells = {}
    for v in answer:
        for s in v["resultados"][0]["series"]:
            place = s["localidade"]
            for year, text in s["serie"].items():
                row = cells.setdefault((place["id"], int(year)), {"region": place["nome"]})
                row[VARIABLES[v["id"]]] = number(text)
    out = []
    for (code, year), c in cells.items():
        if c["planted"] == 0 and c["harvested"] == 0:
            continue  # the crop was not grown
        if all(c[k] is None for k in ("planted", "harvested", "production")):
            continue  # nothing is known: the state did not exist or was not surveyed
        out.append(dict(country="Brazil", region_code=code, region=c["region"], crop=crop,
                        year=year, planted=c["planted"], harvested=c["harvested"],
                        production=c["production"],
                        loss_percent=loss_percent(c["planted"], c["harvested"])))
    return out


def read(table, level="N3"):
    names = CROPS if table == "1612" else SEASONS[table]
    rows = []
    for name, t, category, _, _, lev in jobs():
        if t == table and lev == level:
            rows += tidy(json.loads((RAW / name).read_text(encoding="utf-8")), names[category])
    return sorted(rows, key=lambda r: (r["crop"], r["region_code"], r["year"]))


def write(path, rows):
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if None not in (r["planted"], r["harvested"]) and r["harvested"] > r["planted"]]
    print(f"{path.name}: {len(rows)} rows, {sum(r['loss_percent'] is not None for r in rows)} with loss")
    for r in bad:
        print("  harvested above planted, loss left empty:", r["region"], r["crop"], r["year"],
              r["planted"], r["harvested"])


if __name__ == "__main__":
    write(DATA / "brazil_loss.csv", read("1612"))
    write(DATA / "brazil_loss_seasons.csv", read("839") + read("1002"))
