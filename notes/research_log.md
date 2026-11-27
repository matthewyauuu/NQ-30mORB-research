# Research log

A dated diary of what was tried, decided and learned. Newest entries at the bottom.
Every variant tested is recorded here, including the ones that failed.

---

## 2026-11

- **2026-11-26:** Chose the opening range breakout for the first hypothesis after reading 11 papers
  (see `papers.md`). Changed the entry rule to a **touch** of the range edge, to match real resting
  stop orders, before anything was committed or run.
- **2026-11-27:** Obtained 10 years of NQ data (Nov 2016 – Nov 2026) as two vendor files; joined them
  with `scripts/combine_csv.py`. Data checks passed: time zone correct, prices on the 0.25 tick grid,
  no duplicates, no contract-roll jumps inside regular hours.
- **2026-11-27:** Split the data before any results: development to 26 Nov 2023, holdout from 27 Nov 2023.
- **2026-11-27:** Pre-registered and committed H1 (baseline 30-minute ORB).
- **2026-11-27:** Ran H1 on development: +15.1 ticks per trade, t = 1.75, MDE 24.3 ticks.
  Not falsified, not significant. 2022 supplied 57% of the profit; 2017–2018 flat; 2020 negative.
  Fridays highest (+33 ticks), noted but **not** acted on (descriptive only).
- **2026-11-27:** Amendment 1 to H1: the 2-tick holdout rule would be passed by a zero-edge strategy
  about 44% of the time, so extra reporting was added. Holdout deferred until H2 is tested.
- **2026-11-27:** Designed H2 (random-anchor control): 30-minute ranges at 09:30 and every 15 minutes
  from 09:45 to 13:00, each with a 150-minute trading window; results in R; compared day by day.
- **2026-11-27:** Rewrote `src/orb.py` for speed and added `exit_time`. Reran H1 on development as a
  regression check: output identical.
