"""
scripts/data_summary.py

Descriptive summary of the cleaned data, by period. Read-only: it runs no strategy and tests
no hypothesis. It produces:

    1. A table by period: sessions, bars, dropped days, mean daily range (ticks),
       mean and median opening-range width (ticks), mean daily volume.
    2. Evidence about contract rolls: the first prices in the file, and overnight gaps
       (yesterday's 15:59 close to today's 09:30 open) in roll weeks vs other days.

Run from the project root:
    python -m scripts.data_summary
"""
import contextlib
import io
import re

import numpy as np
import pandas as pd

from src.data import load_data

TICK_SIZE = 0.25
PERIODS = ["development", "holdout"]
ROLL_MONTHS = [3, 6, 9, 12]           # NQ contract months: March, June, September, December


def load_quietly(period):
    """Load one period and capture what the loader prints, so we can read its dropped-day count."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        rth = load_data(period=period)
    printed = buffer.getvalue()
    match = re.search(r"Days dropped[^:]*:\s*([\d,]+)", printed)
    dropped = int(match.group(1).replace(",", "")) if match else None
    return rth, dropped, printed


def daily_table(rth):
    """One row per session: range, opening-range width, volume, first open, last close."""
    day = rth.index.date
    daily = rth.groupby(day).agg(high=("high", "max"), low=("low", "min"),
                                 open=("open", "first"), close=("close", "last"),
                                 volume=("volume", "sum"))
    daily["range_ticks"] = (daily["high"] - daily["low"]) / TICK_SIZE

    # Opening range: the bars from 09:30 to 09:59 (the same 30 bars H1 uses)
    first = rth[(rth.index.hour == 9) & (rth.index.minute >= 30)]
    opening = first.groupby(first.index.date).agg(or_high=("high", "max"), or_low=("low", "min"))
    daily["or_width_ticks"] = (opening["or_high"] - opening["or_low"]) / TICK_SIZE
    daily.index = pd.to_datetime(daily.index)
    return daily


def summary_row(rth, daily, dropped):
    return {
        "sessions": len(daily),
        "bars": len(rth),
        "dropped days": dropped if dropped is not None else "see loader output",
        "mean daily range (ticks)": round(daily["range_ticks"].mean(), 1),
        "mean OR width (ticks)": round(daily["or_width_ticks"].mean(), 1),
        "median OR width (ticks)": round(daily["or_width_ticks"].median(), 1),
        "mean daily volume": round(daily["volume"].mean()),
        "first session": daily.index.min().date(),
        "last session": daily.index.max().date(),
    }


def roll_evidence(daily):
    """Overnight gaps in roll weeks vs other days.

    An unadjusted continuous series jumps on the roll day, because the new contract trades at a
    different price from the old one. NQ's next contract usually trades ABOVE the expiring one,
    so unadjusted rolls show up as positive gaps clustered in the second/third week of
    Mar/Jun/Sep/Dec. A back-adjusted series has those jumps removed.
    """
    gap = (daily["open"] - daily["close"].shift(1)) / TICK_SIZE
    pct = (daily["open"] / daily["close"].shift(1) - 1) * 100
    in_roll_window = daily.index.month.isin(ROLL_MONTHS) & (daily.index.day >= 7) & (daily.index.day <= 21)
    out = pd.DataFrame({"gap_ticks": gap, "gap_pct": pct, "roll_window": in_roll_window}).dropna()
    by_window = out.groupby("roll_window")["gap_pct"].agg(["count", "mean", "median"])
    by_window.index = by_window.index.map({False: "other days",
                                           True: "roll weeks (Mar/Jun/Sep/Dec, day 7-21)"})
    order = np.argsort(-out["gap_pct"].abs().to_numpy())[:15]
    largest = out.iloc[order]
    largest = largest.assign(weekday=largest.index.day_name())
    return by_window, largest


def main():
    rows, dailies = {}, []
    for period in PERIODS:
        rth, dropped, printed = load_quietly(period)
        print(f"--- loader output ({period}) ---")
        print(printed.strip())
        print()
        daily = daily_table(rth)
        rows[period] = summary_row(rth, daily, dropped)
        dailies.append(daily)

    print("=" * 72)
    print("DATA SUMMARY BY PERIOD (cleaned regular sessions, 09:30-15:59 ET)")
    print("=" * 72)
    print(pd.DataFrame(rows).to_string())

    allday = pd.concat(dailies).sort_index()
    allday = allday[~allday.index.duplicated()]
    print("\nFirst session in the file:", allday.index[0].date(),
          f" open {allday['open'].iloc[0]:,.2f}  close {allday['close'].iloc[0]:,.2f}")
    print("Compare with the actual NQ price on that date: if it matches, prices are NOT back-adjusted.")

    by_window, largest = roll_evidence(allday)
    print("\nOvernight gap (yesterday 15:59 close -> today 09:30 open), percent:")
    print(by_window.round(3).to_string())
    print("\n15 largest overnight gaps:")
    print(largest[["weekday", "gap_ticks", "gap_pct", "roll_window"]].round(2).to_string())


if __name__ == "__main__":
    main()
