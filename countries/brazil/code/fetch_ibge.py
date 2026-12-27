"""Fetch yearly crop areas by Brazilian state from the IBGE aggregates API.

    python countries/brazil/code/fetch_ibge.py            # fetch what is missing
    python countries/brazil/code/fetch_ibge.py --refresh  # fetch everything again

One request at a time with a pause. Every answer is checked and saved in
countries/brazil/raw/ before the next request, so an interrupted run goes on
where it stopped. If the host refuses (401, 403) the script ends at once.
No login. Only the Python standard library is used.
"""
import argparse
import gzip
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "raw"
BASE = "https://servicodados.ibge.gov.br/api/v3/agregados"
VARIABLES = {"109": "planted", "216": "harvested", "214": "production", "112": "yield"}
CROPS = {"2713": "soybean", "2711": "maize", "2692": "rice", "2702": "beans"}
# Tables with the seasons apart exist only from 2003.
SEASONS = {
    "839": {"114253": "maize_season1", "114254": "maize_season2"},
    "1002": {"117991": "beans_season1", "117992": "beans_season2", "117993": "beans_season3"},
}
BLOCKS = [(1974, 1987), (1988, 2000), (2001, 2013), (2014, 2025)]
SEASON_BLOCKS = [(2003, 2013), (2014, 2025)]
PAUSE = 1.5  # seconds between requests
TRIES = 4


def jobs():
    """All requests as (file name, table, category, first year, last year, area level)."""
    out = []
    for level in ("N3", "N1"):  # states, and the country as a check on their sum
        for code, crop in CROPS.items():
            for a, b in BLOCKS:
                out.append((f"1612_{crop}_{level}_{a}_{b}.json", "1612", code, a, b, level))
    for table, cats in SEASONS.items():
        for code, crop in cats.items():
            for a, b in SEASON_BLOCKS:
                out.append((f"{table}_{crop}_N3_{a}_{b}.json", table, code, a, b, "N3"))
    return out


def url(table, category, a, b, level):
    years = "%7C".join(str(y) for y in range(a, b + 1))
    return (f"{BASE}/{table}/periodos/{years}/variaveis/{'%7C'.join(VARIABLES)}"
            f"?localidades={level}%5Ball%5D&classificacao=81%5B{category}%5D")


def check(answer, category, a, b, level):
    """Raise ValueError unless the answer holds every variable, place and year asked for."""
    if not isinstance(answer, list) or {v["id"] for v in answer} != set(VARIABLES):
        raise ValueError("variables missing")
    want = {str(y) for y in range(a, b + 1)}
    for v in answer:
        if len(v["resultados"]) != 1:
            raise ValueError("expected one crop")
        r = v["resultados"][0]
        if list(r["classificacoes"][0]["categoria"]) != [category]:
            raise ValueError("wrong crop")
        if len(r["series"]) != (27 if level == "N3" else 1):
            raise ValueError("places missing")
        if any(set(s["serie"]) != want for s in r["series"]):
            raise ValueError("years missing")


def get(address):
    for i in range(TRIES):
        try:
            req = urllib.request.Request(address, headers={
                "User-Agent": "crop-loss-fetch/1.0", "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=90) as r:
                body = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    body = gzip.decompress(body)
            return json.loads(body)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == TRIES - 1:
                raise SystemExit(f"The host answered {e.code}. Stopped; run again later to go on.")
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            if "403" in str(e) or i == TRIES - 1:
                raise SystemExit(f"No connection ({e}). Stopped; run again later to go on.")
        time.sleep(10 * 2 ** i)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--refresh", action="store_true", help="fetch again what is already here")
    refresh = p.parse_args().refresh
    RAW.mkdir(exist_ok=True)
    todo = [j for j in jobs() if refresh or not (RAW / j[0]).exists()]
    print(f"{len(todo)} of {len(jobs())} requests to do")
    for n, (name, *spec) in enumerate(todo, 1):
        answer = get(url(*spec))
        check(answer, *spec[1:])
        part = RAW / (name + ".part")
        part.write_text(json.dumps(answer, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        os.replace(part, RAW / name)
        print(n, name, flush=True)
        if n < len(todo):
            time.sleep(PAUSE)


if __name__ == "__main__":
    main()
