# Holdout plan for H1

**Status:** Committed 2026-11-29, before the holdout was run.

## Purpose

H1 (09:30 opening range breakout on NQ) was not falsified on the development data (positive, not significant, t = 1.75). Its pre-registration (Step 2) sends it to the holdout once. This document fixes exactly what is run and how the result is read, before the holdout is opened.

## What is run

- The H1 strategy exactly as pre-registered in `hypotheses/H1_baseline_orb.md` (09:30 to 09:59 range, resting stops at both edges, touch rule, entry at the edge or bar open on a gap, stop 1R, exit at the stop or 15:59, pessimistic fills, day skipped if one bar reaches both edges).
- - Script: `experiments/h1_baseline_orb.py`, with `src/data.py`, `src/orb.py` and `src/stats.py` as they stand at commit [bd0681412804e6f8b16dc21fb23cf2ce670d6307]. No file in `src/` or `experiments/` changes after that commit, except setting `PERIOD = "holdout"` in the H1 script.
- Data: holdout period, from 2023-11-27 to the end of the file (2026-11-24), regular hours, full sessions only (746 sessions).
- Run once. The output is reported whatever it shows. No re-run, no changes to settings, and no second look under different rules.

## What the holdout can and cannot show

Using the development spread (SD 360.72 ticks per trade), the holdout (about 740 trades) has a standard error of about 13 ticks and an MDE of about 37 ticks per trade. A zero-edge strategy would pass the 2-tick rule about 44% of the time, so a pass is weak evidence. A failure is informative only to the extent the 95% interval rules out an edge of interest. The script prints the actual figures.

## Confirmation rule (copied unchanged from the H1 pre-registration)

Step 2 (holdout, only if Step 1 does not falsify H1): run once, unchanged, on the holdout. H1 is confirmed only if the holdout mean gross profit is also at least 2 ticks per trade. If not, H1 is reported as not confirmed.

## Amendment 1 (copied unchanged)
The development period gave a mean of +15.12 ticks, t = 1.75, standard deviation 360.72 ticks per trade. With about 740 holdout trades, the standard error is about 13 ticks, so the pre-registered confirmation rule (holdout mean >= 2 ticks) would be passed by a zero-edge strategy really easily.

The official verdict rule is unchanged. In addition, the holdout result will be reported with:
- the holdout t-statistic and minimum detectable effect;
- the chance that a zero-edge strategy would pass the 2-tick rule
- the full 10-year result 9development + holdout) as one sample, with its t-statistic

A holdout pass (holdout mean >= 2) with t < 2 will be described as "consistent with an edge, not confirmed", since it passed the verdict, but we can't rule out luck from the rule. It can be seen as result doesn't contradict with an edge, but it doesn't prove one.

The holdout run is deferred until H2 has been tested on the development period, so that the holdout is looked at once, for all hypotheses that survive development.

H2 has been tested on the development period (falsified), so the condition in Amendment 1 that H2 be tested first is met.

## What is not run on the holdout

- **H2:** falsified on development.
- **H3, H4, H5:** their pre-registrations send them to the holdout only if supported. H3 and H4 were inconclusive and H5 was falsified.
- No new hypothesis and no variant of H1 is run on the holdout.

## What has been seen

The holdout results have not been viewed. `load_data(period="holdout")` has only been used to count sessions (746). No strategy has been run on this period.

## After the run

1. Save the output text, trades CSV and chart (the script does this).
2. The extra reporting required by Amendment 1 (pooled 10-year result and zero-edge pass chance) is produced by `scripts/h1_combined.py`, committed before the holdout run, reading the saved development and holdout trade files. It does not change the H1 script.
3. Write `results/H1_holdout.md` with the verdict under the rule above, the 95% interval, the MDE and the extra reporting required by Amendment 1.
4. Update the README status and the research log, then write the final summary.
