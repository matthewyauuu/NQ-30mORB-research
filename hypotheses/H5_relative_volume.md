# H5: Does the ORB do better when opening volume is high compared with recent days?

**Status:** Pre-registered 2026-11-29. Not yet run.

## Question

H1 (09:30 opening range breakout) was positive but not significant on the development data (t = 1.75). H2 found the 09:30 anchor is not special, H3 (narrow vs wide range) was inconclusive, and H4 (200-day EMA filter) was inconclusive with the filter adding nothing. H5 asks whether the H1 trade does better on days when trading activity in the opening range is high relative to recent days.

The idea: heavy opening volume signals real participation (news, institutional orders), so a breakout is more likely to keep moving. Published opening range breakout studies on US stocks use a relative-volume filter of this kind. [ADD the citation from notes/papers.md if one of your papers uses it.]

## Why test it

Breakout strategies perform best during periods where volatility is high, and worst when the market is quiet and moves little.
High volume usually comes with high volatility, so this tests uses volume as a benchmark to test.
H5 filters out the quiet periods to see whether this breakout strategy has an edge in high volume periods.

## Strategy

The H1 rule, unchanged: 09:30 to 09:59 opening range, resting stops at both edges, touch rule, entry at the edge or the bar open on a gap, stop 1R, exit at the stop or 15:59, pessimistic fills, skip the day if one bar reaches both edges. No new parameters. H5 only groups the H1 trades.

## Volume measure (decided in advance, the only one tested)

`vol_ratio[t] = opening volume[t] / mean(opening volume over the previous 20 sessions)`

- `opening volume[t]` is the sum of the `volume` column over the 30 bars from 09:30 to 09:59 on day t.
- The 20 previous sessions are the 20 full sessions immediately before day t in the cleaned data (holidays and half-days are already removed).
- Known at 10:00, before any H1 entry. Nothing from after 09:59 on day t is used.
- The first 20 sessions of the development period are excluded (warm-up).
- One window (09:30 to 09:59), one lookback (20), one measure. Volume over other windows, or other activity measures, is not tested.

## Groups

- **High:** vol_ratio >= 1.0
- **Low:** vol_ratio < 1.0

The cut-off of 1.0 is fixed in advance. It is not a sample percentile.

## Data

Development period only (2016-11-28 to 2023-11-22), minus the 20 warm-up sessions. The holdout (from 2023-11-27) is not used.

## Primary test

Unit: one H1 trade. No-trade and skipped days are excluded and counted separately.

`difference = mean gross R per trade (high) − mean gross R per trade (low)`

Two-sample (Welch) test using `two_sample_test` from `src/stats.py`: difference, standard error, t-statistic, 95% interval and MDE.

- **Falsified:** the difference is 0R or below. High-volume days do not do better.
- **Supported:** the difference is above 0R and t >= 2.0.
- **Inconclusive:** the difference is above 0R but t < 2.0.

## Secondary (reported, does not decide the verdict)

- The same difference in gross ticks per trade.
- The high-volume group's own mean gross ticks per trade, with t-statistic, 95% interval and MDE (as a filtered strategy, comparable with H1 and H4).

## Reading rules

- "Supported" means high-volume days looked better in this sample. It is not confirmed until it survives the holdout.
- Report the 95% interval and the largest difference that is ruled out, whatever the verdict. If the MDE lies inside the interval, say the test cannot rule out a meaningful difference.
- A result where low-volume days do better is reported, but is not used to claim anything.

## Descriptive output (not part of the verdict)

- Counts: warm-up sessions, sessions and trades in each group, no-trade and skipped days.
- Trades, mean gross R, mean gross ticks and win rate per group.
- Mean gross R by vol_ratio bucket (fixed: below 0.7, 0.7 to 0.9, 0.9 to 1.1, 1.1 to 1.4, 1.4 and above), with a chart.
- **Overlap with H3:** the correlation between vol_ratio and H3's width ratio, and a 2×2 table (high/low volume × narrow/wide range) with trades, mean R and mean ticks. High-volume days are likely to be wide-range days, so this shows whether H5 is a separate effect or a re-test of H3.

## Sanity checks before printing results

- Exactly 20 warm-up sessions are excluded; every later day has a vol_ratio with no missing values.
- Every opening range has 30 bars and positive total volume.
- No lookahead: for several sample days, vol_ratio recalculated by hand from only the previous 20 sessions matches the script.
- The trades reproduce the H1 development trades exactly.
- High trades plus low trades equal the trades used.
- The two-sample t-statistic matches a hand calculation.

## Limitations

- **Overlap with H3.** Volume and range width are likely correlated, so H5 may partly repeat H3. The 2×2 table is the check.
- **R scaling.** If high-volume days are wide-range days, 1R is larger in points on those days, so the same move is fewer R. This works against the high-volume group in R; results in ticks are reported to show it.
- **Contract rolls.** The data is a continuous futures series. Volume can shift around quarterly contract rolls, which may distort vol_ratio on days near a roll. Not corrected.
- Gross only, no costs.
- One window, one lookback and one cut-off, fixed in advance.
- Fifth hypothesis on the same development data (after H1 to H4), which raises the chance of a lucky pass across the project.

## Disclosure

H5 was designed after seeing the H1, H2, H3 and H4 development results. [The H1 development trades have not been examined by volume or any volume measure.] So even though data has been used for 4 times, luck doesn't play a big role in whether the test passes. The measure, window, lookback, cut-off, direction and verdict rules above were fixed before any H5 code was written or run.

## Holdout

Not used. If H5 is supported, it joins H1 in the holdout plan and is run once, at the end, under rules committed beforehand.
