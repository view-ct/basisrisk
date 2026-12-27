# Earlier work, read in the original (2026-12-25)
Replaces notes/03_prior_work.md where they differ: that note was written from search summaries only. "Read" below means the relevant parts of the full text were opened, not that every page was studied. Eleven searches (nine English or mixed, two Thai), not exhaustive.

## 1. The real product: Sompo Japan and BAAC, north-east Thailand, sold since 2010
Read: E. Maki, JIRCAS proceedings 2012, https://www.jircas.go.jp/sites/default/files/publication/proceedings/2012-session-32_0.pdf ; same terms in Yoshida et al. 2019 (below).
- Index: cumulative rain. July below 100 mm: 10% of the insured loan, contract ends. Otherwise August-September below 320 mm: 15%, below 220 mm: 40%. Maki gives these figures as an example with a 10,000 baht loan; Yoshida et al. give them for Khon Kaen. Whether other provinces used other thresholds was not found.
- Farmers paid 10% of the loan in Khon Kaen. Yoshida et al. estimate return periods of 4, 5 and 30 years and an expected payment near 5.75% of the loan per year.
- Rain came from Thai Meteorological Department stations. The first trial used June-August; it was moved to July-September after talks with farmers.
- About 85% of policyholders were paid in 2012.
- Why it matters here: these terms were set by others before our data were seen, so they can be applied to all three datasets without choosing anything.

## 2. Studies on rice in the north-east
**Yoshida et al. 2019**, Engineering Journal 23(6), doi:10.4186/ej.2019.23.6.451 (read). Provincial OAE data 1981-2013, 41 rain stations, production (not loss) against 3-month rain. 8 provinces r > 0.3 with July-September rain, 9 with June-August. October-December rain is NEGATIVELY related to production in Nakhon Ratchasima, Si Saket and Surin, which they read as possible flooding in the Mun basin. No clear link in Chaiyaphum, Nakhon Phanom, Nong Khai, Ubon Ratchathani, Yasothon: the first four of these are in our held-out set.
- Differs from us: we find more loss after a DRY October. Their measure includes the planted area, which itself reacts to rain, and their window runs to December. The two are not the same test, but the difference must be reported.
- Consequence for P12: a weak held-out result was to be expected in those provinces for reasons known before we opened them. This may be mentioned as context, never as an excuse, and the pass rule does not change.

**Chantarat et al. 2013**, ERIA-DP-2013-09, https://www.eria.org/ERIA-DP-2013-09.pdf (read; also the TSRI report RDG5530013, 2014, opening pages only). National design, 1980-2011, checked against surveyed household income. Compared provincial yield, modelled yield, cumulative rain, a moving dry-spell index (10-day rain under 30 mm over the first 105 days) and an excess-rain index (4-day rain over 250 mm).
- Cumulative rain was the worst weather index in every comparison. Dry spell plus excess rain was the best: up to 25% lower consumption variance in rain-fed areas for a contract that pays about one year in three. Contracts paying less than once in five years helped very little.
- Agrees with us: total rain is weak, and loss sits on both the dry and the wet side. Differs from us: our dry-and-wet cover did not catch more loss. Our wet index, threshold and loss measure are not theirs.
- They built the terms from crop science (30 mm in 10 days), not from percentiles of the same years.

**Sinnarong et al. 2024**, doi:10.55164/ecbajournal.v17i3.274150 (abstract and opening pages). North-east panel: rainfall index lowers income risk by 6.65%, temperature index by 2.39%. Small, as here.

**Teambanjong et al. 2026**, Thai Journal of Operations Research 14(2), 81-92, https://ph02.tci-thaijo.org/index.php/TJOR/article/view/264308 (read). Nakhon Ratchasima, 1981-2023, monthly data, yield regressed on total rain and minimum temperature, thresholds at rain percentiles 10-35 and temperature percentiles 65-90, effect measured on 30 forecast years. Closest to our Korat page. It uses one weather source, yield rather than unharvested area, and does not test a second dataset.

**TDRI 2020**, RDG6230015, redesign of climate risk management for Thai rice (opening pages only). Farmers' willingness to join an index scheme: Phupuang et al. 2020 in Chiang Rai, 195 of 400 interested (abstract).

## 3. Which rainfall data fit Thai gauges
**Kaprom et al. 2025**, J. Hydrology: Regional Studies 59, 102380 (read in part). Fifteen satellite products against Thai gauges. CMORPH-BLD, CHIRPS-Preliminary, TRMM-3B42 and IMERG-Final lead nationally; the final CHIRPS v2 comes sixth by their main score. In the north-east the CHIRP family is the best product on the largest share of cells. Products are too low at rare heavy rain and too high at frequent rain.
**Torsri et al. 2022**, Water 14, 1359 (abstract). GPCC fits Thai stations better than APHRODITE and CRU.
**CHIRPS v3** adds an undercatch correction, so it is wetter than v2 and than uncorrected gauges by design (UCAR guide, search summary: https://climatedataguide.ucar.edu/climate-data/chirps-climate-hazards-infrared-precipitation-station-data-version-3).
Not found: any test of ERA5-Land, MERRA-2 (NASA POWER) or CHIRPS v3 against gauges in north-east Thailand. Not found does not mean that none exists.

## 4. Changing the rainfall data changes who is paid
United States pasture programme, "Rain check", ARER, Cambridge (read in part): in Texas 2012-2023 the decision to pay differs in 13% of cases when CHIRPS replaces CPC. A 2025 review in NHESS 25, 913 (read in part) finds satellite vegetation indices generally better than weather indices, and calls for longer series.
So "datasets disagree about who is paid" is known. Not found elsewhere: three open rainfall datasets against official unharvested rice area by Thai province over 44 years, with provinces held out.

## 5. Stations without an account: NOAA GHCN-Daily
Inventory opened 2026-12-25: https://www.ncei.noaa.gov/pub/data/ghcn/daily/ . Daily rain for Nakhon Ratchasima (TH000048431), Khon Kaen, Loei, Sakon Nakhon, Surin, and in held-out provinces Nakhon Phanom, Roi Et, Ubon Ratchathani, Udon Thani; also Mukdahan. Nominal span 1951-2025.
- Problem: in July-October 1981-2024 only about 20 of 44 years have at least 110 of 123 days reported. Almost all years have at least 60. A missing day must not be counted as dry without evidence.
- CHIRPS already uses station data, probably some of these stations, so agreement with them is not an independent test of CHIRPS.
- No station found for Nong Khai, where CHIRPS and POWER differ most.
- The Thai Meteorological Department takes requests at data-service.tmd.go.th; its fee and redistribution terms were not found. Not needed now.

## 6. What could not be opened
Two Chulalongkorn theses on rice insurance (cuir.car.chula.ac.th 123456789/82577 and /61254: titles seen in search results only), the household survey behind the ERIA study, product terms after 2012.

## สรุปภาษาไทย
- ประกันดัชนีฝนข้าวมีขายจริงในอีสานตั้งแต่ปี 2553 โดย Sompo กับ ธ.ก.ส. จ่ายเมื่อฝนเดือน ก.ค. ต่ำกว่า 100 มม. หรือฝน ส.ค.–ก.ย. ต่ำกว่า 320 หรือ 220 มม.
- งานใหญ่ของไทยในปี 2556 พบว่าฝนรวมเป็นดัชนีที่แย่ที่สุด และการดูทั้งช่วงแล้งกับฝนหนักดีที่สุด ข้อแรกตรงกับผลของเรา ข้อหลังเรายังไม่เห็น
- งานปี 2562 พบว่าที่โคราช ฝนปลายปีมากไปคู่กับผลผลิตที่ลดลง ซึ่งสวนทางกับที่เราเจอ แต่เขาวัดผลผลิต ส่วนเราวัดพื้นที่เสียหาย
- งานที่เทียบกับสถานีฝนไทยให้ตระกูล CHIRPS อยู่กลุ่มต้น ๆ ในอีสาน แต่ยังไม่พบใครเทียบ ERA5-Land หรือ NASA POWER ในอีสาน
- มีข้อมูลสถานีฝนของ NOAA ที่ไม่ต้องสมัคร แต่ขาดหายหลายวัน ใช้ได้แบบมีข้อจำกัด

## 7. Station files added (2026-12-25)
`code/fetch_stations.py` wrote data_extra/ghcn_daily/ (ten stations, 1981-2024, 111,987 reported days). Findings on quality, looked at for Nakhon Ratchasima only and without comparing with any dataset or loss:
- 85% of the days have source flag S: totals derived from hourly weather reports, which NOAA's readme says can differ much from true daily totals, rain above all. Only 15% (flag I) come from another source.
- Until 1998 nearly all July-October days are present, but the share of zero days is about 0.5; after 2005 a fifth to a third of days are missing and the share of zeros falls to 0.2-0.3. So the missing days are probably mostly dry ones, and a dry-run index computed from this record is unsafe after 1998.
- Fit for: a cautious check of season totals, or of 1981-1998. Not fit as the truth, and not for ranking datasets on dry spells.
- Citation is required (see NOAA's readme). An explicit licence statement was not found; confirm redistribution before the repository becomes public, otherwise ship only the script.
