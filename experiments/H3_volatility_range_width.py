"""
experiments/H3_volatility_range_width.py

Pre-registered in hypotheses/H3_volatility_range_width.md. Development period only.

Question: does the H1 opening range breakout do better on days when today's
opening range is narrow compared with the previous 20 sessions?

    ratio[t] = width[t] / mean(width over the previous 20 sessions)
    narrow: ratio < 1.0     wide: ratio >= 1.0

Primary test: mean gross R per trade (narrow) - mean gross R per trade (wide),
two-sample (Welch) t-statistic.
"""
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt


matplotlib.use('Agg')  # draw straight to a file, no window

from src.data import ROOT, load_data
from src.orb import run_orb
from src.stats import two_sample_test


# Settings
PERIOD = "development"
OR_START, OR_END = "09:30", "09:59"
EXIT_TIME = "15:59"
STOP_MULTIPLE = 1.0
LOOKBACK = 20
CUTOFF = 1.0
T_THRESHOLD = 2.0
BUCKET_EDGES = [0.0, 0.7, 0.9, 1.1, 1.4, np.inf]
BUCKET_LABELS = ["< 0.7", "0.7-0.9", "0.9-1.1", "1.1-1.4", ">= 1.4"]

if PERIOD != "development":
    raise SystemExit("H3 is pre-registered for the development period only. Do not run it on the "
                     "holdout.")

OUT_DIR = ROOT / "results"
FIG_DIR = OUT_DIR / "figures"
OUT_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(exist_ok=True)

output_lines = []


def out(text=""):
    """Print a line and keep it for the saved output file."""
    print(text)
    output_lines.append(text)


# Opening range width for every session, and ratio to the previous 20 sessions.
def daily_widths(rth):
    """One row per session: the 09:30-09:59 high, low and width in points.

    Built from the price data, not from the trades, so days with no trade still count
    in the 20 sessions average.
    """
    opening = rth.between_time(OR_START, OR_END)
    days = opening.groupby(opening.index.date).agg(or_high=("high", "max"), or_low=("low", "min"))
    days.index = pd.to_datetime(days.index)
    days.index.name = "date"
    days["width"] = days["or_high"] - days["or_low"]
    return days


def add_ratio(days):
    """ratio[t] = width[t] / mean(width[t-20] ... width[t-1]).

    .shift(1) moves every value down one row, so day t only sees days up to t-1.
    .rolling(20).mean() averages 20 values before day t.
    min_periods=LOOKBACK only produces a value if 20 sessions are present.
    The first 20 sessions have no full lookback and get Nan (warm-up sessions).
    """
    days = days.copy()
    days["prev_mean_width"] = days["width"].shift(1).rolling(LOOKBACK, min_periods=LOOKBACK).mean()
    days["ratio"] = days["width"] / days["prev_mean_width"]
    days["group"] = np.where(days["ratio"] < CUTOFF, "narrow", "wide")
    days.loc[days["ratio"].isna(), "group"] = "warm-up"
    return days


# Sanity checks
def run_checks(days, trades, used, res, narrow_r, wide_r):
    problems = []

    def check(ok, text):
        print(f"  [{'ok' if ok else 'FAIL'}] {text}")
        if not ok:
            problems.append(text)

    print("Sanity checks")

    # warm-up: exactly the first 20 sessions, and no missing ratio after that
    warm = days["ratio"].isna()
    check(warm.sum() == LOOKBACK and warm.iloc[:LOOKBACK].all() and not warm.iloc[LOOKBACK:].any(),
          f"exactly the first {LOOKBACK} sessions are warm-up, every later day has a ratio")

    # no lookahead: recalculate the ratio by hand for a few days using only earlier sessions
    widths = days["width"].to_numpy()
    sample_pos = [LOOKBACK, LOOKBACK + 1, len(days) // 2, len(days) - 1]
    by_hand_ok = True
    for pos in sample_pos:
        by_hand = widths[pos] / widths[pos - LOOKBACK:pos].mean()   # rows pos-20 ... pos-1
        if not np.isclose(by_hand, days["ratio"].iloc[pos]):
            by_hand_ok = False
    check(by_hand_ok, "ratio recalculated by hand from only the previous 20 sessions matches "
                      f"(days at positions {sample_pos})")

    # the range width the ratio uses must be the same width the trade used
    check(np.allclose(used["width"].to_numpy(), used["width_pts"].to_numpy()),
          "opening range width from the price data matches width_pts on every trade")

    # trades are the H1 trades exactly
    h1_file = OUT_DIR / "H1_trades_development.csv"
    if h1_file.exists():
        h1 = pd.read_csv(h1_file)
        h1_days = pd.to_datetime(h1["date"]).dt.strftime("%Y-%m-%d").to_numpy()
        now_days = trades["day"].dt.strftime("%Y-%m-%d").to_numpy()
        same = (len(h1) == len(trades) and (np.sort(h1_days) == np.sort(now_days)).all()
                and np.allclose(h1.sort_values("date")["gross_R"].to_numpy(float),
                                trades.sort_values("day")["gross_R"].to_numpy(float)))
        check(same, f"trades reproduce the H1 development trades exactly ({len(h1)} trades)")
    else:
        print("  [skipped] H1 regression check: results/H1_trades_development.csv not found")

    # every trade is either warm-up, narrow or wide, and the groups add up
    check(len(narrow_r) + len(wide_r) == len(used) and used["group"].isin(["narrow", "wide"]).all(),
          "narrow trades + wide trades = all trades used (warm-up trades removed)")

    # two-sample t matches a hand calculation
    se_hand = np.sqrt(narrow_r.var(ddof=1) / len(narrow_r) + wide_r.var(ddof=1) / len(wide_r))
    t_hand = (narrow_r.mean() - wide_r.mean()) / se_hand
    check(abs(res["t"] - t_hand) < 1e-9, "two-sample t-statistic matches a hand calculation")

    if problems:
        raise SystemExit("\nStopping: a sanity check failed, so no results are shown.\n"
                         + "\n".join(f" - {p}" for p in problems))
    print()


# Chart
def draw_chart(buckets, path):
    surface, ink, ink2, grid = "#ffffff", "#191919", "#666666", "#e6e6e6"
    narrow_col, wide_col = "#257de0", "#b8b8b8"

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=surface)
    ax.set_facecolor(surface)
    x = np.arange(len(buckets))
    colors = [narrow_col if lab in ("< 0.7", "0.7-0.9") else wide_col for lab in buckets.index]
    ax.bar(x, buckets["mean_R"], width=0.6, color=colors, zorder=2)
    ax.errorbar(x, buckets["mean_R"], yerr=1.96 * buckets["se"], fmt="none",
                ecolor=ink2, elinewidth=1, capsize=3, zorder=3)
    ax.axhline(0, color=ink2, linewidth=1, zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{lab}\n({n} trades)" for lab, n in zip(buckets.index, buckets["trades"])],
                       fontsize=9, color=ink2)
    ax.tick_params(axis="y", labelsize=9, labelcolor=ink2, length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Mean gross R per trade", color=ink2, fontsize=9)
    ax.set_xlabel(f"Opening range width / mean of previous {LOOKBACK} sessions", color=ink2,
                  fontsize=9)
    ax.yaxis.grid(True, color=grid, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.margins(y=0.12)

    ax.set_title("H3: mean R per trade by relative opening range width (development)",
                 loc="left", fontsize=12, color=ink, pad=14)
    fig.text(0.01, 0.01, "Blue: narrower than recent average (ratio < 1). Note the 0.9-1.1 bucket "
                         "straddles the cut-off. Whiskers: 95% interval. Gross of costs.",
             fontsize=8, color=ink2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150, facecolor=surface)
    plt.close(fig)


def group_row(g):
    """Summary numbers for one group of trades."""
    return {
        "trades": len(g),
        "mean_R": g["gross_R"].mean(),
        "se": g["gross_R"].std(ddof=1) / np.sqrt(len(g)) if len(g) > 1 else np.nan,
        "mean_ticks": g["gross_ticks"].mean(),
        "win_rate_pct": 100 * (g["gross_R"] > 0).mean(),
        "mean_width_pts": g["width_pts"].mean(),
    }


# Main
def main():
    rth = load_data(period=PERIOD)

    days = add_ratio(daily_widths(rth))

    trades, skipped = run_orb(rth, or_start=OR_START, or_end=OR_END,
                              stop_multiple=STOP_MULTIPLE, exit_time=EXIT_TIME)
    trades = trades.copy()
    trades["day"] = pd.to_datetime(trades["date"]).dt.normalize()

    # attach each trade's ratio and group (match on the date)
    merged = trades.merge(days[["width", "ratio", "group"]], left_on="day", right_index=True,
                          how="left")
    used = merged[merged["group"] != "warm-up"].copy()

    narrow_r = used.loc[used["group"] == "narrow", "gross_R"]
    wide_r = used.loc[used["group"] == "wide", "gross_R"]
    res = two_sample_test(narrow_r, wide_r)  # a = narrow group, b = wide group

    print()
    run_checks(days, trades, used, res, narrow_r, wide_r)

    n_sessions = len(days)
    n_warm = int((days["group"] == "warm-up").sum())
    after_warm = days[days["group"] != "warm-up"]
    n_narrow_days = int((after_warm["group"] == "narrow").sum())
    n_wide_days = int((after_warm["group"] == "wide").sum())
    n_warm_trades = int((merged["group"] == "warm-up").sum())
    no_trade_days = len(after_warm) - len(used)  # includes skipped days

    out(f"H3 volatility (range width) | period: {PERIOD} | sessions: {n_sessions}")
    out(f"H1 rule ({OR_START}-{OR_END} range, exit {EXIT_TIME}, stop {STOP_MULTIPLE:g}R)"
        f", gross of costs")
    out(f"ratio = opening range width / mean width of previous {LOOKBACK} sessions; "
        f"narrow if ratio < {CUTOFF:g}")
    out("")
    out("COUNTS")
    out(f"  warm-up sessions excluded : {n_warm} ({n_warm_trades} trades removed)")
    out(f"  sessions used             : {len(after_warm)} (narrow {n_narrow_days}, wide {n_wide_days})")
    out(f"  trades used               : {len(used)} (narrow {len(narrow_r)}, wide {len(wide_r)})")
    out(f"  sessions with no trade    : {no_trade_days} (of which skipped, both edges on one bar, "
        f"over the whole period: {skipped})")
    out("")

    groups = pd.DataFrame({"narrow": group_row(used[used["group"] == "narrow"]),
                           "wide": group_row(used[used["group"] == "wide"])}).T
    groups["trades"] = groups["trades"].astype(int)
    out("BY GROUP (descriptive)")
    out(groups.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")

    used["bucket"] = pd.cut(used["ratio"], bins=BUCKET_EDGES, labels=BUCKET_LABELS, right=False)
    buckets = pd.DataFrame({lab: group_row(used[used["bucket"] == lab]) for lab in BUCKET_LABELS}).T
    buckets["trades"] = buckets["trades"].astype(int)
    buckets.index.name = "ratio bucket"
    out("BY RATIO BUCKET (descriptive, not the verdict)")
    out(buckets.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")

    out("PRIMARY TEST: mean gross R per trade, narrow minus wide (two-sample, Welch)")
    out(f"   narrow mean R       : {res['mean_a']:+.4f}  ({res['n_a']} trades)")
    out(f"   wide mean R         : {res['mean_b']:+.4f}  ({res['n_b']} trades)")
    out(f"   difference          : {res['diff']:+.4f} R per trade")
    out(f"   standard error      : {res['se']:.4f}")
    out(f"   t-statistic         : {res['t']:+.2f} (threshold {T_THRESHOLD:g})")
    out(f"   95% interval        : {res['ci_low']:+.4f} to {res['ci_high']:+.4f} R per trade")
    out(f"   MDE (80% power)     : {res['mde']:.4f} R per trade")
    out("")

    if res["diff"] <= 0:
        verdict = ("FALSIFIED: narrow-range days did not do better than wide-range days "
                   "(difference is 0R or below).")
    elif res["t"] >= T_THRESHOLD:
        verdict = ("SUPPORTED: the difference is above 0R and t >= threshold. Narrow-range days "
                   "looked better in this sample. Not confirmed until it survives the holdout.")
    else:
        verdict = ("INCONCLUSIVE: the difference is above 0R but t is below the threshold.")
    out(f"VERDICT: {verdict}")
    out(f"  A true difference above {res['ci_high']:+.4f} R per trade is unlikely given this data.")
    if res["t"] < T_THRESHOLD and res["diff"] < res["mde"]:
        out(f"  Note: the difference is below the MDE ({res['mde']:.4f}), so this test is "
            f"underpowered for differences that small.")
    out("")
    out("Reading rule: SUPPORTED means looked better in this sample, never confirmed.")

    # ---- save ----
    (OUT_DIR / f"H3_output_{PERIOD}.txt").write_text("\n".join(output_lines) + "\n",
                                                     encoding="utf-8")
    used.drop(columns=["bucket"]).to_csv(OUT_DIR / f"H3_trades_{PERIOD}.csv", index=False)
    draw_chart(buckets, FIG_DIR / f"h3_mean_R_by_ratio_{PERIOD}.png")
    print()
    print(f"Saved: results/H3_output_{PERIOD}.txt, results/H3_trades_{PERIOD}.csv, "
          f"results/figures/h3_mean_R_by_ratio_{PERIOD}.png")


if __name__ == "__main__":
    main()
