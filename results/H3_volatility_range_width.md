# H3 results: does the ORB do better when the opening range is narrow? (relative to previous 20 sessions)

**Verdict (development): INCONCLUSIVE.** Narrow-range days did slightly better, but the difference is not distinguishable from luck, and the test cannot rule out a meaningful advantage.

| | |
|---|---|
| Pre-registration | [hypotheses/H3_volatility_range_width.md](../hypotheses/H3_volatility_range_width.md) |
| Script | `experiments/h3_volatility_range_width.py` |
| Run date | 2026-11-29 (single run) |
| Period | Development only, 2016-11-28 to 2023-11-22, 1,742 sessions (20 warm-up excluded) |
| Holdout | Not used |
| Raw output | [results/H3_output_development.txt](H3_output_development.txt) |
| Chart | [results/figures/h3_mean_R_by_ratio_development.png](figures/h3_mean_R_by_ratio_development.png) |

## Setup (as pre-registered)

- H1 rule unchanged (09:30-09:59 range, stop 1R, exit 15:59), gross of costs.
- `ratio = opening range width / mean width of previous 20 sessions`, known at 10:00. Narrow if ratio < 1.0, wide otherwise.
- Primary test: mean gross R per trade, narrow minus wide, two-sample (Welch) t-statistic.

## Sanity checks

All 6 passed before any result was printed: 20 warm-up sessions, no lookahead (ratio recalculated by hand on sample days), width matches the trades, the trades reproduce the 1,734 H1 development trades exactly, groups add up, t matches a hand calculation.

## Counts

- 1,722 sessions used (997 narrow, 725 wide); 1,714 trades (996 narrow, 718 wide).
- 20 warm-up trades removed; 8 sessions with no trade (1 skipped for both edges on one bar).

## Primary test

| Measure | Value |
|---|---|
| Narrow mean R per trade | +0.0750 (996 trades) |
| Wide mean R per trade | +0.0221 (718 trades) |
| Difference | +0.0529 R per trade |
| Standard error | 0.0563 |
| t-statistic | +0.94 (threshold 2.0) |
| 95% interval | −0.0575 to +0.1633 R per trade |
| MDE (80% power) | 0.1578 R per trade |

The difference is above 0R but t < 2.0, so by the pre-registered rule the verdict is **inconclusive**.

## What do these statistics tell

- **No evidence that narrow days are better.** A zero-difference situation would give a t at least this far from zero about 35% of the time.
- **A meaningful advantage is not ruled out.** The MDE (0.158R) lies inside the 95% interval, so a true difference as large as the MDE still fits the data. A true difference above about 0.16R per trade is unlikely, but the test cannot separate "no difference" from differences up to that size. It is underpowered.
- More independent data is the only fix. Rerunning on the same development data would not help.

## Descriptive output (not part of the verdict)

| Group | Trades | Mean R | SE | Mean ticks | Win rate % | Mean width (pts) |
|---|---|---|---|---|---|---|
| Narrow | 996 | 0.0750 | 0.0423 | 22.5 | 44.0 | 54.4 |
| Wide | 718 | 0.0221 | 0.0372 | 5.6 | 46.1 | 94.8 |

| Ratio bucket | Trades | Mean R | SE | Mean ticks |
|---|---|---|---|---|
| < 0.7 | 377 | 0.0832 | 0.0811 | 11.7 |
| 0.7-0.9 | 444 | 0.0595 | 0.0553 | 22.9 |
| 0.9-1.1 | 332 | 0.0222 | 0.0606 | 20.6 |
| 1.1-1.4 | 283 | 0.0659 | 0.0627 | 23.8 |
| >= 1.4 | 278 | 0.0244 | 0.0552 | -6.2 |

The buckets show no consistent pattern and each has a wide interval. The tick results were not a pre-registered test and are much noisier than R, since wide days have larger point moves; they are not used to claim anything. The tick gap does suggest the R-scaling limitation is not what produces the small R difference.

## Limitations

- Underpowered: the MDE is inside the interval (see above).
- Gross R only; costs are fixed in ticks and take a larger share of 1R on narrow days.
- One measure, one lookback (20) and one cut-off (1.0), fixed in advance. Other volatility measures were deliberately not tried, to avoid testing many variants on the same data.
- Volatility clusters, so nearby trades are not fully independent and the standard error may be somewhat too small.
- Development data only, already used for H1 and H2.
