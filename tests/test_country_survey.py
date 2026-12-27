import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parents[1] / "countries" / "survey"
sys.path.insert(0, str(HERE))
import harveststat_survey as hs  # noqa: E402


def raw(rows):
    cols = ["country", "fnid", "geographic_unit_name", "admin_1", "admin_2", "product", "season_name",
            "crop_production_system", "season_year", "indicator", "value", "data_usage_policy"]
    out = []
    for fnid, year, planted, harvested, policy in rows:
        for ind, v in (("Area Planted", planted), ("Area Harvested", harvested)):
            out.append(["X", fnid, "A", "A", None, "Maize", "Main", "all", f"Main {year}", ind, v, policy])
    return pd.DataFrame(out, columns=cols)


def test_pairs_join_a_region_whose_code_changed_and_skip_closed_rows():
    p = hs.pairs(raw([("X1", 2000, 100, 100, "Public"), ("X2", 2001, 200, 150, "Public"),
                      ("X2", 2002, 200, 10, "FEWS NET Only"), ("X2", 2003, 200, None, "Public")]))
    assert p.region.unique().tolist() == ["A"]
    assert p.year.tolist() == [2000, 2001]
    assert p.loss.tolist() == [0, 25]


def test_copied_years_are_left_out():
    p = hs.pairs(raw([("X1", 2000, 100, 100, "Public"), ("X1", 2001, 200, 150, "Public")]))
    assert hs.copied_years(p) == [2000]
    row = hs.summarise("X", p)
    assert (row["usable_pairs"], row["first_usable"], row["copied_years"]) == (1, 2001, 1)


def test_survey_table_backs_the_page():
    t = pd.read_csv(HERE / "harveststat_survey.csv").set_index("country")
    assert t.index[t.series_25_years > 0].tolist() == ["Sudan"]
    page = (HERE.parent / "CANDIDATES.md").read_text(encoding="utf-8")
    for c in ("Sudan", "Zambia", "Angola", "Lesotho"):
        r = t.loc[c]
        line = next(x for x in page.splitlines() if x.startswith(f"| {c} |"))
        assert f"{r.first_usable:.0f}-{r.last_usable:.0f}, {r.usable_years:.0f} | {r.longest_series:.0f} | {r.series_25_years:.0f} |" in line
        assert f"{r.loss_median:.0f}%, {r.loss_p95:.0f}%" in line
    assert (t.pairs == 0).sum() == 24
