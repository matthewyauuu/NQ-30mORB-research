# Paper notes: opening range breakout (ORB)

Papers read while choosing the first hypotheses. Summaries are my own reading; check the original before quoting a number.
Links go to SSRN. PDFs are not stored in this repository.

**Decision key:** Include = basis for a hypothesis · Maybe = one useful idea or method · Exclude = not usable for this project

---

## Summary

| Paper | Data | Main finding | Decision |
|---|---|---|---|
| Subhani (2026) | QQQ 1-min, 2018–2026 | 30-min ORB positive on Fridays only; loses significance when charged for every backtest run | Include |
| Fetna (2026a) | 9 futures, 1-min, 2010–2026 | No ORB variant survives costs; NQ strongest but its best cell fails a random-anchor control | Include |
| Elboim (2026) | NQ, ES 1-min, 2011–2023 | NQ ORB negative 2011–2017, positive from 2018; costs fall hardest on narrow ranges | Include |
| Zarattini & Aziz (2023) | QQQ 1-min, 2016–2023 | 5-min ORB strongly profitable before slippage | Include (replicate, don't trust) |
| Mesfin (2026) | MNQ 5-min, 2021–2025 | ORB and other OHLCV signals fail out of sample with realistic costs | Maybe |
| Pineda (2026) | QQQ 1-min, 2017–2024 | Fast retests of the broken level continue more often than slow ones | Maybe |
| Zarattini, Barbon & Aziz (2024) | 7,000 US stocks, 2016–2023 | ORB works on "stocks in play" selected by relative volume | Maybe |
| Ladia (2026) | YM futures, 2023–2026 | Short-side opening reversal, linked to 0DTE hedging | Exclude |
| Wijesinghe (2026) | SPY 5-min, 2024–2026 | ORB loses after realistic costs | Exclude |
| Arias (2026) | Methodology | Validation framework; NQ ORB used as a case study | Exclude |
| Fetna (2026b) | Methodology | How to keep a verifiable record of research claims | Exclude (process reference) |

---

## What the papers say together

1. **Costs decide the result.** Gross edges are a few ticks at most. Report edges in ticks, not only in R.
2. **NQ results change around 2018.** Negative before, positive after (Elboim; Fetna; Arias). Zarattini's profits are concentrated in 2022. One year of recent data cannot test this.
3. **The edge may be volatility, not the open.** NQ profits sit mostly in high-volatility days, and ranges anchored at random times did as well as the open (Fetna).
4. **R units mislead on narrow-range days.** A fixed cost in dollars is cost ÷ width in R, so narrow ranges look best before costs and worst after (Elboim; Subhani; Fetna).

---

## Include

### Subhani, S. A. (2026). *Opening-range breakouts on Fridays: a search-aware replication and stress test.*
[SSRN 7589980](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7589980)

- **Data:** QQQ and SPY 1-minute, May 2018 – June 2026, regular hours. 16 other instruments for replication.
- **Rule:** 30-minute range. Resting stop at the edge (triggers on a trade beyond the edge, fills at the edge or the gap open). Stop 1 range width away. Exit at stop or close. No target.
- **Costs:** 0.02% of notional per round trip, from a real fill.
- **Results:** Fridays only: +0.338R per trade on the test period, +0.209R over 366 walk-forward trades. The other weekdays sit around zero. Works across range lengths of 15–60 minutes and stops of 0.5–1.5 widths. Narrow-range days earn most in R.
- **Caution:** deflated Sharpe 0.999 counting only the variants tried before choosing Friday, but 0.19–0.47 counting every backtest the project ran. The test period was looked at during design.
- **Use:** closest paper to this project; fully specified rule. Basis for H1 (all weekdays). The Friday result is a lesson in search bias.

### Fetna, M. (2026a). *Opening-Range Breakout Does Not Survive Trading Costs: A Pre-Registered 225-Cell Study on Sixteen Years of Futures Data.*
[SSRN 7428398](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7428398)

- **Data:** NQ, ES, RTY, YM, gold, silver, copper, crude oil, natural gas; 1-minute bars, 2010–2026.
- **Design:** 225 variants (instrument × anchor × range length × rule), all fixed before any profit was computed. Verdicts at $25 per round trip. A negative verdict counts only if the minimum detectable effect is at most $25; otherwise "underpowered".
- **Results:** 0 positive cells. Gross, the grid made +$1.57M; at $25 per round trip, −$6.49M. Median gross edge −0.01 ticks per trade.
- **NQ:** the strongest instrument. Its best cell (60-minute range from the 18:00 Globex open) lost to the same rule anchored at random hours. Profits concentrated in the top third of days by realised volatility.
- **Use:** the most rigorous paper here. Source of the random-anchor control (H2) and of the "underpowered vs negative" reporting standard.

### Elboim, A. (2026). *Risk Normalization Does Not Imply Scale Invariance: Costs, Harmonic Width, and Eligibility in Futures Trading Rules.*
[SSRN 7388259](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7388259)

- **Data:** NQ and ES 1-minute, 2011–2023.
- **Rule:** 09:30–09:59 range; entry from 10:00 on the first break; stop 1R; target +1.5R; exit 13:59.
- **Costs:** $4 per round trip (commission only; less than one NQ tick of spread).
- **Results (NQ, net per trade):** 2011–2017 −0.044R; 2018–2019 +0.011R; 2020–2021 +0.053R; 2022–2023 +0.071R. The author notes the change is not statistically reliable.
- **Key idea:** a fixed cost of $X per trade equals X ÷ width in R units, so costs fall hardest on narrow-range days.
- **Use:** evidence of a regime change; reason to report edges in ticks.

### Zarattini, C., & Aziz, A. (2023). *Can Day Trading Really Be Profitable? Evidence of Sustainable Long-term Profits from Opening Range Breakout (ORB) Day Trading Strategy vs. Benchmark in the US Stock Market.*
[SSRN 4416622](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4416622)

- **Data:** QQQ 1-minute, 2016 – February 2023.
- **Rule:** direction of the first 5-minute candle; entry at the second candle's open; stop at the first candle's low/high; target 10R or exit at close; 1% risk per trade.
- **Results:** +675% total, Sharpe 1.12, win rate 24%, about +0.13R per trade.
- **Caution:** no slippage. An open replication (Brusco, 2023, cited by Fetna) finds profit falls to zero at about 2 cents per share of entry slippage, with 2022 supplying most of the profit. The headline "ATR stop" variant was chosen from a grid on the same data.
- **Use:** the canonical baseline; worth replicating on QQQ as a coding exercise.

---

## Maybe

### Mesfin, M. (2026). *Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures: A Systematic Falsification Study.*
[SSRN 6709401](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6709401)

- **Data:** MNQ 5-minute, 2021–2025, walk-forward.
- **Costs:** 2 MNQ points per round trip (about 8 ticks; harsh).
- **Results:** every ORB variant failed (range 09:30–09:55, exit after a fixed number of bars). Best: long-only with a 75-minute hold, +2.82 points net, t = 0.88. Near-miss: gap-continuation short (+14.5 points net, t = 1.46, 35 out-of-sample trades).
- **Lesson:** in Asia-session breakouts the move happens inside the signal bar, so entering at the next bar's open catches the reversal.
- **Caution:** the author's "positive control" signals have look-ahead problems.
- **Use:** NQ-specific negative evidence and a testing template.

### Pineda, M. (2026). *Anatomy of the Retest in the QQQ Opening Range Breakout.*
[SSRN 6745958](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6745958)

- **Data:** QQQ 1-minute, 2017–2024; 15-minute range.
- **Results:** 68% of first breakouts return to the broken level within 120 minutes. Retests within 10 minutes lead to continuation 69% of the time; after 60 minutes, 26%.
- **Caution:** descriptive only: no costs, no trading rule, no multiple-testing correction. "Continuation" and "failure" are not symmetric outcomes, so the percentages are not a payoff. Misquotes Zarattini's Sharpe as above 2.0 (it was 1.12).
- **Use:** possible later hypothesis (H6): enter on a fast retest with a fixed target and stop.

### Zarattini, C., Barbon, A., & Aziz, A. (2024). *A Profitable Day Trading Strategy For The U.S. Equity Market.*
[SSRN 4729284](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284)

- **Data:** about 7,000 US stocks, 2016–2023.
- **Results:** unfiltered Sharpe 0.48. Trading only the top 20 "stocks in play" (opening volume at least 100% above normal) gives Sharpe 2.81. 5-minute ranges did best; 30- and 60-minute ranges poorly.
- **Caution:** commission only, no slippage.
- **Use:** the stock selection does not apply to one instrument, but the relative volume filter does: compare NQ's opening-range volume with its 14-day average for the same minutes (possible H5).

---

## Exclude

### Ladia, L. (2026). *Opening-Range Reversal in Dow Jones Futures: Evidence Consistent with 0DTE Hedging Pressure.*
[SSRN 7124578](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7124578)

- YM futures, 194 trades, 2023–2026. Short-side fade of early upside moves; 59.8% win rate at 1:1, before costs. Entries at 9:35–9:49 did best.
- Rules withheld, results gross, regime date chosen after looking, author trades the strategy. The idea (0DTE hedging) links to a later research direction but would need an independent rule.

### Wijesinghe, U. (2026). *Do Simple Technical Trading Rules Survive Realistic Costs? Walk-Forward, Deflated-Sharpe and Monte-Carlo Evidence from 30 Years of Equity-Index Data.*
[SSRN 6977700](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6977700)

- ORB on SPY 5-minute data (June 2024 – June 2026) lost −19.1% after spread and slippage. Only two years of intraday data, CFD cost model. Adds nothing Fetna (2026a) does not do better.

### Arias, I. (2026). *Audit-Grade Pre-Validation of Trading Strategies: Five Contributions to the López de Prado Stack.*
[SSRN 7308022](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7308022)

- Methodology paper from a commercial validation service. NQ ORB is a case study but its rules are not given. Its subperiod Sharpe ratios for NQ ORB (2015–2025: −1.15, 0.16, −0.28, 1.25, 1.15) match the early-negative, late-positive pattern.

### Fetna, M. (2026b). *A Machine-Verified Claims Ledger for Trading-Strategy Research.*
[SSRN 7428478](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7428478)

- About research process, not a strategy. Useful ideas: fix the test plan before seeing results, check power before calling a result negative, and always compare against a simple random version of the rule.
