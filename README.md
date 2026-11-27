# nq-intraday-research
Pre-registered falsification tests of intraday strategies on NQ futures (1-minute data) in Python

The aim is to test simple, published ideas honestly: write each hypothesis and its failure condition down before running it, include realistic trading frictions, report results whether they pass or fail, and state what the sample can and cannot detect.

Each row links to the hypothesis file (written before testing) and, once run, to the results file (written after).

## Status

| ID | Hypothesis | Pre-registered | Development (2016-11 – 2023-11) | Holdout (2023-11 – 2026-11) |
|----|-----------|----------------|------------------|--------------|
| H1 | A 30-minute opening range breakout (1R stop, exit at close) has a positive gross edge on NQ | [hypotheses/H1_baseline_orb.md](hypotheses/H1_baseline_orb.md) | Pending | Not run |

Each row links to the hypothesis file (written before testing) and, once run, to the results file (written after).
The holdout is run only for hypotheses that survive the development test; "Not run" there means it has not been looked at.


# Method

**Pre-registration**

For every hypothesis:

1. The rule, data, statistics and the falsification condition are written in hypotheses/ and commited before any code is run on the data.
2. The experiment is run once, as written.
3. The output, the verdict and the limitations go in results/

Hypothesis files are never edited after testing. Git commit timestamps show that each rule was fixed before its result was seen.

**Statistics reported for every test**
- Mean, median and standard deviation of profit per trade, in NQ ticks and in R (multiples of initial risk)
- Win rate and profit factor
- t-statistic of the mean: a threshold determined by simulating a distribution of profit per trade from a no-edge strategy (|t| ≥ 2 as the minimum)
- Minimum detectable effect: smallest true edge the sample could detect with 80% power at a 5% alpha. A result that is not significant is reported as underpowered rather than no edge when the MDE is alrger than any edge worth trading.
- Maximum drawdown, and results by direction, weekyday and month


# Data
Not included in this repository. The market data is licensed from a commercial vendor and cannot be redistributed.

- Instrument: NQ (E-mini Nasdaq-100 futures), continuous contract
- Bar size: 1 minute, OHLCV plus number of trades
- Period: 26 November 2025 to 23 November 2025
- Timestamps: UTC in the file; converted to New York time (handles daylight saving)
- Session used: Regular hours, 09:30-15:59 New York time

Cleaning (in src/data.py):
- Only days with all 390 regular-hours bars are kept. This removes US holidays with an early 13:00 futures close and half-days with a 13:15 close.
- No duplicate timestamps or impossible bars (high below low) were found
- The largest bar-to-bar price jumps all occur at the 18:00 session reopen, never inside regular hours, so they cannot affect trades that open and close within one session.

To run the code, place the CSV in data/ with the file name set in src/data.py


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
