# Final summary: NQ intraday opening range breakout research

**Status:** complete. No further tests will be run in this repository.
**Bottom line:** none of the five hypotheses was supported. The baseline strategy (H1) passed its
pre-registered holdout rule, but with t = 1.35 and an interval that includes zero. Under the
pre-registered wording it is **consistent with an edge, not confirmed.**

## What this project was

A pre-registered test of whether a simple 30-minute opening range breakout (ORB) on Nasdaq-100
futures (NQ) has an edge, and whether four filters or variations improve it.

Every hypothesis was written down, with its falsification rule, and committed before its
code was run. Each test was run once. Changes to a plan were recorded as dated amendments before
any run. The git history is the record that this was followed.

## Data

- NQ futures, 1-minute OHLCV bars, regular trading hours (09:30-16:00 ET), full sessions only.
- **Development:** 2016-11-28 to 2023-11-22, 1,742 sessions. Used for H1-H5.
- **Holdout:** 2023-11-27 to 2026-11-24, 746 sessions. Kept unseen until one H1 run on 2026-11-29.
- The price data is licensed and is not included in this repository.

## Results

| | Hypothesis | Data | Verdict                                                              | Details |
|---|---|---|----------------------------------------------------------------------|---|
| H1 | Baseline 30-minute ORB, 1R stop, exit at close, has a positive gross edge | Development | Not falsified (+15.12 ticks/trade, t = 1.75)                         | `results/H1_baseline_orb.md` |
| H1 | Same strategy, unchanged, on the holdout | Holdout | Consistent with an edge, not confirmed (+33.52 ticks/trade, t = 1.35) | `results/H1_holdout.md` |
| H2 | The 09:30 opening range beats ranges anchored at other times (09:45-13:00) | Development | Falsified (t = -0.28)                                                | `results/H2_random_anchor.md` |
| H3 | Narrow opening ranges (vs the previous 20 days) do better than wide ones | Development | Inconclusive (t = 0.94)                                              | `results/H3_volatility_range_width.md` |
| H4 | Trading only with the 200-day EMA trend improves H1 | Development | Inconclusive (t = 1.31)                                              | `results/H4_regime_filter.md` |
| H5 | High opening volume (vs the previous 20 days) does better than low | Development | Falsified (t = -1.63)                                                | `results/H5_relative_volume.md` |

H1 used a two-step rule: falsified in development if the mean was under 2 ticks per trade, then
confirmed only if the holdout mean was also at least 2 ticks. H3-H5 used a supported-only rule:
a filter counted only if it was supported, and "inconclusive" means neither supported nor falsified.

## H1 in detail

| | Development | Holdout | Pooled (extra reporting) |
|---|---|---|---|
| Trades | 1,734 | 742 | 2,476 |
| Mean gross ticks per trade | +15.12 | +33.52 | +20.64 |
| t-statistic | 1.75 | 1.35 | 2.15 |
| 95% interval (ticks) | -1.86 to +32.10 | -15.17 to +82.22 | +1.82 to +39.46 |
| Minimum detectable effect (ticks) | 24.26 | 69.56 | 26.90 |

- A strategy with no edge would pass the 2-tick holdout rule 46.8% of the time, so passing it is
  weak evidence.
- The pooled t of 2.15 is not treated as confirmation: 70% of it is development data, it was
  registered as extra reporting only, and it falls to about 1.94 after 2 ticks of costs per trade.
- In the holdout the median trade lost 41.5 ticks, one contract had an $80,135 drawdown, 2024
  supplied 56% of the profit, and 2026 was negative.

## Conclusion

Across five pre-registered tests, no hypothesis was supported. The baseline ORB may have a small
gross edge, but this data cannot distinguish it from no edge, and none of the tested filters
(opening anchor time, range width, trend regime, opening volume) produced a supported improvement.
The strategy is not usable as tested.

## What I learned

1. **Most tests were underpowered.** Trades in NQ vary by hundreds of ticks, so even 1,700 trades
   could only reliably detect edges of about 24 ticks or more. A "not significant" result here mostly means "not enough data", not "no edge".
2. **Planned power can be wrong.** The holdout plan used the development spread to estimate an
   MDE of about 37 ticks. The holdout spread was nearly double, giving an MDE of 69.6. Measuring
   results in R or percent rather than ticks would likely have kept the spread more stable as the
   price level of NQ rose.
3. **A pass rule needs a t requirement.** A rule based only on the mean (2 ticks) is passed by
   chance almost half the time. Future holdout rules should require t >= 2.
4. **Pre-registration worked.** It prevented changing rules after seeing results, and it made
   every verdict checkable from the git history.

## Limitations

- One instrument (NQ) and one strategy family (opening range breakout).
- Results are gross; net figures include slippage only, with no commission.
- 1-minute bars: when a bar touched both sides of the range, the day was skipped, since the order
  of the touches is unknown.
- The holdout is three years, and its volatility differed sharply from the development period.

## Reproducing

1. Get NQ 1-minute OHLCV data covering 2016-11-28 to 2026-11-24 and place it as described in
   `README.md`.
2. Run each script in `experiments/` with `python -m experiments.<name>`. Set `PERIOD` in
   `experiments/h1_baseline_orb.py` to choose development or holdout.
3. Run `python -m scripts.h1_combined` after both H1 runs for the Amendment 1 reporting.
