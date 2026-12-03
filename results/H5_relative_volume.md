# H5 results: does the ORB do better when opening volume is high compared with recent days?

**Verdict (development): FALSIFIED.** High-volume days did not do better than low-volume days; the difference was below 0R, and an advantage as large as the MDE is ruled out.

| | |
|---|---|
| Pre-registration | [hypotheses/H5_relative_volume.md](../hypotheses/H5_relative_volume.md) (including Amendment 1) |
| Script | `experiments/h5_relative_volume.py` |
| Run date | 2026-11-29 (single run) |
| Period | Development only, 2016-11-28 to 2023-11-22, 1,742 sessions (20 warm-up excluded) |
| Holdout | Not used |
| Raw output | [results/H5_output_development.txt](H5_output_development.txt) |
| Chart | [results/figures/h5_mean_R_by_volume_development.png](figures/h5_mean_R_by_volume_development.png) |

## Setup

H1 rule unchanged, gross of costs. `vol_ratio = 09:30-09:59 volume / mean of the previous 20 sessions`, known at 10:00. High if >= 1.0, low otherwise. Primary test: mean gross R per trade, high minus low, two-sample (Welch).

## Sanity checks

All 6 passed before any result was printed: 20 warm-up sessions, 30 bars and positive volume in every opening range, vol_ratio recalculated by hand from earlier sessions only, exact reproduction of the 1,734 H1 development trades, groups add up, t matches a hand calculation.

## Counts

1,722 sessions used (high 799, low 923); 1,714 trades (high 794, low 920); 20 warm-up trades removed; 8 sessions with no trade (1 skipped for both edges on one bar).

## Primary test

| Measure | Value |
|---|---|
| High mean R per trade | +0.0025 (794 trades) |
| Low mean R per trade | +0.0964 (920 trades) |
| Difference (high − low) | −0.0939 R per trade |
| Standard error | 0.0575 |
| t-statistic | −1.63 (threshold 2.0) |
| 95% interval | −0.2065 to +0.0187 R per trade |
| MDE (80% power) | 0.1610 R per trade |

The difference is below 0R, so by the pre-registered rule the verdict is **falsified**.

## Secondary (does not decide the verdict)

| | Value |
|---|---|
| High minus low, in ticks | −22.61 ticks (t = −1.27, 95% interval −57.4 to +12.2, MDE 49.7) |
| High group on its own | +3.28 ticks per trade (t = +0.24, 95% interval −23.8 to +30.4, MDE 38.7) |

## How to read this

- **No evidence that high-volume days are better.** The interval tops out at +0.019R per trade, well below the MDE, so an advantage as large as the MDE is ruled out; anything above about +0.02R is unlikely.
- **Low-volume days looked better, but not significantly.** A zero-difference setup would give a t at least this far from 0 about 10% of the time. The hypothesis was one-directional, so this is not used to claim anything.

## Descriptive output

| Group | Trades | Mean R | SE | Mean ticks | Win rate % |
|---|---|---|---|---|---|
| High | 794 | 0.0025 | 0.0377 | 3.28 | 44.5 |
| Low | 920 | 0.0964 | 0.0433 | 25.89 | 45.2 |

| vol_ratio bucket | Trades | Mean R | SE | Mean ticks |
|---|---|---|---|---|
| < 0.7 | 126 | 0.0277 | 0.1178 | −36.34 |
| 0.7-1.0 | 794 | 0.1072 | 0.0466 | 35.77 |
| 1.0-1.4 | 666 | −0.0041 | 0.0409 | 3.12 |
| >= 1.4 | 128 | 0.0368 | 0.0981 | 4.09 |

**Overlap with H3.** The correlation between vol_ratio and H3's width ratio is +0.659, so volume and range width are strongly related and H5 partly repeats H3.

| Volume | Range | Trades | Mean R | Mean ticks |
|---|---|---|---|---|
| high | narrow | 268 | 0.0427 | 22.52 |
| high | wide | 526 | −0.0180 | −6.52 |
| low | narrow | 728 | 0.0869 | 22.53 |
| low | wide | 192 | 0.1321 | 38.65 |

Within both narrow and wide days, high-volume trades did worse than low-volume trades, but the cells are small and overlapping. Tick results are dominated by wide days with large point moves and are not used to claim anything.

## Limitations

- Strong overlap with H3 (correlation +0.66), so H5 is not an independent test.
- High-volume days are often wide-range days, where 1R is larger in points.
- Gross only, no costs.
- One window, one lookback and one cut-off, fixed in advance.

## Next steps

- No further volume variants or low-volume follow-ups on the development data.
- H5 is falsified, so it does not go to the holdout.
- H1 is the only hypothesis that met its holdout condition: H1 goes to the holdout if not falsified, while H2–H5 go only if supported, and none was.
