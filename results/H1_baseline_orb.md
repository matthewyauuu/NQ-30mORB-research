# H1 results: baseline 30-minute ORB on NQ

**Hypothesis:** [hypotheses/H1_baseline_orb.md](../hypotheses/H1_baseline_orb.md)

**Run on:** development period, 28 Nov 2016 – 22 Nov 2023 (1,742 full sessions)

**Date run:** 2026-11-27

**Full output:** [H1_output_development.txt](H1_output_development.txt)

**Chart:** [figures/h1_equity_development.png](figures/h1_equity_development.png)

---

## Verdict

| Test | Result |
|---|---|
| Falsification condition (mean gross edge < 2 ticks) | **Not falsified**: +15.12 ticks per trade |
| Statistical significance (t ≥ 2) | **Not significant**: t = 1.75 |
| Power | Minimum detectable effect 24.3 ticks; an edge smaller than this could not be reliably detected |
| Holdout | **Deferred** until H2 has been tested on development (see Amendment 1 in the hypothesis file) |

**In one line:** the rule made money on average over seven years, but not by enough to rule out luck, and most of the profit came from 2021–2023.

---

## Main numbers (gross, 1 NQ contract)

| Measure | Value |
|---|---|
| Trades | 1,734 (936 long, 798 short) |
| Exits | 1,053 at the close, 681 at the stop |
| Win rate | 44.6% |
| Mean per trade | +15.12 ticks (+$75.60) |
| Median per trade | −33.50 ticks |
| Standard deviation per trade | 360.72 ticks |
| t-statistic | 1.75 |
| Profit factor | 1.12 |
| Total | +$131,115 |
| Maximum drawdown | −$39,710 |
| Median opening range width (1R) | 60.75 points (243 ticks) |
| Approximate annualised Sharpe (one trade per day) | 0.67 |

### After costs

| Slippage per round trip | Mean per trade | t | Total |
|---|---|---|---|
| 0 ticks | +15.12 ticks | 1.75 | +$131,115 |
| 1 tick | +14.12 ticks | 1.63 | +$122,445 |
| 2 ticks | +13.12 ticks | 1.51 | +$113,775 |
| 4 ticks | +11.12 ticks | 1.28 | +$96,435 |

Costs are not the main problem here: the median range is about 243 ticks wide, so even 4 ticks of slippage is small relative to the size of a typical trade. The problem is noise (standard deviation): individual trades vary by about 360 ticks.

---

## How the profit is spread

### By year

| Year | Trades | Mean (ticks) | Total (ticks) |
|---|---|---|---|
| 2016 (Dec) | 24 | −7.2 | −174 |
| 2017 | 249 | −0.6 | −138 |
| 2018 | 247 | −0.5 | −113 |
| 2019 | 247 | +7.8 | +1,918 |
| 2020 | 247 | −14.9 | −3,686 |
| 2021 | 249 | +23.3 | +5,793 |
| 2022 | 249 | +59.6 | +14,844 |
| 2023 | 222 | +35.0 | +7,779 |

- **2022 alone supplied 57% of the total profit.** This is more than the pre-registered warning (one year above 50%).
- 2017–2018 were flat; 2020 lost money, driven by March 2020 (−6,036 ticks); 2021–2023 were strongly positive.
- 52 of 85 months were profitable.

### By direction and weekday (descriptive only)

- Both directions were positive: long +18.8, short +10.9 ticks per trade.
- Fridays had the highest average (+33.2 ticks) and Mondays the lowest (−0.9). This resembles the Friday effect in Subhani (2026), but it was not a pre-registered test and will **not** be used to fine-tune H1. If tested, it will be a new hypothesis.

---

## Interpretation

1. **Shape of the returns.** The median trade loses (−33.5 ticks) while the mean is positive (+15.1): many small losses and part-day exits, paid for by a minority of large trend days. However, this is the typical breakout profile.
2. **Time dependence.** The rule did barely anything in 2017–2018 and made most of its money in 2021–2023, especially in the high-volatility year 2022. This matches the published pattern: NQ ORB weak before about 2018 and stronger after (Elboim, 2026), profits concentrated in 2022 (Zarattini & Aziz replication), and profits concentrated in high-volatility periods (Fetna, 2026a).
3. **Not yet evidence of an edge.** t = 1.75 is below the pre-registered bar of t >= 2. With the observed spread of trades, seven years can only reliably detect an edge of about 24 ticks per trade (given by the MDE).
4. **Practical size.** A one-contract NQ drawdown of about −39,700 USD is far larger than any prop-firm evaluation limits. The same rule on MNQ (one tenth the size) would have had a drawdown of about −3,970 USD.

---

## Limitations

- One trade per day: 1,734 trades over seven years is still too few to detect edges below about 24 ticks.
- Strong dependence on one year (2022).
- Entries fill at the range edge on a touch with no slippage in the gross figures; slippage scenarios are reported above.
- Simulated fills only.

---

## Next steps

1. **H2: random-anchor control (development period).** Is the 09:30 range special, or would a 30-minute range at any time of day do as well? Fetna (2026a) found NQ's best opening-range result was matched by random anchors. The concentration of H1's profit in high-volatility years suggests the same may be true here.
2. **Possibly H3: volatility (development period).** Test whether the profit is concentrated in high-volatility regimes, using volatility measured only from past data.
3. **Holdout.** After H2 (and H3, if tested), run every hypothesis that survived development on the holdout (27 Nov 2023 – 24 Nov 2026) in a single, pre-registered confirmation step.
