# FREEZE of the held-out test (planner review 2, 2026-12-25)
Written before any held-out loss was opened. This file fixes what will be done. It does NOT allow opening. Opening needs a later planner run that re-reads this file, writes notes/05_opening.md and approves a plan that opens the units by name. After opening, nothing here is edited; only dated notes may be added below.

What was already known when this was written: mean and maximum loss of the held-out provinces (seen when Korat was chosen), which years have a row, and rain summaries (results/heldout_rain.txt). The link between their rain and loss has not been looked at.

## 1. Units and data
Six units with constant 1981 boundaries, as in `HELDOUT` in code/units.py: Chaiyaphum; Nakhon Phanom + Mukdahan; Roi Et; Nong Khai + Bueng Kan; Udon Thani + Nong Bua Lam Phu; Ubon Ratchathani + Amnat Charoen. Child provinces are added back to the parent in all years, in rain and in planted and harvested area.
Years 1981-2024. Loss = 1 - harvested/planted. No unit or year is dropped for its value. Unknown loss stays unknown; that year is left out for that unit only.
Rain for the tests: CHIRPS v3 only. Data files as they are on main in the commit that adds this file.

## 2. Indices and settings
I2 = driest 30 days (lowest sum of 6 consecutive 5-day periods, July-October). I5 = longest run of 5-day periods under 10 mm within October. Wet years: 9 highest 30-day totals and not among the 9 lowest I2, compared with years in neither group. Statistics, seed 1, 20,000 permutations and 43 circular shifts exactly as in code/heldout_test.py after plan P07.

## 3. Primary tests: dry end of season (2 indices)
Mean Spearman over the six units, one-sided (drier = more loss), adjusted over the two indices by max-statistic. For each index:
- "confirmed": adjusted p < 0.05 under BOTH permutation and circular shifts.
- "weakly supported": adjusted p < 0.05 under permutation only.
- "not confirmed": otherwise.

## 4. Secondary test: very wet years (1 test)
One-sided, T > 0.
- "confirmed": permutation p < 0.025 AND circular p < 0.05.
- "weakly supported": permutation p < 0.025 only.
- "not confirmed": otherwise.
The circular limit is 0.05 because 44 shifts cannot give less than 0.0227.
Number of tests: 3 in total, in two families. With limits 0.05 and 0.025 the chance of at least one false "weakly supported" or better is up to about 7.5%. This is stated with the result.

## 5. Contract comparison: descriptive, no pass rule
Code code/contract_final.py after plan P06: I1 and I2; cases A to G (CHIRPS, POWER, ERA5-Land; own terms, CHIRPS terms, scaled) and case H (dry and wet cover, CHIRPS). Leave-one-year-out terms, trigger 80th and exit 95th percentile (H: 90th and 97.5th for each half), premium = mean + 0.2 sd. Damaged = 9 worst known years (main), loss above 10% (second). All cases are reported, whatever they show.

## 6. How the result will be worded
- One region, one set of years, shared rain systems: a pass means the link carries over to neighbouring provinces, not to future years or other regions.
- Power is limited. Taking all 84 sets of six of the nine training provinces, at least one index passed the permutation rule in 80 and both rules in 49. The provinces are the ones the indices were chosen on and the sets overlap, so the real chance is lower. "Not confirmed" is not "no link".
- I2 and I5 are one finding about the end of the season, also if both pass.
- Loss is never called drought loss or flood loss. A rain label is not a cause.

## 7. Opening
Once. The two scripts run in `open` mode in the same single plan. If a script stops on an error after loss was read, the planner decides; a worker does not repair and rerun. Conditions before opening: P05, P06 and P07 reviewed; the rehearsals reproduce the training numbers.
