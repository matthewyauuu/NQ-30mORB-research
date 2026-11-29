# H4 results: does a 200-day EMA regime filter give the ORB an edge?

**Verdict (development): INCONCLUSIVE.** The filtered strategy cleared the 2-tick bar but not t >= 2.0, and the filter itself added nothing over H1.

| | |
|---|---|
| Pre-registration | [hypotheses/H4_regime_filter.md](../hypotheses/H4_regime_filter.md) |
| Script | `experiments/h4_regime_filter.py` |
| Run date | 2026-11-29 (single run) |
| Period | Development only, 2016-11-28 to 2023-11-22, 1,742 sessions (200 warm-up excluded) |
| Holdout | Not used |
| Raw output | [results/H4_output_development.txt](H4_output_development.txt) |

## Setup

H1 rule unchanged, gross of costs. Regime at 10:00: 09:59 close vs the 200-day EMA of daily closes as of the previous session. Up: keep only longs. Down: keep only shorts. Primary: mean gross ticks per kept trade (falsified below 2 ticks; supported at or above 2 ticks with t >= 2.0). Secondary: with-regime minus against-regime mean R (two-sample).

## Sanity checks

All 5 passed before any result was printed: 200 warm-up sessions, EMA recalculated by hand from earlier closes only, exact reproduction of the 1,734 H1 development trades, kept + removed + equal = H1 trades after warm-up, t matches a hand calculation.

## Counts

1,542 sessions used (up 1,208, down 334, equal 0). 1,534 H1 trades after warm-up: 818 kept, 716 removed.

## Primary test

| Measure | Value |
|---|---|
| Kept trades | 818 |
| Mean gross ticks per trade | +16.58 (mean gross R +0.0484, reported only) |
| Standard error | 12.70 ticks |
| t-statistic | +1.31 (threshold 2.0) |
| 95% interval | -8.30 to +41.47 ticks |
| MDE (80% power) | 35.57 ticks |

The mean is above 2 ticks but t < 2.0, so by the pre-registered rule the verdict is **inconclusive**.

## Secondary test

| | With regime | Against regime | Difference | t | 95% interval |
|---|---|---|---|---|---|
| Mean R per trade | +0.0484 | +0.0623 | -0.0139 | -0.23 | -0.133 to +0.105 |
| Mean ticks per trade | +16.58 | +18.11 | -1.53 | -0.08 | -40.1 to +37.1 |

The filter does not add anything: with-regime trades did not beat against-regime trades. The primary result is therefore not attributable to the filter.

## How to read this

- Can't conclude an edge: t = 1.31 is below 2, and 0 is inside the interval (-8.3 to +41.5 ticks).
- A meaningful edge is not ruled out. The MDE (35.6 ticks) lies inside the interval, so the test can't rule out an edge; the interval tops out at about +41 ticks per trade.
- Filtering removed 716 of 1,534 trades and left the average essentially unchanged (H1 over the same sessions: 17.30 ticks, 0.0549R; H4: 16.58 ticks, 0.0484R).

## Descriptive output (not part of the verdict)

| Direction | Regime | Trades | Mean ticks | Mean R | Win rate % |
|---|---|---|---|---|---|
| long | down | 171 | 41.87 | 0.0769 | 48.5 |
| long | up | 656 | 15.00 | 0.0529 | 48.6 |
| short | down | 162 | 23.00 | 0.0303 | 44.4 |
| short | up | 545 | 10.66 | 0.0578 | 41.1 |

The regime was "up" on most days (a rising market), so the kept trades are mostly longs. The two kept cells (long/up, short/down) do not agree, so there is no consistent directional pattern. The highest cell (long in a down regime, the trade the filter removes) was not a pre-registered test, is noisy, and is not used to claim anything.

## Limitations

- Underpowered (MDE inside the interval); only more independent data would help.
- Fewer trades than H1, and 200 warm-up sessions removed.
- Gross only, no costs.
- One EMA length and one comparison price, fixed in advance.
- Fourth hypothesis on the same development data, which raises the chance of a lucky pass across the project; none passed.

## Next steps

- H4 is not supported, so by its pre-registration it does not go to the holdout.
- H1 is the only hypothesis not falsified, so under the pre-registered rules it is the only one sent to the holdout (not as "supported": its development result is not significant).
