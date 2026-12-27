# The interactive page

Open `web/dist/index.html` in a browser. It needs no server and makes no request to another host. Keep the `web/dist/data/` folder beside it.

Thai version: [README_TH.md](README_TH.md)

## How it is built
Python writes the numbers, Vite puts them into the page, and the browser draws them.

1. `code/web_data.py`, `code/web_map.py` and `code/web_country.py` read the source data and write `results/web_*`. The indices and payouts come from the same functions as the analysis (`basisrisk`, `code/panel.py`).
2. `web/page-data.ts` turns those files into what the page loads. `index.html` holds the list of provinces and the first province. Everything else becomes small script files in `dist/data/`, each loaded the first time it is needed.
3. React and shadcn/ui draw the panels, three.js draws the landscape.

| File | What it holds |
| --- | --- |
| `src/App.tsx` | Panels, buttons and the state of the page |
| `src/text.ts` | Every text, Thai and English side by side |
| `src/contract.ts` | Trigger, exit, payout and premium, the same formulas as `basisrisk/contract.py` |
| `src/scene.js` | The farm, the camera and the zoom steps |
| `src/region.js` | The surroundings and the rain map of one province |
| `src/country.tsx` | The region and country maps |
| `src/Lesson.tsx`, `src/lesson-figures.ts`, `src/lesson-text.ts` | The teaching mode: pictures, figures and texts. No figure is typed into the texts |
| `src/site.ts` | The one switch for a published page: code button and link preview, off for now |
| `src/load.ts` | Loads the files in `dist/data/` |
| `src/ramp.ts` | Colour scales for rain and loss |
| `src/components/ui/` | Interface parts in shadcn/ui style |
| `bench.html`, `src/bench/`, `vite.bench.config.ts` | The test page, `dist/bench.html`: a visitor's own yearly number against crop loss. `Bench.tsx` holds the menu, the choices and the list of pages, `Home.tsx` is the start page, `Guide.tsx` and `Result.tsx` are the test, `Example.tsx` is the example with twelve fields, `game.ts` holds the figures of that example, `charts.tsx` draws the charts and `text.ts` holds every text, `code/web_bench_page.py` writes the data it carries. The calculation is a copy of `python -m basisrisk test` in TypeScript. `read.ts` reads a file, `score.ts` works out the score and its cautions, `worker.ts` runs the random part beside the page, `words.ts` holds the sentences. The Python package is the reference |
| `src/land/`, `vite.land.config.ts` | The 3D land of the test page, built into `dist/land.js`: the film of four shots on the start page and the twelve fields of the example. The page loads that file after its own still picture, `src/land/still.webp`, and works without it. `blurred.webp` lies behind the glass |
| `field.html`, `src/field/` | The idea in one minute, `dist/field.html`: one field that belongs to no country, through the 44 made-up years of the test page's example. `story.ts` takes the figures from the calculation of the test page and holds the texts, `scene.js` draws the field, `Field.tsx` the panels. Without 3D the same years are told as a row |
| `notices.ts` | Writes `dist/THIRD_PARTY_NOTICES.txt` during the build: the packages inside the three pages and their licence texts |
| `src/engine.js` | What the farm and the field share: sky, plants that sway, broad trees |
| `shorter-shaders.ts` | Makes three.js smaller during the build |
| `../tests/test_web.py`, `src/contract.test.ts` | Tests that recompute the numbers on the page |

The landscape is invented. The numbers are for whole provinces, and the payout terms were set on the same 44 years that the page shows.

## Set up once
From the root of the repository:

    pip install -r requirements.txt
    pip install -e .
    cd web
    npm ci
    cd ..

## Rebuild and check
From the root of the repository. On Windows PowerShell, set the path with `$env:PYTHONPATH='code'` first and leave out `PYTHONPATH=code`.

    PYTHONPATH=code python code/web_data.py
    PYTHONPATH=code python code/web_map.py
    PYTHONPATH=code python code/web_country.py
    cd web
    npx tsc -p .
    npm run build
    node --test src/contract.test.ts src/bench/bench.test.ts
    cd ..
    python -m pytest -q

The second test file compares `src/bench/` with `results/web_bench_cases.json`. After a change in the Python package, write that file again with `python code/web_bench_cases.py` (about a minute and a half).

Run the build before pytest, because the tests read the built page. `npm run dev` in `web/` shows changes while you work.

## Add a province
1. Add it to `EXTRA` in `code/web_data.py`: the Thai name as in the rice table, then the English name as in the boundary file. For example `EXTRA={'เพชรบูรณ์':'Phetchabun'}`.
2. Run everything under "Rebuild and check".

This is for your own copy. In this repository `EXTRA` stays empty until the test for the whole country is fixed: looking at a province's loss uses that province up as an unseen test.

These tests must pass: `test_only_korat_and_the_training_provinces`, and `test_page_numbers`, `test_map_cells_average_to_the_province_rain` and `test_map_periods_match_the_rain_files` for the new province.

Limits:
- The rain files cover north-east Thailand and a strip to its west (longitude 100.5 to 106, latitude 14 to 18.6). The scripts stop with an error for a province outside that window.
- The province needs planted and harvested area for every year from 1981 to 2024. A province that was split in this period has a break in its record: read `code/units.py` first.
- The held-out provinces, Chaiyaphum, Nakhon Phanom, Roi Et, Nong Khai, Udon Thani and Ubon Ratchathani, must not be added. The tests refuse them.

## Add a rainfall dataset
First write the loader and its own test as described in [CONTRIBUTING.md](../CONTRIBUTING.md). Then choose a short key, here `demo`, and use it in all of these places:

1. `code/web_data.py`: add `'demo':demo_rain` to `RAIN`.
2. `code/web_map.py`: add `demo=(rain, west edge, north edge, dx, dy)` to what `sources()` returns. Rain has the shape (year, 24 periods, latitude, longitude), north first.
3. `web/src/env.d.ts`: add `'demo'` to the type `Ds`.
4. `web/src/App.tsx`: add `demo: 'Name on the card'` to `NAME`.
5. `web/src/text.ts`, in both languages: the source and licence in `credit`, how the rain is measured in `info.gauge`, and the word "three" in `differ`, `same` and `info.gauge`.
6. `tests/test_web.py`: add the loader to `source` and a plain reading of the rain files to `grids`, so that the numbers are checked by a second route.
7. Run everything under "Rebuild and check".

These tests must pass: `test_page_numbers`, `test_files_beside_the_page_hold_exactly_the_results` and `test_map_periods_match_the_rain_files`. From the fourth dataset on, the cards scroll sideways.

## When the page gets an address
In `src/site.ts`, replace `null` with the address of the page and of the repository, then build again. That shows the "Code on GitHub" button, adds the tags for link previews and copies `share.jpg` beside `index.html`. Until then all three are off.

## Keep it small
A test stops `index.html` from growing beyond 1.7 MB. Put data that is not needed at first into `dist/data/` through `page-data.ts`.
