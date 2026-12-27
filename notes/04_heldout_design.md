# Held-out test: design, NOT yet frozen (planner, 2026-12-25)
Written before any held-out loss was opened. The freeze will be notes/05_freeze.md, written after P01 and P02 are reviewed. Opening is approved in a later planner run than the freeze. A worker must not create that file.

- Units: six, with constant 1981 boundaries (table in plan P01). Nakhon Phanom also needs this: Mukdahan was split from it in 1982, which the earlier task list had missed.
- Confirmatory test: CHIRPS, I2 (driest 30 days) and I5 (October dry run), mean Spearman over the six units, one-sided, whole-year permutation, max-statistic over the two indices.
- Wording fixed in advance: "confirmed" for an index only if adjusted p < 0.05 under BOTH whole-year permutation and circular shifts; "weakly supported" if only under permutation; otherwise "not confirmed".
- Why both: in the training data I2 and I5 have lag-one autocorrelation of 0.28 and 0.39 and loss 0.15 (nine-province means of standardised ranks). The null spread of mean rho is 0.081 under permutation but 0.089 and 0.096 under circular shifts, so permutation alone is somewhat too generous.
- Power is limited. Units share years, so six of them add little beyond one region. With a true effect of about 0.2 and a null spread of 0.08 to 0.10, a miss is quite possible. "Not confirmed" will not be reported as "no link".
- Not a second area of evidence: same region, same years, same rain systems. Passing would show that the link carries over to neighbouring provinces, not to future years.
- Contract comparison on the held-out units: descriptive, same settings as training. Which cases to report is decided after P02 and before the freeze.
- ERA5-Land: enters only the contract comparison, with the same settings, and only if all 44 files are on main when the freeze is written. It gets no test of its own and the freeze does not wait for it.
