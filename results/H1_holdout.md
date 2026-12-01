# H1 holdout result: baseline 30-minute ORB on NQ

**Run date:** 2026-11-29 (the single holdout run under `hypotheses/holdout_plan.md`)
**Verdict:** the pre-registered 2-tick rule was passed, but t = 1.35 is below 2.
Under Amendment 1 the result is **consistent with an edge, not confirmed.**

## What was run

- `experiments/h1_baseline_orb.py`, unchanged from the commit named in `hypotheses/holdout_plan.md`,
  except `PERIOD = "development"` changed to `PERIOD = "holdout"`.
- Run once. No code was changed or rerun after the holdout results were seen.
- `scripts/h1_combined.py` (committed before the run) then read the saved trade files to produce
  the extra reporting required by Amendment 1.
- Holdout: 746 full sessions, 2023-11-27 to 2026-11-24. None of it had been seen before this run.

## Pre-registered rules

| Step | Rule | Result |
|---|---|---|
| Step 1 (development) | Falsified if mean gross profit < 2 ticks per trade | +15.12 ticks: not falsified |
| Step 2 (holdout) | Confirmed only if holdout mean gross profit >= 2 ticks per trade | +33.52 ticks: rule passed |
| Amendment 1 | A pass with t < 2 is described as "consistent with an edge, not confirmed" | t = 1.35: applies |

The script prints `H1 CONFIRMED` because its label checks only the 2-tick rule. As the holdout
plan states, that label is only a flag. The reported verdict is the Amendment 1 wording above.

## Holdout results (gross, before costs)

| Measure | Value |
|---|---|
| Trades | 742 (4 days no trade, 0 skipped) |
| Long / short | 392 / 350 |
| Exits | 470 at close, 272 at stop |
| Win rate | 47.4% |
| Mean per trade | +33.52 ticks |
| Median per trade | -41.50 ticks |
| Standard deviation per trade | 676.75 ticks |
| Standard error | 24.84 ticks |
| t-statistic | 1.35 |
| 95% interval | -15.17 to +82.22 ticks |
| Minimum detectable effect (80% power) | 69.56 ticks |
| Profit factor | 1.15 |
| Total gross profit (1 contract) | +$124,370 |
| Max drawdown (1 contract) | -$80,135 |

## Amendment 1 extra reporting

**Chance a zero-edge strategy passes the 2-tick rule on this holdout: 46.8%.** Passing the rule
is therefore weak evidence on its own; a strategy with no edge would pass almost half the time.

**Power.** The MDE is 69.6 ticks, far above an edge worth trading (5 ticks). The holdout could not
have detected a realistic edge. The interval includes both zero and large positive values, so it
neither confirms an edge nor rules one out.

**The plan's estimate was too optimistic.** Using the development spread (SD 360.72 ticks), the
plan estimated a holdout standard error of about 13 ticks and an MDE of about 37 ticks. The holdout
spread was nearly double (SD 676.75 ticks), so the actual standard error was 24.84 ticks and the
MDE 69.56 ticks. The development data did not predict this change in volatility.

**Pooled development + holdout (one sample, 2,476 trades):**

| Measure | Development | Holdout | Pooled |
|---|---|---|---|
| Trades | 1,734 | 742 | 2,476 |
| Mean gross ticks | +15.12 | +33.52 | +20.64 |
| Standard error | 8.66 | 24.84 | 9.60 |
| t-statistic | 1.75 | 1.35 | 2.15 |
| 95% interval | -1.86 to +32.10 | -15.17 to +82.22 | +1.82 to +39.46 |

The pooled t is just above 2. It is **not** treated as confirmation, for these reasons:

1. The pre-registered confirmation test is the holdout alone. The pooled figure was registered as
   extra reporting only.
2. 70% of the pooled trades are development data, where the strategy was chosen and where H2-H5
   were also explored. That part of the sample is not an independent test.
3. It is gross of costs. Costs per trade are subtracted as a fixed number of ticks, which lowers the
   mean but not the standard error. At 2 ticks of total cost per trade, the pooled mean is about
   +18.6 ticks and t about 1.94, below the threshold.
4. The trade spread nearly doubled between the two periods, so treating them as one sample is a
   simplification.

## Costs

- The net rows assume zero commission and include slippage only; real
  commission would lower every net figure by a further fixed amount per trade.

| Slippage (ticks, round trip) | Mean net ticks | t |
|---|---|---|
| 0 | +33.52 | 1.35 |
| 1 | +32.52 | 1.31 |
| 2 | +31.52 | 1.27 |
| 4 | +29.52 | 1.19 |

## Where the profit came from

These splits were not pre-registered and were looked at after the results were seen. They describe
this sample; they are not findings.

- **By year:** 2023 (24 trades) +70.8, 2024 +55.7, 2025 +48.0, 2026 -11.5 ticks per trade.
  2024 supplied 56% of total gross profit; 2026 so far is negative.
- **By month:** 21 of 37 months positive. The best month (2025-04) supplied 31% of the total.
  The worst month (2026-07) lost 8,816 ticks.
- **By weekday:** Thursday (+63.6) and Friday (+87.3) carried about 90% of the profit;
  Monday to Wednesday averaged +4 to +9 ticks.
- **By direction:** longs +25.5, shorts +42.5 ticks per trade.

The weekday pattern is the kind of result that appears by chance when many splits are examined.
It is not tested here. Testing it would need a new pre-registered hypothesis on data not used in
this project.

## Conclusion

H1 was not falsified on development data and was not confirmed on the holdout. The holdout mean was
positive and passed the 2-tick rule, but with t = 1.35, an interval that includes zero, and a 46.8%
chance of a zero-edge strategy passing, this is consistent with a small edge and equally consistent
with none. The pooled 10-year result is slightly stronger but rests mostly on development data and
falls below the threshold once realistic costs are included.

As a trading strategy it is not usable as tested: the median trade loses money, one contract had an
$80,135 drawdown in the holdout, and the profit is concentrated in a few months and one year.

The holdout has now been used. No further tests of H1 or its variants will be run on it.

## Files

- `results/H1_output_holdout.txt`: full script output
- `results/figures/h1_equity_holdout.png`: cumulative profit chart
- `results/H1_trades_holdout.csv`: every trade (not in git: contains licensed prices)
