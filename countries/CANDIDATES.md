# Candidate countries (task C2, read on 2026-12-26)
What is needed: planted AND harvested area, by region and crop, 25 years or more, terms that allow passing the data on. **Choice for C3: Sudan.**

สรุปภาษาไทย: ประเทศที่ใช้ได้และเปิดอ่านได้จริงตอนนี้คือซูดาน มีทั้งพื้นที่ปลูกและพื้นที่เก็บเกี่ยวรายรัฐตั้งแต่ปี 1990 ส่วนปี 1975-1989 ใช้ไม่ได้ เพราะตัวเลขเก็บเกี่ยวเป็นตัวเลขเดียวกับพื้นที่ปลูกทุกแถว แซมเบีย แองโกลา และเลโซโทมีข้อมูลสั้นเกินไป อาร์เจนตินาน่าสนใจ แต่ระบบเครือข่ายไม่ให้เปิดเว็บของกระทรวงเกษตรอาร์เจนตินา

## Opened and measured
One source: HarvestStat Africa, https://github.com/HarvestStat/HarvestStat-Africa, commit c80b451 of 2026-09-30, release v1.2. The files used are the raw ones, `data/crop_raw_data/`, collected by FEWS NET from national offices. The finished file in `public/` has a single `area` column and cannot give a loss.

Terms as read there: "The data in this repository is available for free and unrestricted use. Users are encouraged to cite" (README); LICENSE is MIT; each raw row has a field `data_usage_policy`, "Public" or "FEWS NET Only". Only Public rows are counted here. The terms of FEWS NET itself could not be read (host blocked).

| Country | Crops | Level | Usable years | Longest series | Series with 25+ years | Loss: median, 95th percentile | Verdict |
|---|---|---|---|---|---|---|---|
| Sudan | sorghum, millet, sesame, groundnut, wheat, cotton, sunflower | state, irrigation scheme | 1990-2023, 33 | 32 | 62 | 16%, 55% | take |
| Zambia | maize, sorghum, beans and more | district | 2002-2017, 16 | 16 | 0 | 3%, 66% | too short |
| Angola | maize, beans, cassava and more | province | 2001-2017, 15 | 14 | 0 | 3%, 46% | too short; harvested above planted in 5% |
| Lesotho | maize, sorghum, wheat, beans | district and zone | 2019-2023, 5 | 4 | 0 | 4%, 69% | too short |

A series is one region, crop, season and farming system. Kenya has 11 pairs, all with nothing harvested, and Ghana 67, nearly all equal: nothing to use. The other 24 countries in the raw files give one area only, never both for the same crop and year. Full table: `countries/survey/harveststat_survey.csv`, made by `harveststat_survey.py` beside it. Somalia's file has another layout and was not measured.

**Copied years.** Sudan starts in 1975 on paper, but in 1975-1989 and again in 2020 every harvested area equals the planted area exactly. That is one number entered twice, not fifteen years without loss. These years must not be used. Any other country needs the same check.

## Not opened: nothing below is checked
The hosts are blocked here (list in LOG.md). The descriptions come from the data cards in https://github.com/WUR-AI/AgML-CY-Bench (`data_preparation/crop_statistics_*/README.md`), not from the sources.

| Country | Source | What the card says | Worth another look? |
|---|---|---|---|
| Argentina | https://datosestimaciones.magyp.gob.ar/ | planted and harvested area by department, 1969-2022; licence "No information given" | Yes, the best of these. Terms must be read first. |
| India | http://data.icrisat.org/dld/ | area, production, yield by district, 1990-2017, CC BY 4.0 | No: one area, so no loss of this kind |
| Australia | https://www.agriculture.gov.au/abares/data/farm-data-portal | harvested area, production, yield of wheat by region, 1990-2022, CC BY 4.0 | No: no planted area |
| Mexico | https://www.inegi.org.mx/ | planted and harvested area of maize, but only 2014, 2017, 2019 and 2022 | Not this source |

HarvestStat Asia: a search found a mention at FEWS NET, and no public file. Not looked at further.
