# H3: Does the ORB do better when the opening range is narrow compared with recent days?

**Status:** Pre-registered 2026-11-28. Not yet run.

## Question

H1 found a small positive but not significant gross result for the 09:30 opening range breakout (t = 1.75). H2 found that the 09:30 anchor is not special compared with other times of day. H3 asks whether the H1 result depends on volatility, measured only from past data: does the ORB do better on days when today's opening range is narrow compared with the recent average?

The idea being tested is volatility compression and expansion: a quiet opening range relative to recent days may be followed by a larger move once price breaks out.

## Strategy

The H1 rule, unchanged: 09:30 to 09:59 opening range, resting stops at both edges, touch rule, entry at the edge or at the bar open on a gap, stop one range width away (1R), exit at the stop or at 15:59, pessimistic fills, skip the day if one bar reaches both edges. No new parameters.

## Volatility measure

`ratio[t] = width[t] / mean(width over the previous 20 sessions)`

- `width[t]` is today's opening range width in points (09:30 to 09:59 high minus low).
- The 20 previous sessions are the 20 full sessions immediately before day t in the cleaned data (holidays and half-days are already removed, so the lookback skips them).
- The ratio is known at 10:00, before any H1 entry can happen.
- The first 20 sessions of the development period have no full lookback and are excluded.
- One lookback length (20) and one measure - ratio. Other measures (previous-day range, realised volatility) are not tested in H3.

## Groups

- **Narrow:** ratio < 1.0 (today's range is narrower than the recent average)
- **Wide:** ratio >= 1.0

The cut-off of 1.0 is fixed in advance. It is not a sample percentile, so the grouping of each day uses no information from later days.

## Data

Development period only (2016-11-28 to 2023-11-22), minus the 20 warm-up sessions. The holdout (from 2023-11-27) is not used.

## Measurement

Unit: one trade (days with an H1 trade). No-trade and skipped days are excluded and counted separately.

Primary quantity:

`difference = mean gross R per trade (narrow) − mean gross R per trade (wide)`

The groups are different days, so this is a two-sample comparison, not a paired one. Report the difference, its standard error (Welch: `sqrt(var_narrow / n_narrow + var_wide / n_wide)`), the t-statistic (difference / standard error), the 95% interval (difference ± 1.96 × standard error) and the MDE (2.8 × standard error). A two-sample t-statistic function will be added to `src/stats.py` and checked with self-tests before H3 is run.

## Falsification

- **Falsified:** the difference is 0R or below. Narrow-range days do not do better.
- **Supported:** the difference is above 0R and t >= 2.0.
- **Inconclusive:** the difference is above 0R but t < 2.0.

## Reading rules

- "Supported" means narrow-range days looked better in this sample. It is not confirmed until it survives the holdout.
- Whatever the verdict, report the 95% interval and state the largest difference that is ruled out.
- If the difference is below the MDE and t < 2, say "underpowered for differences that small", not "no effect".
- A result for wide-range days doing better is reported, but it is not a test of a different hypothesis and is not used to claim an edge.

## Descriptive output (not part of the verdict)

- Trades, mean gross R, mean gross ticks and win rate for each group.
- Mean gross R by ratio bucket (fixed buckets: below 0.7, 0.7 to 0.9, 0.9 to 1.1, 1.1 to 1.4, 1.4 and above), with a chart.
- Number of narrow and wide days, warm-up days excluded, no-trade days and skipped days.

## Sanity checks before printing results

- Exactly 20 warm-up sessions are excluded, and every remaining day has a ratio with no missing values.
- No lookahead: for several sample days, the ratio recalculated by hand from only the previous 20 sessions matches the script.
- The trades used are the H1 development trades exactly (same dates and gross R), minus those in the warm-up period.
- Narrow trades plus wide trades equal the total trades used.
- The two-sample t-statistic matches a hand calculation.

## Limitations

- **R scaling.** On narrow days 1R is small in points, so a normal-sized move is a larger number of R. Part of any narrow-day advantage in R may be this mechanical effect, does not mean a better trade. Results in ticks are reported to show this.
- **Costs.** Costs are fixed in ticks, so they take a larger share of 1R on narrow days. Gross R ignores this; a narrow-day advantage in gross R may shrink or disappear after costs.
- Only one measure, one lookback and one cut-off are tested. A different choice might give a different answer; that is not explored, to avoid testing many variants on the same data.
- The development data has already been used for H1 and H2.

## Disclosure

H3 was designed after seeing the H1 and H2 development results. It follows the plan in the H2 pre-registration (falsified H2 leads to a volatility hypothesis using only past data). The H1 development trades have not been examined by range width or by any volatility measure. The measure, lookback, cut-off, direction and verdict rules above were fixed before any H3 code was written or run.

## Holdout

Not used. If H3 is supported, the holdout is run once, at the end, for the surviving hypotheses.
