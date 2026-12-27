"""Checks of countries/brazil/. No network needed."""
import csv
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

HERE = Path(__file__).resolve().parents[1] / "countries" / "brazil"
sys.path.insert(0, str(HERE / "code"))
import build_loss  # noqa: E402
import describe  # noqa: E402
import fetch_ibge  # noqa: E402

FILE = HERE / "data" / "brazil_loss.csv"
CODES = {str(c) for c in [*range(11, 18), *range(21, 30), 31, 32, 33, 35, 41, 42, 43, 50, 51, 52, 53]}


@pytest.fixture(scope="module")
def d():
    return pd.read_csv(FILE, dtype={"region_code": str})


def answer(planted, harvested, production, year="2000"):
    """A made-up answer in the shape the API gives."""
    values = {"109": planted, "216": harvested, "214": production, "112": "1"}
    return [{"id": k, "resultados": [{"classificacoes": [{"categoria": {"2713": "Soja"}}],
             "series": [{"localidade": {"id": "43", "nome": "Rio Grande do Sul"}, "serie": {year: v}}]}]}
            for k, v in values.items()]


def test_symbols():
    assert build_loss.number("-") == 0
    assert build_loss.number("0") == 0
    assert all(build_loss.number(s) is None for s in ("...", "..", "X"))
    with pytest.raises(ValueError):
        build_loss.number("?")


def test_loss():
    assert build_loss.loss_percent(200, 150) == 25
    assert build_loss.loss_percent(200, 0) == 100
    assert build_loss.loss_percent(0, 0) is None
    assert build_loss.loss_percent(None, 5) is None
    assert build_loss.loss_percent(100, 101) is None


def test_tidy_rows():
    total_loss = build_loss.tidy(answer("100", "-", "-"), "soybean")[0]
    assert total_loss["loss_percent"] == 100 and total_loss["harvested"] == 0
    early = build_loss.tidy(answer("...", "50", "70"), "soybean")[0]
    assert early["planted"] is None and early["loss_percent"] is None
    assert build_loss.tidy(answer("-", "-", "-"), "soybean") == []
    assert build_loss.tidy(answer("...", "...", "..."), "soybean") == []


def test_incomplete_answer_is_refused():
    good = answer("100", "90", "200")
    fetch_ibge.check(good, "2713", 2000, 2000, "N1")
    for bad in (good[:3], {"message": "error"}):
        with pytest.raises(ValueError):
            fetch_ibge.check(bad, "2713", 2000, 2000, "N1")
    with pytest.raises(ValueError):
        fetch_ibge.check(good, "2713", 2000, 2001, "N1")
    with pytest.raises(ValueError):
        fetch_ibge.check(good, "2711", 2000, 2000, "N1")


def test_fetch_goes_on_where_it_stopped(tmp_path, monkeypatch):
    todo = [("a.json", "1612", "2713", 2000, 2000, "N1"), ("b.json", "1612", "2713", 2000, 2000, "N1")]
    asked = []
    monkeypatch.setattr(fetch_ibge, "RAW", tmp_path)
    monkeypatch.setattr(fetch_ibge, "jobs", lambda: todo)
    monkeypatch.setattr(fetch_ibge, "get", lambda u: asked.append(u) or answer("100", "90", "200"))
    monkeypatch.setattr(sys, "argv", ["fetch_ibge.py"])
    (tmp_path / "a.json").write_text("[]")
    fetch_ibge.main()
    assert len(asked) == 1 and sorted(p.name for p in tmp_path.iterdir()) == ["a.json", "b.json"]
    assert (tmp_path / "a.json").read_text() == "[]"


def test_columns_and_keys(d):
    assert list(d.columns) == build_loss.FIELDS
    assert not d.duplicated(["region_code", "crop", "year"]).any()
    assert set(d.region_code) == CODES and set(d.crop) == set(fetch_ibge.CROPS.values())
    assert (d.country == "Brazil").all() and d.year.min() == 1974 and d.year.max() == 2025


def test_first_usable_year(d):
    assert d[d.year < 1988].planted.isna().all() and d[d.year < 1988].loss_percent.isna().all()
    late = d[d.year >= 1988]
    assert late.planted.notna().all() and late.loss_percent.notna().all()
    assert not ((late.region_code == "17") & (late.year == 1988)).any()   # Tocantins
    assert not ((late.region_code == "14") & (late.year == 1993)).any()   # Roraima


def test_areas_and_loss_agree(d):
    v = d[d.year >= 1988]
    assert (v.harvested <= v.planted).all() and v.loss_percent.between(0, 100).all()
    assert (100 * (1 - v.harvested / v.planted) - v.loss_percent).abs().max() < 1e-3


def test_early_years_do_not_just_repeat_harvested_area(d):
    v = d[d.year.between(1988, 1992) & d.crop.isin(["maize", "beans", "rice"])]
    assert (v.harvested < v.planted).mean() > 0.6


def test_values_read_by_hand_from_the_api(d):
    """Copied from the API's answer to a request made with curl, not with the fetch script."""
    v = d[(d.region_code == "43") & (d.crop == "soybean")].set_index("year")
    assert v.loc[[2005, 2012, 2022], "planted"].tolist() == [4179272, 4269247, 6387670]
    assert v.loc[[2005, 2012, 2022], "harvested"].tolist() == [3733822, 4156095, 6215638]
    assert v.loc[[2005, 2012, 2022], "loss_percent"].round(1).tolist() == [10.7, 2.7, 2.7]


@pytest.mark.parametrize("code,crop,year,values", [
    ("43", "soybean", 2012, (4269247, 4156095, 5945243)), ("29", "maize", 1993, (544137, 315901, 527729)),
    ("25", "maize", 1998, (103696, 11981, 3114)), ("22", "beans", 2025, (167695, 114854, 36477))])
def test_values_read_again_from_the_api_with_curl_on_2026_12_26(d, code, crop, year, values):
    r = d[(d.region_code == code) & (d.crop == crop) & (d.year == year)].iloc[0]
    assert (r.planted, r.harvested, r.production) == values


def test_kept_back_states(d):
    t = describe.table(d)
    states, held = describe.keep_back(t)
    assert states == ["22", "23", "24", "25", "26", "27", "28", "29", "50"]
    assert held == ["24", "27", "50"]
    lines = (HERE / "held_back.txt").read_text(encoding="utf-8").splitlines()
    assert [s for s in lines if s and not s.startswith("#")] == held
    assert t[t.signal].groupby("crop").size().to_dict() == {"beans": 6, "maize": 9}


@pytest.mark.skipif(not all((fetch_ibge.RAW / j[0]).exists() for j in fetch_ibge.jobs()),
                    reason="raw answers are not in git; run fetch_ibge.py")
def test_file_matches_raw_answers_and_national_totals():
    rows = build_loss.read("1612")
    with open(FILE, encoding="utf-8") as f:
        saved = list(csv.DictReader(f))
    assert saved == [{k: "" if v is None else str(v) for k, v in r.items()} for r in rows]
    keys = ["crop", "year"]
    cols = ["planted", "harvested", "production"]
    s = pd.DataFrame(rows).query("year >= 1988").groupby(keys)[cols].sum()
    n = pd.DataFrame(build_loss.read("1612", "N1")).query("year >= 1988").set_index(keys)[cols]
    assert (s.astype(float) - n.astype(float)).abs().max().max() == 0


def test_no_large_file_and_no_weather():
    for p in HERE.rglob("*"):
        if p.is_file():
            assert p.stat().st_size < 5_000_000
    for p in (HERE / "code").glob("*.py"):
        assert not any(w in p.read_text().lower() for w in ("chirps", "era5", "nasa power", "precip"))
