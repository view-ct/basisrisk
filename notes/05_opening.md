# OPENING of the held-out units (planner review 4, 2026-12-25)
Written in a later planner run than the freeze (review 2), after re-reading notes/05_freeze.md in full. No held-out loss had been opened when this was written.

Conditions of section 7 of the freeze:
- P05, P06 and P07 reviewed: yes, in this run. Separate code gave the same numbers (LOG.md, review 4).
- The rehearsals reproduce the training numbers: yes. heldout_test.py `rehearse` is identical to the stored file.
- The code says what the freeze says: units, I2 and I5, 9 driest and 9 wettest years, seed 1, 20,000 permutations, 43 shifts, limits 0.05 / 0.025 / 0.05, cases A to H, both damage definitions. Data files and code/units.py are unchanged since the freeze; code/panel.py only gained the ERA5-Land loader.
- Both `open` paths were run to the end on made-up loss with the real rain of the six units, with reading of the loss file blocked. No error.

Permission: plan P10 may open the six units once, with the two scripts. No other plan may.
The scripts print rho and T by unit, pooled mean and median loss by rain group, and contract counts by unit. This is intended.

Reading fixed in advance:
- The three verdicts are taken from the script as they stand. A miss is reported in the same place and as clearly as a pass.
- If I2 and I5 differ, the finding "a dry end of season goes with more loss" is described by the weaker of the two verdicts, with both given.
- "Weakly supported" is called weak evidence, never "confirmed".
- The contract cases stay descriptive. If the order of the datasets differs from the training provinces, that is said; if it agrees, it is not called proof, because the years are the same.

## Dated note, planner review 6 (2026-12-25, 22:50 Bangkok), still before any held-out loss was opened
- First try of P10 (22:10): stopped at Step 1b because files had been added to data_raw/. No `open` command was run. The files were moved to data_extra/ and all eight pinned ids match again (checked on main at 41a5d71). The full history holds none of the three held-out result files.
- 05_freeze.md re-read in full. Nothing in it is changed.
- New outside knowledge: notes/07_literature.md, written after the freeze, reports that Yoshida et al. (2019) found no clear link between rain and rice PRODUCTION in Chaiyaphum, Nakhon Phanom, Nong Khai and Ubon Ratchathani, for 3-month rain, 1981-2013. So "their link to rain was never looked at" is true of this project's data only. It lowers what we expect. It changes no unit, index, limit or wording of a verdict, and it is mentioned in the report whatever the result is, not only after a miss.
- Permission: P10 may open the six units once, as above.

## Dated note, planner review 7 (2026-12-25, 23:45 Bangkok), after the opening
Opened once in P10 (commit 33adb61). All eight pinned ids were the same just before and in that commit. Verdicts: I2 weakly supported, I5 not confirmed, very wet years not confirmed. Separate code gave the same numbers. The units are used up: no later index, dataset or setting may be tested on them and called confirmed.
