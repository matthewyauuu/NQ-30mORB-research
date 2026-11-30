# H1: Baseline 30-minute opening range breakout on NQ
Data written: 2026-11-26
Status: Pre-registered, not yet run on the cleaned data with the code in src/

# Hypothesis
A 30-minute opening range breakout on NQ futures, with a stop one range width away and an exit at the close, has **positive gross edge** per trade.

**Why test it**

Opening range breakout is one of the most widely prompted intraday rules. Published results disagree:
- Zarattini & Aziz (2023) report strong profits on QQQ with a 5-minute range, but without slippage.
- Subhani (2026) finds a positive edge for a 30-minute range on QQQ (2018-2026), but only on Fridays.
- Fetna (2026) finds no opening range breakout variant survives costs across nine futures markets, though NQ was the strongest instrument.
- Elboim (2026) finds NQ results were negative in 2011-2017 and positive from 2018.


This test is a baseline: the simplest version of the rule, on every weekday, on recent NQ data.

# Data
- NQ continuous futures, 1-minute OHLCV bars, 26 Nov 2025 to 23 Nov 2026
- Regular hours only, 09:30-15:59 New York time
- Only days with all 390 bars; holidays and half-days removed
- Loaded with src/data.py

# Development and holdout
The data is split before any results are seen, at HOLDOUT_START = 2023-11-27 in src/data.py

Development period: 27 Nov 2016 - 26 Nov 2023 (about 7 years), used for testing H1 here
Holdout: 27 Nov 2023 - 27 Nov 2026 (about 3 years), **used once**, only to confirm H1 if it survives on development here

If H1 is falsified on development, the holdout stays unseen and is kept for confirming later hypotheses.

# Rule
1. Opening range: the highest high and lowest low of the bars from 09:30 to 09:59 (30 bars). Width W = high - low = 1R
2. Entry: buy stop and sell stop orders rest at the range high and range low from 10:00 (one cancels the other). The first bar whose high reaches the range high (high ≥ range high) → long; or whose low is reaches the range low (low ≤ range low) → short. At most one trade per day. If a single bar breaks both sides, the day is skipped.
3. Entry price: the range edge (range high or range low); or the bar's open if the bar opens beyond the edge (gap).
4. Stop: one range width from the entry price (entry - W for longs, entry + W for shorts). It never moves.
5. Exit: the stop, or the close of the 15:59 bar, whichever comes first, no profit target.

# Fill assumptions
- If stop is touched on the entry bar, the trade counts as stopped (pessimistic: the touch may have come before the entry)
- If a bar opens beyond the stop, the exit is at that open (pessimistic)
- Entries fill at the range edge on a touch, with no slippage. Real stop orders can fill worse in fast markets; slippage row in the results cover this.
- Subhani (2026) triggers on a trade strictly beyond the edge; this rule triggers on a touch, so trade counts and results are not exactly comparable (difference of about 1 tick in the trigger).

# Measurements
Per trade, in NQ ticks and in R: mean, median, standard deviation, win rate, t-statistic, profit factor, maximum drawdown, minimum detectable effect (80% power, 5% alpha). Net results reported at commission plus 0, 1, 2, 4 ticks of slippage.

Breakdowns by direction, weekday and month are descriptive only and will not be used to choose a better version of the rule.

# Falsification condition
Step 1 (development): H1 is falsified if the mean gross profit per trade is below 2 ticks.

Step 2 (holdout, only if Step 1 does not falsify H1): run once, unchanged, on the holdout. H1 is confirmed only if the holdout mean gross profit is also at least 2 ticks per trade. If not, H1 is reported as not confirmed.

Reading the result:
- t ≥ 2 (determined from alpha of 5%) and mean ≥ 2 ticks → evidence of an edge (check costs, and whether one month dominates).
- t < 2 and the minimum detectable effect is larger than an edge worth trading (about 5 ticks) → underpowered: cannot tell
- t ≤ −2 → evidence the rule loses money before costs.

# Known limitations before running
- At most one trade per day: about 1700 trades in development and 750 in holdout. Small edges may still be undetectable; the minimum detectable effect is reported with every result.
- Only one year fals before 2018, so reported change around 2018 cannot be tested properly
- Simulated fills: no queue position, partial fills or latency that are in the real market.

# Disclosure
- No results from this rule had been seen on this data before this file was committed.

---

## Amendments

### Amendment 1 (2026-11-27, after the development run, before any holdout data was seen)

The development period gave a mean of +15.12 ticks, t = 1.75, standard deviation 360.72 ticks per trade. With about 740 holdout trades, the standard error is about 13 ticks, so the pre-registered confirmation rule (holdout mean >= 2 ticks) would be passed by a zero-edge strategy really easily.

The official verdict rule is unchanged. In addition, the holdout result will be reported with:
- the holdout t-statistic and minimum detectable effect;
- the chance that a zero-edge strategy would pass the 2-tick rule
- the full 10-year result 9development + holdout) as one sample, with its t-statistic

A holdout pass (holdout mean >= 2) with t < 2 will be described as "consistent with an edge, not confirmed", since it passed the verdict, but we can't rule out luck from the rule. It can be seen as result doesn't contradict with an edge, but it doesn't prove one.

The holdout run is deferred until H2 has been tested on the development period, so that the holdout is looked at once, for all hypotheses that survive development.
