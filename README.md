# nq-intraday-research
Pre-registered falsification tests of intraday strategies on NQ futures (1-minute data) in Python

The aim is to test simple, published ideas honestly: write each hypothesis and its failure condition down before running it, include realistic trading frictions, report results whether they pass or fail, and state what the sample can and cannot detect.

Each row links to the hypothesis file (written before testing) and, once run, to the results file (written after).

**Project complete.** See [SUMMARY.md](SUMMARY.md) for the final results and conclusions.

## Status

| Hypothesis | Question | Status                                       | Result                                                                                                                                                                                       |
|---|---|----------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| [H1: baseline ORB](hypotheses/H1_baseline_orb.md) | Does a 30-minute opening range breakout on NQ have a positive gross edge? | Development done; not falsified; holdout ran | Development: Not falsified, not significant (t = 1.75), Holdout: Not confirmed (t = 1.35). [Development results](results/H1_baseline_orb.md) [Holdout results](results/H1_holdout.md)        |
| [H2: random-anchor control](hypotheses/H2_random_anchor.md) | Is the 09:30 opening range better than the same ORB built at other times of day? | Development done; falsified                  | 09:30 not better than the other 14 anchors: mean difference −0.0065R/day, t = −0.28, ranks 11 of 15. An advantage above about 0.04R/day is ruled out. [Results](results/H2_random_anchor.md) |
| [H3: volatility (range width)](hypotheses/H3_volatility_range_width.md) | Does the 09:30 ORB do better when the opening range is narrow compared with the previous 20 sessions? | Development done; inconclusive               | Narrow minus wide = +0.053R per trade, t = 0.94. 95% interval −0.058 to +0.163R, so a meaningful advantage is not ruled out (underpowered). [Results](results/H3_volatility_range_width.md)  |
| [H4: regime filter](hypotheses/H4_regime_filter.md) | Does the 09:30 ORB have an edge when it only trades in the direction of the 200-day EMA? | Development done; inconclusive               | Filtered trades: +16.6 ticks per trade, t = 1.31. The filter added nothing over H1 (with minus against = −0.014R, t = −0.23). [Results](results/H4_regime_filter.md)                         |
| [H5: relative volume](hypotheses/H5_relative_volume.md) | Does the 09:30 ORB do better when opening-range volume is high compared with the previous 20 sessions? | Development done; falsified                  | High minus low = −0.094R per trade, t = −1.63. Interval −0.207 to +0.019R, so an advantage as large as the MDE is ruled out. [Results](results/H5_relative_volume.md)                        |

No hypothesis has been supported on the development data. The holdout period (from 2023-11-27) has not been used. Under the pre-registered rules, H1 is the only hypothesis not falsified, so it is the only one sent to the holdout (H2 and H5 are falsified; H3 and H4 would go only if supported). The holdout will be run once, under a plan committed beforehand.

Each row links to the hypothesis file (written before testing) and, once run, to the results file (written after).
The holdout is run only for hypotheses that survive the development test, and is looked at once for all of them together.


# Method

### Pre-registration

For every hypothesis:

1. The rule, the data, the statistics and the **falsification condition** are written in `hypotheses/` and committed **before** any code is run on the data.
2. The experiment is run once, as written, on the **development** period (27 Nov 2016 – 26 Nov 2023).
3. If the hypothesis is falsified there, it stops. The holdout is not used.
4. If it survives, it is run once more, unchanged, on the **holdout** period (27 Nov 2023 – 24 Nov 2026) to confirm it. This run may be deferred so that the holdout is opened only once, for all hypotheses that survive development.
5. The output, the verdict and the limitations go in `results/`.

Hypothesis files are never edited after testing. Any change is added as a dated **Amendment** with the reason. Git commit timestamps show that each rule was fixed before its result was seen.

**Statistics reported for every test**
- Mean, median and standard deviation of profit per trade, in NQ ticks and in R (multiples of initial risk)
- Win rate and profit factor
- t-statistic of the mean: a threshold determined by simulating a distribution of profit per trade from a no-edge strategy (|t| ≥ 2 as the minimum)
- Minimum detectable effect: smallest true edge the sample could detect with 80% power at a 5% alpha. A result that is not significant is reported as underpowered rather than no edge when the MDE is alrger than any edge worth trading.
- Maximum drawdown, and results by direction, weekyday and month


# Data
Price data is not included in this repository. The market data is licensed from a commercial vendor and cannot be redistributed.

- Instrument: NQ (E-mini Nasdaq-100 futures), continuous contract
- Bar size: 1 minute, OHLCV plus number of trades
- Period: 27 November 2016 to 24 November 2026 (about 10 years)
- Development/Holdout: Development 27 Nov 2016 – 26 Nov 2023; Holdout 27 Nov 2023 – 24 Nov 2026 (used to confirm results)
- Timestamps: UTC in the file; converted to New York time (handles daylight saving)
- Session used: Regular hours, 09:30-15:59 New York time

Cleaning (in src/data.py):
- Only days with all 390 regular-hours bars are kept. This removes US holidays with an early 13:00 futures close and half-days with a 13:15 close.
- No duplicate timestamps or impossible bars (high below low) were found
- The largest bar-to-bar price jumps all occur at the 18:00 session reopen, never inside regular hours, so they cannot affect trades that open and close within one session.

To repoduce the results you need NQ (Nasdaq-100 futures) 1-minute OHLCV bars covering 2016-11-27 to 2026-11-24, from any data vendor.

1. Save the file as 'data/NASDAQ100_futures_1m_2016-11-27_2026-11-27.csv' (the 'data/' folder is git-ignored.)
2. File needs the columns [date, open, high, low, close, volume]
3. Run the scripts as described with your data.


# Limitations
- **One trade per day at most.** About 1.700 development trades and 750 holdout trades; small edges may still be undetectable, so the minimum detectable effect is reported with every result.
- **Little data before 2018.** Published work suggests NQ opening range breakout results differ before and after about 2018; this sample has only about one year before it.
- **Continuous contract**. Contract rolls appear as price jumps between sessions. Anything using the previous day's prices (overnight gap, previous close) needs roll-aware handling.
- **Simulated fills**. No queue position, partial fills or latency are modelled. It assumes that the fills are at the desired price of entry.

# References
- Elboim, A. (2026). Risk Normalization Does Not Imply Scale Invariance: Costs, Harmonic Width, and Eligibility in Futures Trading Rules. SSRN 7388259.
- Fetna, M. (2026). Opening-Range Breakout Does Not Survive Trading Costs: A Pre-Registered 225-Cell Study on Sixteen Years of Futures Data. SSRN 7428398.
- Mesfin, M. (2026). Structural Limits of OHLCV-Based Intraday Momentum Signals in MNQ Futures: A Systematic Falsification Study. SSRN 6709401.
- Pineda, M. (2026). Anatomy of the Retest in the QQQ Opening Range Breakout. SSRN 6745958.
- Subhani, S. A. (2026). Opening-range breakouts on Fridays: a search-aware replication and stress test. SSRN 7589980.
- Zarattini, C., & Aziz, A. (2023). Can Day Trading Really Be Profitable? Evidence of Sustainable Long-term Profits from Opening Range Breakout (ORB) Day Trading Strategy vs. Benchmark in the US Stock Market. SSRN 4416622.
- Zarattini, C., Barbon, A., & Aziz, A. (2024). A Profitable Day Trading Strategy For The U.S. Equity Market. SSRN 4729284.
