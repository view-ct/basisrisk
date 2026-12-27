# Open rainfall data as a drought index for Thai rice

26 December 2026. No index tried is shown to beat no insurance.

## Question

If different open rainfall datasets are used as the index for drought insurance on Thai in-season rice, how much do the price and the wrong payouts differ, judged against the official harvested-area loss?

## Data

- Rice planted and harvested area by province, 1981-2024: Office of Agricultural Economics, Thailand, https://catalog.oae.go.th/dataset/wet_rice_product (CC BY-NC, non-commercial use only). Loss means 1 - harvested/planted. One value is negative and was kept (Chaiyaphum 1988, -3.2%).
- Rainfall: CHIRPS v3, Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P. This is the primary dataset.
- Second rainfall dataset: NASA POWER daily corrected precipitation (MERRA-2). The data was obtained from the National Aeronautics and Space Administration (NASA) Langley Research Center (LaRC) Prediction of Worldwide Energy Resource (POWER) Project funded through the NASA Earth Science/Applied Science Program.
- Third rainfall dataset, used only in the contract comparison: ERA5-Land, Muñoz Sabater, J. (2019), Copernicus Climate Change Service Climate Data Store, doi:10.24381/cds.e2161bac, CC BY 4.0. Contains modified Copernicus Climate Change Service information; summed to 5-day totals and cut to north-east Thailand here.
- Boundaries: geoBoundaries THA ADM1, from OpenStreetMap contributors (ODbL 1.0).

## Method

Rain is averaged over each province by area and summed in 5-day periods from July to October. This window was fixed before any result, to cover growth and flowering after planting. It is a choice, not a finding. In Nakhon Ratchasima about 44% of the planting in 1992-2024, and about 74% in the last ten years, was done in May and June, so a failed start of the season is not seen. Nine training provinces in north-east Thailand are used: Loei, Sakon Nakhon, Yasothon, Si Sa Ket, Surin, Buri Ram, Maha Sarakham, Kalasin and Khon Kaen. Nakhon Ratchasima (Korat) was used first, to form the hypothesis.

**Indices.** All are oriented so that a lower value means drier; a negative correlation with loss therefore means that drier goes with more loss.

- I1: total rain, July-October.
- I2: rain in the driest 30 days.
- I3: longest run of 5-day periods under 10 mm, July-October (negated).
- I4: total rain, September-October.
- I5: longest run of 5-day periods under 10 mm within October (negated).

**Whole-year permutation.** The statistic is the mean Spearman correlation over provinces. Whole years are shuffled 20,000 times, in the same order for all provinces. The test is one-sided and adjusted over the indices tried. The pass rule was an adjusted p below 0.05. A second check shifts the years in a circle, which keeps their order.

**Very wet years.** In each province the 9 years with the highest 30-day total are called wet and the 9 with the lowest I2 dry. T is the mean loss rank of years that are wet only minus that of years that are neither, averaged over provinces.

**Contract terms.** Payment starts at the 80th percentile of dryness and is full at the 95th, linear between. The premium is the mean payout plus 0.2 standard deviations; the 0.2 is an assumption. In the contract results below, each year is paid with terms set from the other 43 years.

**Damaged years.** In each province, the 9 years with the largest loss.

## Results on the training provinces

**Korat.** The longest dry run had a rank correlation of 0.42 with loss (longer run, more loss), adjusted p 0.007. Korat was used to form the hypothesis, so this is not evidence for it.

**Nine provinces, CHIRPS, five indices.** I2 -0.20 (adjusted p 0.026) and I5 -0.21 (adjusted p 0.018) pass. I3 fails (adjusted p 0.055). Total rain has a correlation of -0.04. With circular shifts the adjusted p are 0.14 and 0.09, so neither passes. I2 and I5 are one finding, not two. September-October rain (I4) also fails (-0.08, adjusted p 0.39).

**Nine provinces, NASA POWER, same five indices.** This was a second test with a stricter limit of 0.025. Only I2 passes (-0.22, adjusted p 0.011); I5 does not (-0.18, adjusted p 0.049). With circular shifts the answer for I2 hangs on a single shift: adjusted p 0.023, the smallest possible value, with rain taken at cell centres (results/train_power_review.txt), but 0.045 with the area weights used here, which is above the limit. I5 fails both ways. This is not counted as a pass.

![Spearman correlation with loss by province](results/fig1_rho.png)

**Very wet years.** T = +6.2 ranks, p 0.002 by permutation and 0.023 by circular shifts (the smallest possible is 0.0227). Mean loss was 7.5% against 5.3%, wet only against neither. Of the 81 worst province-years, 31 are in neither group.

![Mean loss by rain group](results/fig2_groups.png)

**Contracts, CHIRPS against POWER.** Pooled over the nine provinces (396 province-years), with 81 damaged province-years. "Chance" is the number of hits expected if the same number of payments fell on years at random.

| Index | Case | Terms | Paid | Hits | Chance |
|---|---|---|---|---|---|
| I1 | A | CHIRPS, own terms | 85 | 29 | 17.4 |
| I1 | B | POWER, own terms | 83 | 31 | 17.0 |
| I1 | C | POWER, CHIRPS terms | 180 | 49 | 36.8 |
| I1 | D | POWER scaled, CHIRPS terms | 90 | 31 | 18.4 |
| I2 | A | CHIRPS, own terms | 83 | 33 | 17.0 |
| I2 | B | POWER, own terms | 82 | 33 | 16.8 |
| I2 | C | POWER, CHIRPS terms | 97 | 33 | 19.8 |
| I2 | D | POWER scaled, CHIRPS terms | 84 | 31 | 17.2 |

"Scaled" means POWER rain multiplied to the CHIRPS mean July-October total of the other years.

Premium minus that of case A, as a share of the sum insured: median (range) over the nine provinces.

| Index | B - A | C - A | D - A |
|---|---|---|---|
| I1 | +0.002 (-0.053 to +0.018) | +0.146 (-0.030 to +0.501) | +0.013 (-0.050 to +0.069) |
| I2 | +0.010 (-0.047 to +0.024) | +0.044 (-0.102 to +0.134) | +0.028 (-0.129 to +0.094) |

![Premium difference from case A](results/fig3_premium.png)

## What the results do not show

- Loss includes flood, pests and disease. It is not a measure of damage from dry weather alone. A field harvested with a poor yield counts as no loss.
- The data are at province level only. They say nothing about field-level basis risk.
- No dataset is shown to be better than another.
- Terms set from each dataset's own percentiles make prices alike by construction.
- All provinces share the same years.
- Nothing here speaks for other regions or future years.

## Held-out provinces

Six units with constant 1981 boundaries, opened once. Units, indices, settings and pass rules were committed before (notes/05_freeze.md). Their mean and largest loss had been seen earlier, when Korat was chosen; the link with rain had not. 3 tests in two families; the chance of at least one false "weakly supported" or better is up to about 7.5%.

| Test | Statistic | Permutation p | Circular p | Verdict |
|---|---|---|---|---|
| I2 | mean rho -0.190 | 0.0246 | 0.0682 | weakly supported |
| I5 | mean rho -0.122 | 0.1313 | 0.1818 | not confirmed |
| Very wet years | T +4.741 | 0.0341 | 0.0455 | not confirmed |

For I2 and I5 both p-values are adjusted over the two indices.

The link between a dry end of season and more loss was not confirmed for both indices. With six units that share their years a real link of this size can be missed, so this is not evidence that there is none. I2 alone was weakly supported.

More loss in very wet years was not confirmed; that is not evidence that there is no link.

Before the opening, but after the freeze, a published study was read that found no clear link between rain and rice production in four of these provinces (Chaiyaphum, Nakhon Phanom, Nong Khai and Ubon Ratchathani; Yoshida et al. 2019). It changed nothing in the test.

The provinces share region, years and rain systems with the training provinces.

Descriptive, no pass rule. Contracts as above, with damaged years the 9 worst known years.

| Index | Case | Terms | Paid | Hits | Chance | Money share | Mean premium |
|---|---|---|---|---|---|---|---|
| I1 | A | CHIRPS, own terms | 59 | 16 | 12.1 | 0.252 | 0.1818 |
| I1 | B | POWER, own terms | 57 | 13 | 11.7 | 0.254 | 0.1877 |
| I1 | C | POWER, CHIRPS terms | 159 | 35 | 32.5 | 0.241 | 0.5416 |
| I1 | D | POWER scaled, CHIRPS terms | 71 | 17 | 14.5 | 0.260 | 0.2432 |
| I1 | E | ERA5-Land, own terms | 55 | 12 | 11.2 | 0.229 | 0.1863 |
| I1 | F | ERA5-Land, CHIRPS terms | 80 | 16 | 16.4 | 0.184 | 0.2473 |
| I1 | G | ERA5-Land scaled, CHIRPS terms | 49 | 9 | 10.0 | 0.184 | 0.1490 |
| I2 | A | CHIRPS, own terms | 59 | 13 | 12.1 | 0.265 | 0.2076 |
| I2 | B | POWER, own terms | 54 | 12 | 11.0 | 0.269 | 0.2160 |
| I2 | C | POWER, CHIRPS terms | 58 | 12 | 11.9 | 0.271 | 0.1993 |
| I2 | D | POWER scaled, CHIRPS terms | 46 | 12 | 9.4 | 0.333 | 0.1589 |
| I2 | E | ERA5-Land, own terms | 57 | 13 | 11.7 | 0.224 | 0.2061 |
| I2 | F | ERA5-Land, CHIRPS terms | 37 | 10 | 7.6 | 0.252 | 0.1267 |
| I2 | G | ERA5-Land scaled, CHIRPS terms | 37 | 9 | 7.6 | 0.266 | 0.1246 |
| I2 | H | CHIRPS, dry-and-wet cover | 56 | 13 | 11.5 | 0.254 | 0.2069 |

This paragraph was written after the opening. With each dataset's own terms the contracts caught hardly more of the worst years than payments placed at random would: for I2 13, 12 and 13 hits against 12.1, 11.0 and 11.7 by chance (CHIRPS, POWER, ERA5-Land), for I1 16, 13 and 12 against 12.1, 11.7 and 11.2. On the training provinces I2 with CHIRPS had 33 against 17.0. The indices were chosen on the training provinces, which makes results there look better. The order of the datasets by hits is not the same as there either. A weak link in ranks is therefore not evidence that such a contract would be useful to a farmer.

- I1, hits minus those of A (95% interval): B -3 (-11 to +4); C +19 (+9 to +30); D +1 (-6 to +8); E -4 (-12 to +3); F +0 (-7 to +8); G -7 (-15 to +0).
- I2, hits minus those of A (95% interval): B -1 (-4 to +2); C -1 (-4 to +2); D -1 (-4 to +2); E +0 (-3 to +3); F -3 (-7 to +0); G -4 (-8 to -1); H +0 (-6 to +6).

## Contracts with three datasets

Training provinces only. The comparison is descriptive: 2 indices x 7 cases + 1 dry-and-wet case, 2 damage definitions. Single differences must not be picked out. Each year is paid with terms, and scale factors, set from the other 43 years.

| Index | Case | Terms | Paid | Hits | Chance | Money share | Mean premium |
|---|---|---|---|---|---|---|---|
| I1 | A | CHIRPS, own terms | 85 | 29 | 17.4 | 0.420 | 0.1932 |
| I1 | E | ERA5-Land, own terms | 84 | 23 | 17.2 | 0.312 | 0.1966 |
| I1 | F | ERA5-Land, CHIRPS terms | 152 | 41 | 31.1 | 0.306 | 0.3106 |
| I1 | G | ERA5-Land scaled, CHIRPS terms | 84 | 25 | 17.2 | 0.354 | 0.1681 |
| I2 | A | CHIRPS, own terms | 83 | 33 | 17.0 | 0.420 | 0.1948 |
| I2 | E | ERA5-Land, own terms | 88 | 28 | 18.0 | 0.396 | 0.1906 |
| I2 | F | ERA5-Land, CHIRPS terms | 67 | 22 | 13.7 | 0.431 | 0.1335 |
| I2 | G | ERA5-Land scaled, CHIRPS terms | 53 | 22 | 10.8 | 0.445 | 0.1103 |
| I2 | H | CHIRPS, dry-and-wet cover | 83 | 31 | 17.0 | 0.443 | 0.1951 |

Money share is the part of all payouts that fell in the 9 worst years.

- With its own terms ERA5-Land had fewer hits than CHIRPS (I1 -6, -18 to +4, I2 -5, -12 to +1). Both intervals include zero, so no dataset is shown to be better.
- With CHIRPS terms on ERA5-Land rain, I2 had 11 fewer hits than CHIRPS, scaled or not (both -22 to -3), because it paid less often (67 and 53 times against 83). For I1 the unscaled rain had 12 more hits (+3 to +22), because it paid far more often (152 against 85). These differences follow the number of payments and do not rank the datasets.
- The datasets often pay in different years. For I2 with own terms, CHIRPS and ERA5-Land both paid in 60 province-years, only CHIRPS in 23 and only ERA5-Land in 28.
- Using CHIRPS terms on ERA5-Land rain changed the mean premium from 0.193 to 0.311 for I1 and from 0.195 to 0.134 for I2. Scaling the rain to the CHIRPS mean brought I1 closer (0.168) but not I2 (0.110).
- The dry-and-wet cover had the same mean premium as the dry cover (0.195 each) and is not shown to catch more loss: hits -2, -17 to +12, money share +0.022, -0.078 to +0.146. By province the premium difference ran from -0.044 to +0.049. The idea came from the very-wet-year result on these same provinces.
- With damage defined as loss above 10%, the hit differences named here keep their sign, and the same intervals include or exclude zero.

## Terms set by others

The terms above were set from our own data. As a check with terms fixed by others, the example published for insurance sold in Khon Kaen was applied to the three datasets: July rain below 100 mm pays 10% of the loan; otherwise August-September rain below 220 mm pays 40% and below 320 mm pays 15%. Nothing was tuned. Descriptive, no test.

| Khon Kaen, 44 years | Years paid | Mean payment | Hits | Chance |
|---|---|---|---|---|
| CHIRPS | 5 | 1.5% (0.3 to 2.8) | 1 | 1.0 |
| NASA POWER | 6 | 1.7% (0.6 to 3.1) | 2 | 1.2 |
| ERA5-Land | 7 | 2.0% (0.8 to 3.5) | 1 | 1.4 |

In 8 of 44 years the three datasets do not give the same payment, so the choice of dataset matters also when nobody fits the terms to it. The published estimate for Khon Kaen is a mean payment of about 5.75% a year (Yoshida et al. 2019). Ours is lower with every dataset. The terms were made for rain measured at stations, and an average over a whole province has fewer very dry months than a single station, so this does not show that the published estimate or the price was wrong. The 40% payment was never reached. With so few payments the hits say nothing about which dataset is better.

Applied to the nine training provinces, for which these terms were not documented, all three datasets paid in 5 province-years, exactly two in 7 and exactly one in 24.

## Prior work

Searched on 25 December 2026, 16 searches, not complete. What was read of each source is in notes/07_literature.md.

**A real product.** Sompo Japan and BAAC have sold rainfall insurance for rice in the north-east since 2010. The example published for Khon Kaen pays on low rain in July or in August-September (Maki 2012: https://www.jircas.go.jp/sites/default/files/publication/proceedings/2012-session-32_0.pdf).

**Where earlier results agree with ours.** Chantarat et al. 2013 (https://www.eria.org/ERIA-DP-2013-09.pdf) found total rain the weakest weather index for Thai rice. Here total rain has almost no rank correlation with loss, but its contract caught about as many worst years as I2; neither is shown to be better.

**Where they differ.**

- The same study found a dry-spell index combined with an excess-rain index best. Our dry-and-wet cover is not shown to catch more loss. Their indices, thresholds and outcome are not ours.
- Yoshida et al. 2019 (https://doi.org/10.4186/ej.2019.23.6.451) found that more rain in October-December went with lower production in Nakhon Ratchasima, Si Saket and Surin. We find more loss after a dry October. They used production and a longer window, so the tests are not the same, but the difference is not explained.

**Not new here.** That a change of rainfall data changes who is paid is known, for example from the United States: https://www.cambridge.org/core/journals/agricultural-and-resource-economics-review/article/rain-check-how-data-details-influence-payout-determinations-in-a-us-rainfall-index-insurance-program/7AB7CE27D0C28E2671FBCAF452AC833E . Rainfall and temperature insurance for rice in Nakhon Ratchasima was studied by Teambanjong et al. 2026: https://ph02.tci-thaijo.org/index.php/TJOR/article/view/264308 . Open pricing tools exist, for example https://oasislmf.github.io/RiskExplorer .

Not found (which does not mean it does not exist): a comparison of several open rainfall datasets against official unharvested rice area by Thai province.

## Checks

This work has not been checked by an independent expert.
