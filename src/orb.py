"""
src/orb.py

The opening range breakout (ORB) rule, applied to NQ 1-minute bars.

THE RULE:
    1. Opening range = high and low of the 'or_minutes' bars starting at 'or_start'.
       Range width W = high - low. W is 1R (risk on the trade)
    2. After the range, the first bar that trades above the range high -> long, below the range low
       -> short. At most one trade per day.
       If one bar breaks BOTH sides, the day is skipped.
    3. Entry = a resting stop order at the range edge on both sides. If the bar opens past the edge,
       we fill at that bar's open instead.
    4. Stop = 'stop_multiple' range widths from the entry price. It never moves.
    5. Exit = the stop, or the close of the last bar of the day.
"""

import pandas as pd


# NQ contract details
TICK_SIZE = 0.25
POINT_VALUE = 20.0


def range_end(or_start, minutes=30):
    """Time of the last bar of a range that starts at or_start and lasts 'minutes' bars.
    range_end("09:30")->"09:59"; range_end("11:15")->"11:44"."""
    start = pd.Timestamp("2000-01-01 " + or_start)
    return (start + pd.Timedelta(minutes=minutes - 1)).strftime("%H:%M")


def trade_one_day(day, or_start="09:30", or_end="09:59", stop_multiple=1.0, exit_time="15:59"):
    """
    Apply the ORB rule to one day.

    day = that day's regular-hours bars, with times as the index

    Returns one of:
        None -> no trade (price never left the range)
        {"date": ..., "skipped": ...} -> both sides broken on one bar
        {"date": ..., "direction": ..., "gross_ticks": ..., ...} -> a trade
    """
    # opening range
    opening = day.between_time(or_start, or_end)
    after = day[day.index > opening.index[-1]]
    after = after[after.index.strftime("%H:%M") <= exit_time]
    if after.empty:
        return None

    or_high = opening["high"].max()
    or_low = opening["low"].min()
    width = or_high - or_low
    if width <= 0:
        return None

    # Plain arrays: much faster to loop over than .iloc
    opens = after["open"].to_numpy()
    highs = after["high"].to_numpy()
    lows = after["low"].to_numpy()
    closes = after["close"].to_numpy()
    times = after.index

    # Finding the first entry bar
    entry_i = None
    for i in range(len(after)):
        broke_up = highs[i] >= or_high
        broke_down = lows[i] <= or_low
        if broke_up and broke_down:
            return {"date": day.index[0].date(), "skipped": "broke both sides on one bar"}
        if broke_up or broke_down:
            entry_i = i
            direction = 1 if broke_up else -1
            break
    if entry_i is None:
        return None

    if direction == 1:
        entry = max(or_high, opens[entry_i])
    else:
        entry = min(or_low, opens[entry_i])
    stop = entry - direction * stop_multiple * width

    # walk forward bar by bar until stop or end of day
    exit_price, exit_reason, exit_j = None, None, None
    for j in range(entry_i, len(after)):
        if direction == 1:
            if opens[j] <= stop and j > entry_i:
                exit_price, exit_reason = opens[j], "stop (gap)"
            elif lows[j] <= stop:
                exit_price, exit_reason = stop, "stop"
        else:
            if opens[j] >= stop and j > entry_i:
                exit_price, exit_reason = opens[j], "stop (gap)"
            elif highs[j] >= stop:
                exit_price, exit_reason = stop, "stop"
        if exit_price is not None:
            exit_j = j
            break

    if exit_price is None:
        exit_price, exit_reason, exit_j = closes[-1], "close", len(after) - 1

    points = direction * (exit_price - entry)
    return {
        "date": day.index[0].date(),
        "weekday": day.index[0].day_name(),
        "or_start": or_start,
        "direction": "long" if direction == 1 else "short",
        "or_high": or_high,
        "or_low": or_low,
        "width_pts": width,
        "entry_time": after.index[entry_i].strftime("%H:%M"),
        "entry": entry,
        "stop": stop,
        "exit_time": times[exit_j].strftime("%H:%M"),
        "exit": exit_price,
        "exit_reason": exit_reason,
        "gross_pts": points,
        "gross_ticks": points / TICK_SIZE,
        "gross_R": points / width,
    }


def run_orb(rth, or_start="09:30", or_end="09:59", stop_multiple=1.0, exit_time="15:59"):
    """
    Apply the ORB rule to EVERY day in rth

    Returns (trades, skipped):
        trades = DataFrame, one row per trade
        skipped = number of days skipped because one bar broke both sides
    """
    # rth.groupby(rth.index.date) returns in the format of group's name (date), group's rows (
    # day's 390 bars)
    results = [trade_one_day(day, or_start, or_end, stop_multiple, exit_time) for _, day in
               rth.groupby(rth.index.date)]
    results = [r for r in results if r is not None]

    skipped = len([r for r in results if "skipped" in r])
    trades = pd.DataFrame([r for r in results if "skipped" not in r])
    return trades, skipped


# Self test
if __name__ == "__main__":
    def make_day(date, prices_after_range):
        """
        A fake day. Opening range (09:30-09:59): 30 bars with high 110 and low 100.
        Then one bar per price in prices_after_range: each bar moves from the previous
        price to the next one. After that, flat until the close.
        """
        times = pd.date_range(f"{date} 09:30", periods=390, freq="1min", tz="America/New_York")
        rows = [(105, 110, 100, 105)] * 30
        price = 105
        for p in prices_after_range:
            rows.append((price, max(price, p), min(price, p), p))
            price = p
        while len(rows) < 390:
            rows.append((price, price, price, price))
        return pd.DataFrame(rows, index=times, columns=["open", "high", "low", "close"])

    def summary(t):
        """The parts of a trade we check."""
        if t is None or "skipped" in t:
            return t
        return (t["direction"], float(t["entry"]), float(t["stop"]), float(t["exit"]),
                t["exit_reason"], round(float(t["gross_R"]), 2))

    def check(name, got, expected):
        ok = got == expected
        print(f"{'OK  ' if ok else 'FAIL'} {name}")
        if not ok:
            print(f"       got:      {got}")
            print(f"       expected: {expected}")
        return ok

    results = []

    # Day 1: rises through 110 at 10:01 and keeps going to 130 -> long from 110, exit 130 at close (+2R)
    results.append(check("Day 1: long, held to close",
                         summary(trade_one_day(make_day("2026-03-02", [108, 112, 120, 130]))),
                         ("long", 110, 100, 130, "close", 2.0)))

    # Day 2: breaks up to 111, then falls to 95 -> long from 110, stopped at 100 (-1R)
    results.append(check("Day 2: long, stopped out",
                         summary(trade_one_day(make_day("2026-03-03", [111, 105, 95]))),
                         ("long", 110, 100, 100, "stop", -1.0)))

    # Day 3: falls through 100 and keeps going to 80 -> short from 100, exit 80 at close (+2R)
    results.append(check("Day 3: short, held to close",
                         summary(trade_one_day(make_day("2026-03-04", [102, 99, 90, 80]))),
                         ("short", 100, 110, 80, "close", 2.0)))

    # Day 4: breaks down to 99, then rallies to 115 -> short from 100, stopped at 110 (-1R)
    results.append(check("Day 4: short, stopped out",
                         summary(trade_one_day(make_day("2026-03-05", [99, 105, 115]))),
                         ("short", 100, 110, 110, "stop", -1.0)))

    # Day 5: TOUCH rule. Price reaches exactly 110 (never above), then falls back to 104.
    # The buy stop at 110 fills -> long from 110, exit 104 at close (-0.6R).
    results.append(check("Day 5: touch of the range high counts as entry",
                         summary(trade_one_day(make_day("2026-03-06", [110, 104]))),
                         ("long", 110, 100, 104, "close", -0.6)))

    # Day 6: GAP entry. Dip to 103, then the 10:05 bar opens at 115 -> long at 115, stop 105.
    # The earlier dip happened BEFORE the entry, so it must not stop the trade. Exit 117 (+0.2R).
    day6 = make_day("2026-03-09", [103, 108, 108, 108, 108])
    day6.iloc[35] = [115, 118, 114, 117]
    day6.iloc[36:] = [[117, 117, 117, 117]] * (390 - 36)
    results.append(check("Day 6: gap entry; earlier dip must not stop it",
                         summary(trade_one_day(day6)),
                         ("long", 115, 105, 117, "close", 0.2)))

    # Day 7: price never leaves the range -> no trade
    results.append(check("Day 7: stays inside the range -> no trade",
                         summary(trade_one_day(make_day("2026-03-10", [104, 106, 103]))),
                         None))

    # Day 8: EXIT TIME. Long from 110, price reaches 130, then from 12:30 it collapses to 90.
    # With exit_time="12:29" the trade exits at 130 before the collapse (+2R).
    # With the default exit at 15:59, the 12:30 bar OPENS at 90, already past the stop at 100,
    # so the pessimistic gap rule exits at that open: 90 (-2R).
    day8 = make_day("2026-03-11", [112, 120, 130])
    day8.iloc[180:] = [[90, 90, 90, 90]] * (390 - 180)          # position 180 = 12:30
    results.append(check("Day 8a: exit_time 12:29 exits before the collapse",
                         summary(trade_one_day(day8, exit_time="12:29")),
                         ("long", 110, 100, 130, "close", 2.0)))
    results.append(check("Day 8b: default exit (15:59) is stopped by the collapse",
                         summary(trade_one_day(day8)),
                         ("long", 110, 100, 90, "stop (gap)", -2.0)))
    t8 = trade_one_day(day8, exit_time="12:29")
    results.append(check("Day 8c: exit happens at 12:29", t8["exit_time"], "12:29"))

    # Day 9: OTHER ANCHOR. Flat at 150 until 10:59; range 11:00-11:29 has high 160, low 140;
    # then price rises through 160 to 175. Anchored at 11:00: long from 160, stop 140,
    # exit 175 at 13:59 -> +15 points = +0.75R. Anchored at 09:30 the range is flat (width 0) -> no trade.
    times9 = pd.date_range("2026-03-12 09:30", periods=390, freq="1min", tz="America/New_York")
    rows9 = [(150, 150, 150, 150)] * 90 + [(150, 160, 140, 150)] * 30
    price = 150
    for p in [158, 163, 175]:
        rows9.append((price, max(price, p), min(price, p), p))
        price = p
    rows9 += [(175, 175, 175, 175)] * (390 - len(rows9))
    day9 = pd.DataFrame(rows9, index=times9, columns=["open", "high", "low", "close"])
    results.append(check("Day 9a: range anchored at 11:00",
                         summary(trade_one_day(day9, "11:00", range_end("11:00"), exit_time="13:59")),
                         ("long", 160, 140, 175, "close", 0.75)))
    results.append(check("Day 9b: same day anchored at 09:30 -> flat range, no trade",
                         summary(trade_one_day(day9)), None))

    # range_end helper
    results.append(check("range_end('09:30') = '09:59'", range_end("09:30"), "09:59"))
    results.append(check("range_end('11:15') = '11:44'", range_end("11:15"), "11:44"))

    print(f"\n{sum(results)} of {len(results)} checks passed")
