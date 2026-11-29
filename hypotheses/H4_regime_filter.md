# H4: Does a 200-day EMA regime filter give the ORB an edge?

**Status:** Pre-registered 2026-11-29. Not yet run.

## Question

H1 (09:30 opening range breakout) was positive but not significant on the development data (t = 1.75). H4 asks whether the same strategy has an edge when it only trades in the direction of the long-term trend: longs when price is above its 200-day EMA, shorts when it is below.

## Strategy

The H1 rule, unchanged (09:30 to 09:59 range, resting stops at both edges, touch rule, entry at the edge or the bar open on a gap, stop 1R, exit at the stop or 15:59, pessimistic fills, skip the day if one bar reaches both edges), plus one filter applied to the H1 trade:

- **Regime at 10:00:** compare the 09:59 close with the 200-day EMA as of the previous session's close.
  - 09:59 close above the EMA: regime = up. Only long trades are kept.
  - 09:59 close below the EMA: regime = down. Only short trades are kept.
  - Exactly equal: no trade (counted separately; expected to be rare).
- If the H1 trade on a day is in the opposite direction to the regime, the day has no H4 trade. The strategy does not wait for a later breakout in the allowed direction.

So H4 trades are a subset of the H1 trades. No change to `orb.py`.

## Regime measure (decided in advance, the only one tested)

- Daily close = the 15:59 close of each full regular session.
- `EMA` = exponential moving average of daily closes, span 200 (`pandas ewm(span=200, adjust=False)`).
- The EMA used on day t is the value after day t−1's close (`.shift(1)`), so nothing from day t after 09:59 is used. Dropped days (holidays, half-days) are skipped, as in the rest of the pipeline.
- Warm-up: the first 200 sessions of the development period are excluded, so the EMA has a full history before it is used.
- One length (200), one price (daily close), one comparison (09:59 close). No other trend measures are tested in H4.

## Data

Development period only (2016-11-28 to 2023-11-22), minus the 200 warm-up sessions. The holdout (from 2023-11-27) is not used.

## Primary test

Unit: one H4 trade. Deciding number: **mean gross ticks per trade**, with the same thresholds as H1.

Report: mean gross ticks, t-statistic (same `t_stat` as H1), 95% interval, MDE. Mean gross R per trade is reported beside it but does not decide the verdict.

- **Falsified:** mean gross ticks per trade below 2 ticks.
- **Supported:** mean at or above 2 ticks and t >= 2.0.
- **Inconclusive:** mean at or above 2 ticks but t < 2.0.

## Secondary test (reported, does not decide the verdict)

Split the H1 trades after warm-up into **with regime** (kept by H4) and **against regime** (removed by H4):

`difference = mean gross R per trade (with) − mean gross R per trade (against)`

two-sample (Welch) test, with t-statistic, 95% interval and MDE. The same difference is also reported in ticks. This shows whether the filter itself adds anything beyond the H1 strategy.

## Reading rules

- "Supported" means the filtered strategy looked profitable before costs in this sample. It is not confirmed until it survives the holdout.
- A supported primary test with a secondary difference at or below 0 means the filter is not what produces the result; this must be stated.
- Report the 95% interval and the largest effect ruled out, whatever the verdict. If the mean is below the MDE and t < 2, say "underpowered", not "no effect".

## Descriptive output (not part of the verdict)

- Counts: warm-up sessions, sessions used, days in each regime, H4 trades, H1 trades removed by the filter, equal-to-EMA days.
- **2×2 table: direction (long, short) × regime (up, down)**, with trades, mean ticks and mean R in each cell. NQ was above its 200-day EMA most of the time in this period, so the with-regime group is mostly longs. This table shows whether any effect holds within longs and within shorts, or is only a long bias in a rising market.
- H4 compared with H1 over the same post-warm-up sessions: trades, mean ticks, mean R.

## Sanity checks before printing results

- Exactly 200 warm-up sessions are excluded; every later day has an EMA value.
- No lookahead: for several sample days, the EMA recalculated by hand from closes up to day t−1 only matches the script.
- The H1 trades reproduce the H1 development trades exactly.
- Every H4 trade is an H1 trade whose direction matches the regime; kept plus removed equals the H1 trades after warm-up.
- t-statistics match a hand calculation.

## Limitations

- **Long bias.** The regime is "up" on most days in a rising market, so H4 is close to "H1 longs only". The 2×2 table is the check.
- Fewer trades than H1 (roughly half), so the test has less power.
- 200 warm-up sessions reduce the development sample.
- Gross only, no costs.
- One EMA length and one comparison price, fixed in advance; others are not tried.
- Fourth hypothesis on the same development data (after H1, H2 and H3), which raises the chance of a lucky pass across the project.

## Disclosure

H4 was designed after seeing the H1, H2 and H3 development results, as regime filter is the next reasonable thing to look at after H2 and H3. [The H1 development output included a long vs short breakdown, which makes this H3 potentially biased, however, no trend or moving-average measure have been applied to H1.] The measure, filter rule, deciding metric and verdict rules above were fixed before any H4 code was written or run.

## Holdout

Not used. If H4 is supported, it joins H1 in the holdout plan and is run once, at the end, under rules committed beforehand.
