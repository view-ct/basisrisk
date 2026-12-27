import importlib.util
from pathlib import Path

import pandas as pd
import pytest

HERE = Path(__file__).resolve().parents[1] / "countries" / "sudan"
spec = importlib.util.spec_from_file_location("sudan_build", HERE / "build.py")
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)
T = pd.read_csv(HERE / "sudan_loss.csv")


def test_columns_and_limits():
    assert list(T) == "country,region_code,region,crop,year,planted,harvested,production,loss_percent".split(",")
    assert len(T) == 1208 and T.region.nunique() == 12 and not T.isna().any().any()
    assert not T.duplicated(["region_code", "crop", "year"]).any()
    assert (T.planted > 0).all() and (T.harvested <= T.planted).all()
    assert ((100 * (1 - T.harvested / T.planted) - T.loss_percent).abs() < 1e-5).all()
    assert not T.year.isin(sb.COPIED).any() and (T.year.min(), T.year.max()) == (1990, 2023)
    assert (T.groupby(["region_code", "crop"]).year.nunique() >= 25).sum() == 36


@pytest.mark.parametrize("code,crop,year,planted,harvested", [
    ("SD-GEDAREF", "sorghum, mechanized rainfed", 2015, 2712000, 1179000),
    ("SD-NORTH-DARFUR", "millet, traditional rainfed", 2000, 890820, 396060),
    ("SD-KOR", "sesame, traditional rainfed", 2010, 626220 + 94920, 559440 + 75600)])
def test_three_figures_read_by_hand_from_the_source(code, crop, year, planted, harvested):
    r = T[(T.region_code == code) & (T.crop == crop) & (T.year == year)].iloc[0]
    assert (r.planted, r.harvested) == (planted, harvested)


def test_joined_region_needs_every_state_and_bad_rows_go():
    s = pd.DataFrame([("North Kordofan", 2010, 100, 50), ("South Kordofan", 2010, 100, 100),
                      ("North Kordofan", 2014, 100, 50), ("South Kordofan", 2014, 100, 50),
                      ("Gedaref", 2010, 100, 120), ("Gedaref", 2011, 100, 80)],
                     columns=["admin_1", "year", "planted", "harvested"]).assign(crop="c", production=1.0)
    out, bad = sb.build(s)
    assert [(a, b, round(c)) for a, b, c in zip(out.region_code, out.year, out.loss_percent)] == \
        [("SD-GEDAREF", 2011, 20), ("SD-KOR", 2010, 25)]
    assert bad.year.tolist() == [2010]


def test_proposed_regions_follow_the_rule():
    n = T[T.crop == "sorghum, traditional rainfed"].groupby("region").year.nunique()
    names = sorted(n.index[n >= 25])
    assert [names[i] for i in (1, 4, 7)] == ["Darfur without North Darfur", "Kordofan (North, South, West)", "White Nile"]
