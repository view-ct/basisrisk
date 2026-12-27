# Brazil: yearly crop loss by state

Share of the planted area that was not harvested, for soybean, maize, rice and beans in the 27 Brazilian states, 1988 to 2025. [ฉบับภาษาไทย](README_TH.md)

- **There is enough loss to test an index only for maize (9 states) and beans (6 states)**, almost all in the Northeast.
- **Soybean and rice have too little.** Soybean in Rio Grande do Sul has one year above 10% in 38.
- **Area loss misses fields that were harvested with a poor yield.** This is a serious gap in the South.
- No weather has been downloaded or compared with this loss. Keep it that way until a test is fixed in writing.

## The file
`data/brazil_loss.csv`: `country, region_code, region, crop, year, planted, harvested, production, loss_percent`. Areas are in hectares, production in tonnes, `region_code` is the IBGE state code.

    loss_percent = 100 * (1 - harvested / planted)

Loss has every cause: drought, flood, frost, hail, pests, disease, and fields left for economic reasons. Never call it drought loss.

    python countries/brazil/code/fetch_ibge.py            # 42 requests, one at a time; goes on where it stopped
    python countries/brazil/code/build_loss.py            # makes the files
    python countries/brazil/code/describe.py              # every number on this page
    python countries/brazil/code/describe.py --recheck    # three values against the live API
    python -m pytest -q tests/test_country_brazil.py

To hold a yearly index of your own against it (from the root of the repository; the index here is made up, so its result means nothing):

    python -m basisrisk test examples/my_index.csv --bad low --loss countries/brazil/data/brazil_loss.csv --region Bahia --crop maize --tries 1

`--region` takes the name or the IBGE code. The states in `held_back.txt` are refused.

## Source and terms (looked up 2026-12-25)
IBGE, Produção Agrícola Municipal (PAM), [table 1612](https://sidra.ibge.gov.br/tabela/1612), through the [aggregates API](https://servicodados.ibge.gov.br/api/docs/agregados?versao=3). No login. Suggested citation: *IBGE, Produção Agrícola Municipal, table 1612, accessed 2026-12-25; loss calculated here.*

| Page | What it says |
|---|---|
| [Brazilian open-data portal, entry for PAM](https://dados.gov.br/dados/conjuntos-dados/pa-producao-agricola-municipal) | Names table 1612, IBGE as the responsible body, and "Licença: Other (Public Domain)". Entry last changed 2020-11-11. |
| [IBGE open-data plan 2024-2025](https://www.ibge.gov.br/np_download/novoportal/documentos_institucionais/Plano_de_Dados_Abertos_IBGE_2024_2025.pdf) | Lists PAM among the most used tables. Defines an open licence as one that lets anyone use, reuse and redistribute, at most with credit and the same licence. Does not name the licence of any table. |
| [IBGE terms of use](https://www.ibge.gov.br/acesso-informacao/acoes-e-programas/politica-de-privacidade.html), [news agency licence page](https://agenciadenoticias.ibge.gov.br/agencia-sala-de-imprensa/2080-agencia-de-noticias/an-artigos-diversos/9277-licenca.html), API documentation | **Not read.** The site refuses automated readers. |
| [Decree 8.777/2016](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2016/decreto/d8777.htm) (federal open-data policy) | **Not read.** The site did not answer. |

The table 1612 file is included because of the portal entry. It is a short label, not a licence text. **Before anything is made public, a person should open IBGE's terms page in a browser and check that it does not say otherwise.** The portal entry does not name tables 839 and 1002 (maize and beans by season), so the script fetches them but their data are not in git. Nor are the raw answers.

## What was checked
- **Figures against the source.** On 2026-12-26 four state-years were read from the IBGE API with curl, not with the script here: planted, harvested and production all equal the file. Soybean, Rio Grande do Sul, 2012 (4,269,247 ha planted, 4,156,095 harvested); maize, Bahia, 1993 (544,137 and 315,901); maize, Paraíba, 1998 (103,696 and 11,981); beans, Piauí, 2025 (167,695 and 114,854).
- **The whole table again.** On the same day all 42 answers were fetched anew and the table rebuilt: the file is the same byte for byte.
- **First usable year: 1988.** Planted area is `...` (not available) in every state from 1974 to 1987. IBGE's [1988 volume](https://biblioteca.ibge.gov.br/visualizacao/periodicos/66/pam_1988_v15_t4_br.pdf) says it was first asked for that year. Tocantins starts in 1989, and Roraima has no 1993.
- **Early years do not just repeat the harvested area.** Harvested equals planted in 22% (beans), 23% (maize) and 25% (rice) of state-years in 1988-1992, no more than later. For soybean it is 51%, and 57 to 66% later, so its zeros are frequent throughout.
- **Symbols**, as explained on the table's page: `-` is a true zero, `...` not available, `..` not applicable, `X` withheld. Only the first two occur. A crop planted with `-` harvested is a 100% loss (once: 100 ha of soybean, Rio Grande do Norte, 2023). A crop with `-` for both was not grown and has no row.
- **Harvested is never above planted** in the yearly table. In the season tables it is once, by 1 ha (beans, Distrito Federal, 2009); that loss is left empty.
- **States add up** to the national figure exactly, for all crops and years since 1988.
- **Maize and beans with several seasons:** the yearly figure is the sum of the seasons, so land sown twice counts twice, and a bad second season is diluted by the first. This was checked from 2003, when the season tables begin: 1,226 of 1,238 sums agree exactly. The one large gap is beans in Mato Grosso in 2009 (103,369 ha); São Paulo has no season data for 2009 and 2010.
- **Year** is the calendar year of harvest. Soybean sown in late 2004 and cut in 2005 counts as 2005. Rain must later be matched to that season, not to the calendar year.
- **How it is collected:** IBGE agents fill in one form per municipality from contacts with technicians, large farmers and their own knowledge ([methods report, 2002](https://biblioteca.ibge.gov.br/visualizacao/livros/liv1265.pdf)). These are estimates, not measurements. In mixed fields the full area counts for each crop.

## How often and how large
Whole country, 38 years, percent of planted area:

| Crop | Mean | Median | Worst year |
|---|---|---|---|
| Beans | 6.9 | 5.9 | 17.3 (1993) |
| Maize | 3.3 | 2.8 | 7.8 (1993) |
| Rice | 1.6 | 1.1 | 5.1 (1990) |
| Soybean | 0.3 | 0.2 | 2.0 (2005) |

"Enough signal" here means a median planted area of at least 50,000 ha, at least 35 years, and at least 5 years with loss of 10% or more. These limits were chosen for this page after a first look at the loss, and other limits give other lists.

| State | Maize: mean, worst | Years ≥ 10% | Beans: mean, worst | Years ≥ 10% |
|---|---|---|---|---|
| Pernambuco | 33.6, 89.0 (1993) | 32 | 25.8, 76.4 (2012) | 32 |
| Alagoas | 27.9, 74.5 (2012) | 26 | 23.0, 67.7 (2016) | 23 |
| Rio Grande do Norte | 27.6, 79.7 (1998) | 23 | 24.4, 73.0 (2012) | 23 |
| Sergipe | 16.8, 76.9 (2018) | 16 | area too small | |
| Paraíba | 16.7, 88.4 (1998) | 16 | 15.2, 82.2 (1998) | 17 |
| Bahia | 14.0, 41.9 (1993) | 24 | 11.9, 34.5 (2012) | 20 |
| Ceará | 5.6, 70.8 (1993) | 5 | too few bad years (4) | |
| Piauí | 5.1, 29.1 (2013) | 6 | 5.4, 31.5 (2025) | 6 |
| Mato Grosso do Sul | 3.8, 23.2 (2000) | 5 | area too small | |

**Too little signal**
- **Soybean, every state.** The large producers almost never lose area: Mato Grosso at most 1.6%, Paraná 0.5%, Goiás 2.9%. High percentages elsewhere come from tiny areas.
- **Rice, every state.** Rio Grande do Sul, by far the largest, has a worst year of 5.2% (2024). States with large losses (Paraíba, Rio Grande do Norte) plant only a few thousand hectares.
- **Maize and beans in the South, Southeast and most of the Centre-West.** Rio Grande do Sul maize just misses the limit with 4 years.
- **Ceará, Piauí and Mato Grosso do Sul** pass with only 5 or 6 bad years, so a test on one of them alone would say little.

**What area loss misses.** Rio Grande do Sul soybean lost 0.5% of its area in 1991, but the yield was 712 kg/ha against about 1,760 in the years around it. In 2023 area loss was 0.0% with a yield about 30% below usual. Over all crops and states above 50,000 ha, the yield was at least 30% below the surrounding years 166 times; in 79 of them area loss was under 5% (soybean: 26 of 27). An index judged on this file alone would be marked wrong for paying in those years.

In Alagoas and Rio Grande do Norte, average maize loss rose from about 16-17% (1988-1999) to 40-44% (2013-2025). Any trending index will look related to it, so a later test must deal with trends.

## States kept back
**Rule:** take the states with enough signal in any crop, sort them by IBGE code, and keep back every third one. This gives **Rio Grande do Norte (24), Alagoas (27) and Mato Grosso do Sul (50)**, for all crops. Piauí, Ceará, Paraíba, Pernambuco, Sergipe and Bahia stay open for choosing an index.

The rule uses area and loss, never weather. **Accepted by the project on 2026-12-26** (`held_back.txt`). It is an agreement, not a lock: the figures are in the table. Its limits:
- The loss of these three states has been seen, on this page. What is unseen is its link with weather.
- They share their years, and probably many of their droughts, with the open states. The mean rank correlation of loss between pairs of states is 0.14 for maize and 0.32 for beans. They are not three fresh, independent tests.
- Rio Grande do Norte and Alagoas border open states. Mato Grosso do Sul is far away but has only 5 bad years.
- A cleaner choice is to fix an index completely on Thailand and use all nine states once, with nothing chosen here.

State figures say nothing about a single farm.
