# Research log

A dated diary of what was tried, decided and learned. Newest entries at the bottom.
Every variant tested is recorded here, including the ones that failed.

---

## 2026-11

- **2026-11-26:** Chose the opening range breakout for the first hypothesis after reading 11 papers
  (see `papers.md`). Changed the entry rule to a **touch** of the range edge, to match real resting
  stop orders, before anything was committed or run.
- **2026-11-27:** Obtained 10 years of NQ data (Nov 2016 – Nov 2026) as two vendor files; joined them
  with `scripts/combine_csv.py`. Data checks passed: time zone correct, prices on the 0.25 tick grid,
  no duplicates, no contract-roll jumps inside regular hours.
- **2026-11-27:** Split the data before any results: development to 26 Nov 2023, holdout from 27 Nov 2023.
- **2026-11-27:** Pre-registered and committed H1 (baseline 30-minute ORB).
- **2026-11-27:** Ran H1 on development: +15.1 ticks per trade, t = 1.75, MDE 24.3 ticks.
  Not falsified, not significant. 2022 supplied 57% of the profit; 2017–2018 flat; 2020 negative.
  Fridays highest (+33 ticks), noted but **not** acted on (descriptive only).
- **2026-11-27:** Amendment 1 to H1: the 2-tick holdout rule would be passed by a zero-edge strategy
  about 44% of the time, so extra reporting was added. Holdout deferred until H2 is tested.
- **2026-11-27:** Designed H2 (random-anchor control): 30-minute ranges at 09:30 and every 15 minutes
  from 09:45 to 13:00, each with a 150-minute trading window; results in R; compared day by day.
- **2026-11-27:** Rewrote `src/orb.py` for speed and added `exit_time`. Reran H1 on development as a
  regression check: output identical.
- 2026-11-27: Designed H2 (random-anchor control) after seeing the H1 development result (t = 1.75, not falsified, not significant). H2 asks whether the 09:30 opening range is special compared with the same ORB built at 14 other times of day.
- 2026-11-27: H2 design decisions, all fixed before any H2 code: 15 anchors (09:30 to 13:00 every 15 minutes), 30-minute range, a fixed 150-minute trading window per anchor (not a 15:59 exit, so holding time is equal), R as the metric, no-trade days count as 0R, paired daily difference vs the mean of the other 14 anchors. Falsified if the mean difference is 0R or below; supported if above 0R and t >= 2.0. No tuning of the window or anchors. It is pre-registered in hypotheses/H2_random_anchor.md and committed it before writing or running any H2 code. Holdout untouched.
- 2026-11-27: Idea for later, not yet a hypothesis: ORB on overnight and pre-market ranges (anchors before 09:30). Needs data outside the regular-hours pipeline and its own fill and cost assumptions, so it would be a separate pre-registered hypothesis (possibly H4).
- 2026-11-28: Committed experiments/h2_random_anchor.py before running it (commit: "Add H2 experiment script (not yet run)").
- 2026-11-28: Ran H2 once on development (1,742 sessions). All 8 sanity checks passed, including exact reproduction of the 1,734 H1 development trades with a 15:59 exit, so the shared code is unchanged.
- 2026-11-28: H2 verdict FALSIFIED. Mean D = −0.0065R/day (09:30 minus mean of the other 14 anchors), SE 0.0235, t = −0.28, 09:30 ranks 11 of 15. A zero-edge setup would give a result at least this far from 0 about 78% of the time.
- 2026-11-28: Interpretation: 95% interval for the true D is −0.053 to +0.040R/day. An advantage as large as the MDE (0.066R/day) is ruled out; a small advantage below about 0.04R/day cannot be ruled out (the test is underpowered only for edges that small). "No evidence the 09:30 anchor is special; any advantage is likely below about 0.04R/day".
- 2026-11-28: Consequence for H1: its positive development result (t = 1.75) does not appear to come from anything special about the opening range.
- 2026-11-28: Noticed 13 of 15 anchors have positive mean R per day, and four (10:15, 11:15, 11:30, 11:45) have per-anchor t around 2.2 to 2.6. Not pre-registered, picked after seeing 15 results, anchors overlap and are correlated. Logged as an idea only (generic intraday breakout, not tied to the open).
- 2026-11-28: Wrote results/H2_random_anchor.md and updated the README status. Holdout still unused.
- 2026-11-28: Pre-registered H3 in hypotheses/H3_volatility_range_width.md before writing or running any H3 code. One measure only: opening range width / mean width of previous 20 sessions, narrow (< 1.0) vs wide (>= 1.0), H1 rule unchanged, two-sample comparison of mean gross R per trade. Falsified if narrow minus wide is 0R or below; supported if above 0R and t >= 2.0. 20 warm-up sessions excluded. Holdout untouched.
- 2026-11-29: Added two_sample_test (Welch) to src/stats.py with 8 self-tests (t-values checked against scipy). Committed separately before the H3 script.
- 2026-11-29: Committed experiments/h3_volatility_range_width.py before running it (commit: "Add H3 experiment script (not yet run)").
- 2026-11-29: Ran H3 once on development. All 6 sanity checks passed: 20 warm-up sessions, no lookahead (ratio recalculated by hand on sample days), widths match the trades, exact reproduction of the 1,734 H1 trades, groups add up, t matches a hand calculation.
- 2026-11-29: H3 verdict INCONCLUSIVE. 1,714 trades used (996 narrow, 718 wide). Narrow mean +0.0750R, wide mean +0.0221R per trade; difference +0.0529R, SE 0.0563, t = 0.94. A zero-difference setup would give a t at least this far from 0 about 35% of the time.
- 2026-11-29: Interpretation: 95% interval −0.058 to +0.163R per trade. The MDE (0.158R) lies inside the interval, so a meaningful narrow-day advantage can be neither claimed nor ruled out. Underpowered; only more independent data would help.
- 2026-11-29: Wrote results/H3_volatility_range_width.md and updated the README status.
- 2026-11-29: Status after three hypotheses: H1 not falsified (t = 1.75), H2 falsified, H3 inconclusive. Decided to stop testing new ideas on the development data. Next: write and commit a holdout plan, then run H1 once on the holdout (H2 and H3 excluded by their own pre-registered rules).
- 2026-11-29: Pre-registered H4 (200-day EMA regime filter on the H1 trades) in hypotheses/H4_regime_filter.md before writing or running any H4 code. Primary: mean gross ticks per trade of the filtered trades (H1 thresholds: falsified below 2 ticks, supported at or above 2 ticks with t >= 2). Secondary: with-regime minus against-regime mean R (two-sample). 200 warm-up sessions excluded. Fourth hypothesis on the development data; holdout untouched.
- 2026-11-29: Committed experiments/h4_regime_filter.py before running it (commit: "Add H4 experiment script (not yet run)"). The commit was redone after the author-identity rewrite; the script was unchanged.
- 2026-11-29: Ran H4 once on development. All 5 sanity checks passed (200 warm-up sessions, EMA recalculated by hand from earlier closes only, exact reproduction of the 1,734 H1 trades, filter counts add up, t matches a hand calculation).
- 2026-11-29: H4 verdict INCONCLUSIVE. 818 kept trades, mean +16.58 ticks, SE 12.70, t = 1.31 (a zero-edge result would be at least this far from 0 about 19% of the time), 95% interval -8.3 to +41.5 ticks, MDE 35.6 ticks (inside the interval, so underpowered).
- 2026-11-29: The filter added nothing: with-regime minus against-regime = -0.0139R (t = -0.23). H4 vs H1 over the same sessions: 16.58 vs 17.30 ticks, 0.0484 vs 0.0549R. Regime was "up" on 1,208 of 1,542 days, so kept trades are mostly longs; the two kept cells disagree, with no consistent directional pattern.
- 2026-11-29: Not tested, on purpose: other EMA lengths, counter-trend variants (the long/down cell had the highest mean, 41.9 ticks, but it was not pre-registered and is noisy). H4 does not go to the holdout (supported only).
- 2026-11-29: Wrote results/H4_regime_filter.md and updated the README.
- 2026-11-29: Pre-registered H5 (relative opening volume) in hypotheses/H5_relative_volume.md before writing or running any H5 code. Measure: 09:30-09:59 volume / mean of previous 20 sessions; high (>= 1.0) vs low (< 1.0); H1 rule unchanged. Primary: high minus low mean gross R per trade (two-sample). Falsified if 0R or below; supported if above 0R and t >= 2.0. Includes an overlap check with H3 (volume vs range width). Fifth hypothesis on the development data; decided to run H5 before writing the holdout plan, so a supported H5 could join H1 in the same plan.
- 2026-11-29: Committed experiments/h5_relative_volume.py (with Amendment 1 to the H5 pre-registration: descriptive buckets changed so none straddles the 1.0 cut-off, made before any H5 code was run) before running.
- 2026-11-29: Ran H5 once on development. All 6 sanity checks passed (20 warm-up sessions, 30 bars and positive volume per opening range, vol_ratio recalculated by hand from earlier sessions only, exact reproduction of the 1,734 H1 trades, groups add up, t matches a hand calculation).
- 2026-11-29: H5 verdict FALSIFIED. High minus low = −0.0939R per trade (high +0.0025R on 794 trades, low +0.0964R on 920), SE 0.0575, t = −1.63, 95% interval −0.2065 to +0.0187R, MDE 0.161R. The MDE is above the interval, so an advantage as large as the MDE is ruled out; anything above about +0.02R is unlikely.
- 2026-11-29: Low-volume days looking better is not significant (a zero-difference setup gives |t| >= 1.63 about 10% of the time) and was not pre-registered, so not pursued. Overlap with H3 is strong (correlation of vol_ratio with width ratio +0.659).
