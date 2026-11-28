"""
experiments/H2_random_anchor.py

Pre-registered in hypotheses/H2_random_anchor.md. Development period only.

Question: is the 09:30 anchor better than the same ORB built at other times?

For each of 15 anchors (09:30, 09:45, ... 13:00) we run the H1 rule on a 30-minute range with a
fixed 150-minute trading window, record the gross result in R for every day (0R when there is no
trade), and test the paired daily difference:

    D[t] = R[09:30, t] - mean(R[the other 14 anchors, t])
"""
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt

from src.data import ROOT, load_data
from src.orb import range_end, run_orb
from src.stats import min_detectable_effect, t_stat


# Settings
PERIOD = "development"
OPEN_ANCHOR = "09:30"
FIRST_ANCHOR_MIN = 9 * 60 + 30
LAST_ANCHOR_MIN = 13 * 60
ANCHOR_STEP_MIN = 15
RANGE_MINUTES = 30
WINDOW_MINUTES = 150
STOP_MULTIPLE = 1.0
T_THRESHOLD = 2.0
LAST_BAR = "15:59"

if PERIOD != "development":
    raise SystemExit("H2 is pre-registered for the development period only. Do not run it on the"
                     " holdout.")


def minutes_to_hhmm(m):
    """570 -> '09:30'"""
    return f"{m // 60:02d}:{m % 60:02d}"


def hhmm_to_minutes(s):
    """'09:30' -> 570"""
    return int(s[:2]) * 60 + int(s[3:5])


def hhmm(x):
    """Turn a time stored as text, a time object or a Timestamp into 'HH:MM'."""
    if hasattr(x, "strftime"):
        return x.strftime("%H:%M")
    return str(x)[:5]


# 15 anchors
ANCHORS = [minutes_to_hhmm(m) for m in range(FIRST_ANCHOR_MIN, LAST_ANCHOR_MIN + 1,
                                             ANCHOR_STEP_MIN)]

OUT_DIR = ROOT / "results"
FIG_DIR = OUT_DIR / "figures"
OUT_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(exist_ok=True)

# Everything printed is collected and saved to text file
output_lines = []


def out(text=""):
    """Print every line and save to output_lines"""
    print(text)
    output_lines.append(text)


# Run the ORB for one anchor
def run_anchor(rth, anchor, exit_time=None):
    """Run the H1 rule for anchor: 30-minute range, then a 150-minute window.

    range_end("09:30", 30) -> "09:59"   (last bar of range)
    range_end("09:30", 180) -> "12:29"  (last bar of range + window)
    """
    or_end = range_end(anchor, RANGE_MINUTES)
    if exit_time is None:
        exit_time = range_end(anchor, RANGE_MINUTES + WINDOW_MINUTES)
    trades, skipped = run_orb(rth, or_start=anchor, or_end=or_end, stop_multiple=STOP_MULTIPLE,
                              exit_time=exit_time)
    return trades, skipped, exit_time


# Build the day-by-anchor table of R
def daily_r_table(rth):
    """Rows = days, columns = anchors, value = that day's gross R (0 if no trade)."""
    days = pd.DatetimeIndex(pd.to_datetime(sorted(set(rth.index.date))), name="date")
    table = pd.DataFrame(0.0, index=days, columns=ANCHORS)
    info = {}
    for anchor in ANCHORS:
        trades, skipped, window_end = run_anchor(rth, anchor)
        info[anchor] = {"trades": trades, "skipped": skipped, "window_end": window_end}
        if len(trades) > 0:
            by_day = trades.copy()
            by_day["day"] = pd.to_datetime(by_day["date"]).dt.normalize()
            by_day = by_day.set_index("day")["gross_R"]
            table.loc[by_day.index, anchor] = by_day.to_numpy(dtype=float)
    return table, info


# Chart of mean R per day by anchor
def draw_chart(summary, path):
    """Draw a bar chart summary and save to path"""
    surface, ink, ink2, grid = "#ffffff", "#191919", "#666666", "#e6e6e6"
    accent, neutral = "#257de0", "#b8b8b8"

    fig, ax = plt.subplots(figsize=(10, 5), facecolor=surface)
    ax.set_facecolor(surface)

    x = np.arange(len(summary))
    colors = [accent if a == OPEN_ANCHOR else neutral for a in summary.index]
    ax.bar(x, summary["mean_R_per_day"], width=0.6, color=colors, zorder=2)
    ax.errorbar(x, summary["mean_R_per_day"], yerr=1.96 * summary["se"], fmt="none",
                ecolor=ink2, elinewidth=1, capsize=3, zorder=3)
    ax.axhline(0, color=ink2, linewidth=1, zorder=3) # horizontal line at zero

    ax.set_xticks(x)
    ax.set_xticklabels(summary.index, rotation=45, ha="right", fontsize=9, color=ink2)
    ax.tick_params(axis="y", labelsize=9, labelcolor=ink2, length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Mean gross R per day (no-trade days count as 0)", color=ink2, fontsize=9)
    ax.set_xlabel("Anchor (start of the 30-minute range)", color=ink2, fontsize=9)
    ax.yaxis.grid(True, color=grid, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)

    # Labeling highlighted bar (09:30 anchor)
    i = list(summary.index).index(OPEN_ANCHOR)
    v = summary.loc[OPEN_ANCHOR, "mean_R_per_day"]
    top = v + 1.96 * summary.loc[OPEN_ANCHOR, "se"]
    ax.annotate(f"09:30: {v:+.3f} R", xy=(i, top), xytext=(0, 8),
                textcoords="offset points", ha="center", fontsize=10, color=ink, fontweight="bold")
    ax.margins(y=0.12)

    ax.set_title("H2: mean R per day by ORB anchor (development period)", loc="left",
                 fontsize=12, color=ink, pad=14)
    fig.text(0.01, 0.01,
             f"Whiskers: 95% interval (1.96 standard errors). Same {WINDOW_MINUTES}-minute window for every "
             "anchor. Gross of costs.", fontsize=8, color=ink2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150, facecolor=surface)
    plt.close(fig)


# Checks
def run_checks(rth, table, info, d, se_d, t, mde):
    """Runs the checks for this script. This script stops when any of these checks fail,
    and there will be no results shown if it fails."""
    problems = []

    def check(ok, text):
        print(f"  [{'ok' if ok else 'FAIL'}] {text}")
        if not ok:
            problems.append(text)

    print("Sanity checks")
    check(len(ANCHORS) == 15 and ANCHORS[0] == "09:30" and ANCHORS[-1] == "13:00",
          "15 anchors from 09:30 to 13:00")

    n_days = len(set(rth.index.date))
    check(len(table) == n_days and table.index.is_unique and not table.isna().any().any(),
          f"one row per development day ({n_days}), same days for every anchor, no missing values")

    bad_window, bad_order, bad_dupes = [], [], []
    for anchor in ANCHORS:
        tr = info[anchor]["trades"]
        range_last = range_end(anchor, RANGE_MINUTES)
        window_last = info[anchor]["window_end"]
        # the window must be exactly 150 minutes after the range and end by 15:59
        if hhmm_to_minutes(window_last) - hhmm_to_minutes(range_last) != WINDOW_MINUTES \
                or window_last > LAST_BAR:
            bad_window.append(anchor)
        if len(tr) == 0:
            continue
        entry = tr["entry_time"].map(hhmm)
        exit_ = tr["exit_time"].map(hhmm)
        if not ((exit_ <= window_last).all() and (exit_ <= LAST_BAR).all()):
            bad_window.append(anchor)
        if not ((exit_ >= entry).all() and (entry > range_last).all()):
            bad_order.append(anchor)
        if not tr["date"].is_unique:
            bad_dupes.append(anchor)
    check(not bad_window, "every window is 150 minutes and every exit is at or before 15:59"
          + (f" (problem anchors: {sorted(set(bad_window))})" if bad_window else ""))
    check(not bad_order, "every entry is after its range and every exit is at or after its entry"
          + (f" (problem anchors: {sorted(set(bad_order))})" if bad_order else ""))
    check(not bad_dupes, "no anchor has two trades on the same day"
          + (f" (problem anchors: {sorted(set(bad_dupes))})" if bad_dupes else ""))

    # the t-stat and MDE from stats.py must match a hand calculation
    check(abs(t - d.mean() / se_d) < 1e-6, "t-statistic matches mean / standard error")
    check(abs(mde - 2.8 * se_d) <= 0.01 * abs(mde), "MDE is about 2.8 x standard error")

    # regression check: 09:30 with a 15:59 exit must reproduce the H1 trades exactly
    h1_file = ROOT / "results" / "H1_trades_development.csv"
    if h1_file.exists():
        now, _, _ = run_anchor(rth, OPEN_ANCHOR, exit_time=LAST_BAR)
        h1 = pd.read_csv(h1_file)
        now = now.assign(day=pd.to_datetime(now["date"]).dt.strftime("%Y-%m-%d")).sort_values("day")
        h1 = h1.assign(day=pd.to_datetime(h1["date"]).dt.strftime("%Y-%m-%d")).sort_values("day")
        same = (len(now) == len(h1)
                and (now["day"].to_numpy() == h1["day"].to_numpy()).all()
                and np.allclose(now["gross_R"].to_numpy(float), h1["gross_R"].to_numpy(float)))
        check(same, f"09:30 with a 15:59 exit reproduces the H1 trades exactly ({len(h1)} trades)")
    else:
        print("  [skipped] H1 regression check: results/H1_trades_development.csv not found "
              "(not a failure, but run H1 first if you want this check)")

    if problems:
        raise SystemExit("\nStopping: a sanity check failed, so no results are shown.\n"
                         + "\n".join(f" - {p}" for p in problems))
    print()


# Main
def main():
    rth = load_data(period=PERIOD)
    table, info = daily_r_table(rth)
    n_days = len(table)

    others_mean = table.drop(columns=OPEN_ANCHOR).mean(axis=1)
    d = table[OPEN_ANCHOR] - others_mean
    mean_d = d.mean()
    se_d = d.std(ddof=1) / np.sqrt(n_days)
    t = t_stat(d)
    mde = min_detectable_effect(d)

    print()
    run_checks(rth, table, info, d, se_d, t, mde)

    # Per-anchor summary
    # mean_R_per_day takes into account the no-trades day (0R)
    # mean_R_per_trade leaves no-trades day out
    rows = []
    for anchor in ANCHORS:
        tr = info[anchor]["trades"]
        r = table[anchor]
        rows.append({
            "anchor": anchor,
            "window_end": info[anchor]["window_end"],
            "trades": len(tr),
            "skipped": info[anchor]["skipped"],
            "trade_pct_of_days": 100 * len(tr) / n_days,
            "mean_R_per_day": r.mean(),
            "se": r.std(ddof=1) / np.sqrt(n_days),
            "mean_R_per_trade": tr["gross_R"].mean() if len(tr) else np.nan,
        })
    summary = pd.DataFrame(rows).set_index("anchor")
    summary["rank"] = summary["mean_R_per_day"].rank(ascending=False, method="min").astype(int)
    open_rank = int(summary.loc[OPEN_ANCHOR, "rank"])

    out(f"H2 random-anchor control | period: {PERIOD} | days: {n_days} | anchors: {len(ANCHORS)}")
    out(f"Range {RANGE_MINUTES} min, window {WINDOW_MINUTES} min, stop {STOP_MULTIPLE:g}R, "
        f"gross of costs")
    out("")
    out("MEAN R BY ANCHOR (descriptive, not the verdict)")
    out(summary.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")
    out(f"The 09:30 anchor ranks {open_rank} of {len(ANCHORS)} by mean R per day. "
        f"(If 09:30 anchor has no special effect, it would rank first about once "
        f"in {len(ANCHORS)} times).")
    out("")
    out("PRIMARY TEST: paired daily difference D = R[09:30] - mean R[other 14 anchors]")
    out(f"   mean D          : {mean_d:+.4f} R per day")
    out(f"   standard error  : {se_d:.4f}")
    out(f"   t-statistic     : {t:+.2f} (threshold {T_THRESHOLD})")
    out(f"   MDE (80% power) : {mde:.4f} R per day")
    out("")

    if mean_d <= 0:
        verdict = ("FALSIFIED: the 09:30 anchor is no better than the other anchors (mean D is "
                   "0R or below).")
    elif t >= T_THRESHOLD:
        verdict = ("SUPPORTED: mean D is above 0R and t >= threshold. The 09:30 anchor looked"
                   " better in this sample. Not confirmed until it survives the holdout.")
    else:
        verdict = ("INCONCLUSIVE: mean D is above 0R but t is below the threshold. Consistent"
                   " with the 09:30 anchor being no different than the other anchors.")
    out(f"VERDICT: {verdict}")
    if t < T_THRESHOLD and mean_d < mde:
        out(f" Note: mean D is below the MDE ({mde:.4f}), so this test is underpowered. It cannot"
            f" separate 'no effect' from 'small effect'.")
    out("")
    out("Reading rule: SUPPORTED means looks good in this sample, never confirmed.")
    out("Falsified or inconclusive leads to H3 (volatility measured only from past data.)")

    # Saving outputs
    (OUT_DIR / f"H2_output_{PERIOD}.txt").write_text("\n".join(output_lines) + "\n",
                                                     encoding="utf-8")
    summary.to_csv(OUT_DIR / f"H2_by_anchor_{PERIOD}.csv")
    table.to_csv(OUT_DIR / f"H2_by_day_R_{PERIOD}.csv")
    draw_chart(summary, FIG_DIR / f"h2_mean_R_by_anchor_{PERIOD}.png")
    print()
    print(f"Saved: results/H2_output_{PERIOD}.txt, results/H2_by_anchor_{PERIOD}.csv, "
          f"results/H2_by_day_R_{PERIOD}.csv, results/figures/h2_mean_R_by_anchor_{PERIOD}.png")


if __name__ == "__main__":
    main()
