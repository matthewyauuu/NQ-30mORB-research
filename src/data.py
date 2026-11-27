"""
src/data.py

Loads the NQ 1-minute data and returns clean, full regular-hours sessions

Every experiment uses it like this:
    from src.data import load_data
    rth = load_data()
"""

from pathlib import Path

import pandas as pd


# ---------------------------------------------------------------------------
# WHERE THE DATA IS
# ---------------------------------------------------------------------------
# ROOT = top folder of the project (nq-intraday-research)
# __file__ is this file (src/data.py) ; .parents[1] goes up two levels
ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "NASDAQ100_futures_1m_2016-11-27_2026-11-27.csv"

# ---------------------------------------------------------------------------
# SESSION SETTINGS
# ---------------------------------------------------------------------------
TIMEZONE_IN_FILE = "UTC"  # the timestamps inside the data file are UTC
TIMEZONE = "America/New_York"  # this repository works in NY time
RTH_START = "09:30"  # first regular-hours trading bar
RTH_END = "15:59"  # last regular-hours trading bar
BARS_PER_FULL_DAY = 390  # 09:30 to 15:59 = 6.5 hours x 60 minutes = 390 1m bars
TICK_SIZE = 0.25

# ---------------------------------------------------------------------------
# HOLDOUT (fixed before any results were seen: never move this date)
# ---------------------------------------------------------------------------
# Days from this date onward are the HOLDOUT. Hypotheses are developed and tested on the
# DEVELOPMENT period first; the holdout is only used once, to confirm a result.
HOLDOUT_START = "2023-11-27"


def load_raw(path=DATA_FILE):
    """Read the CSV and return ALL bars (the full 23-hour futures session) in New York Time"""
    df = pd.read_csv(path, parse_dates=["time"], index_col="time").sort_index()
    df.index = df.index.tz_localize(TIMEZONE_IN_FILE).tz_convert(TIMEZONE)
    return df


def load_data(path=DATA_FILE, verbose=True, period="all"):
    """
    Return only regular-hour bars on full trading days.

    Days with fewer than 390 bars (US holidays with an early 13:00 close, half-days with a 13:15
    close, or days with missing data are removed.)

    period = "all"          every full day
             "development"  days before HOLDOUT_START
             "holdout"      days from HOLDOUT_START onward (used once, for confirmation)

    verbose=True reports what was loaded and which days were dropped.
    """
    if period not in ("all", "development", "holdout"):
        raise ValueError(f"period must be 'all', 'development', or 'holdout'")

    df = load_raw(path)

    rth = df.between_time(RTH_START, RTH_END)
    bars_per_day = rth.groupby(rth.index.date).size()

    full_days = bars_per_day[bars_per_day == BARS_PER_FULL_DAY].index
    dropped = bars_per_day[bars_per_day != BARS_PER_FULL_DAY].index

    holdout_start = pd.Timestamp(HOLDOUT_START).date()
    if period == "development":
        full_days = [d for d in full_days if d < holdout_start]
    elif period == "holdout":
        full_days = [d for d in full_days if d >= holdout_start]

    rth = rth[pd.Index(rth.index.date).isin(full_days)]

    if verbose:
        print(f"File: {Path(path).name}")
        print(
            f"Loaded {len(df):,} bars from {df.index.min():%Y-%m-%d} to {df.index.max():%Y-%m-%d}")
        print(f"Full regular sessions kept: {len(full_days)} ({len(rth):,} bars)")
        print(f"Days dropped (not 390 bars): {len(dropped)}")
        print(f"Period: {period} -> {len(full_days)} full sessions ({len(rth):,} bars)" +
              (f", {rth.index.min():%Y-%m-%d} to {rth.index.max():%Y-%m-%d}" if len(rth) else ""))

    return rth


# Self-test for the data, see if there are missing data or error within the data
if __name__ == "__main__":
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)

    df = load_raw()
    rth = load_data()

    # 1. Time zone: the busiest minutes should be 09:30 and 15:59 (the open and the close)
    avg_vol = rth.groupby(rth.index.strftime("%H:%M"))["volume"].mean()
    print("\nBusiest minutes (should include 09:30 and 15:59):")
    print(avg_vol.sort_values(ascending=False).head(3).round(0).to_string())

    # 2. Prices on the 0.25 tick grid. If not, the vendor may have ratio-adjusted the
    #    continuous contract, and tick-based results would be wrong.
    off_grid = (rth[["open", "high", "low", "close"]] % TICK_SIZE != 0).any(axis=1)
    print(f"\nBars with prices off the 0.25 grid: {off_grid.sum()}  (should be 0)")

    # 3. Basic errors
    print(f"Duplicate timestamps: {df.index.duplicated().sum()}  (should be 0)")
    print(f"Bars with high below low: {(df['high'] < df['low']).sum()}  (should be 0)")

    # 4. Big jumps INSIDE regular hours (a contract roll mid-session would create fake breakouts)
    same_day = pd.Series(rth.index.date, index=rth.index)
    jump = (rth["open"] - rth["close"].shift(1)).abs()
    jump = jump[same_day == same_day.shift(1)]             # ignore the gap from one day to the next
    print("\nBiggest bar-to-bar jumps inside regular hours (look for anything over ~100 points):")
    print(jump.sort_values(ascending=False).head(5).to_string())

    # 5. Full sessions per year (a normal year has about 245-250)
    days = pd.Series(sorted(set(rth.index.date)))
    print("\nFull sessions per year:")
    print(days.groupby(pd.to_datetime(days).dt.year).size().to_string())

    # 6. The split
    dev = load_data(period="development", verbose=False)
    hold = load_data(period="holdout", verbose=False)
    print(f"\nDevelopment: {len(set(dev.index.date))} days   Holdout: {len(set(hold.index.date))} "
          f"days (holdout starts {HOLDOUT_START})")
