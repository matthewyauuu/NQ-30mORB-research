"""
experiments/H5_relative_volume.py

Pre-registered in hypotheses/H5_relative_volume.md. Development period only.

Question: does the H1 opening range breakotu do better on days when opening-range volume is high
compared with the previous 20 sessions?

    vol_ratio[t] = opening volume[t] / mean(opening volume over the previous 20 sessions)
    high: vol_ratio >= 1.0  low: vol_ratio < 1.0

Primary test: mean gross R per trade (high) - mean gross R per trade (low), two-sample (Welch).
"""
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("Agg")

from src.data import ROOT, load_data
from src.orb import run_orb
from src.stats import min_detectable_effect, t_stat, two_sample_test

# Settings
PERIOD = "development"
OR_START, OR_END = "09:30", "09:59"
LOOKBACK = 20
CUTOFF = 1.0
BARS_IN_RANGE = 30
T_THRESHOLD = 2.0
BUCKET_EDGES = [0.0, 0.7, 1.0, 1.4, np.inf]
BUCKET_LABELS = ["< 0.7", "0.7-1.0", "1.0-1.4", ">= 1.4"]

if PERIOD != "development":
    raise SystemExit("H5 is pre-registered for the development period only. Do not run it on"
                     " holdout.")

OUT_DIR = ROOT / "results"
FIG_DIR = OUT_DIR / "figures"
OUT_DIR.mkdir(exist_ok=True)
FIG_DIR.mkdir(exist_ok=True)
output_lines = []


def out(text=""):
    """Print a line and keep it for the saved output file."""
    print(text)
    output_lines.append(text)


# One row per session with opening volume, width, and both ratios
def daily_opening(rth):
    """Opening range (09:30-09:59) volume, high, low, and bar count for every session.

    Built from price data, not from trades, so days with no trade still count in the 20-session
    average.
    """
    opening = rth.between_time(OR_START, OR_END)
    days = opening.groupby(opening.index.date).agg(or_high=("high", "max"), or_low=("low", "min"),
                                                   volume=("volume", "sum"),
                                                   bars=("volume", "size"))
    days.index = pd.to_datetime(days.index)
    days.index.name = "date"
    days["width"] = days["or_high"] - days["or_low"]

    prev_vol = days["volume"].shift(1).rolling(LOOKBACK, min_periods=LOOKBACK).mean()
    prev_width = days["width"].shift(1).rolling(LOOKBACK, min_periods=LOOKBACK).mean()
    days["vol_ratio"] = days["volume"] / prev_vol
    days["width_ratio"] = days["width"] / prev_width

    days["group"] = np.where(days["vol_ratio"] >= CUTOFF, "high", "low")
    days.loc[days["vol_ratio"].isna(), "group"] = "warm-up"
    days["range_group"] = np.where(days["width_ratio"] < 1.0, "narrow", "wide")
    return days


def group_row(g):
    """Summary numbers for one group of trades."""
    return {
        "trades": len(g),
        "mean_R": g["gross_R"].mean(),
        "se_R": g["gross_R"].std(ddof=1) / np.sqrt(len(g)) if len(g) > 1 else np.nan,
        "mean_ticks": g["gross_ticks"].mean(),
        "win_rate_pct": 100 * (g["gross_R"] > 0).mean() if len(g) else np.nan,
    }


# Checks
def run_checks(days, trades, used, res, high_r, low_r):
    problems = []

    def check(ok, text):
        print(f"  [{'ok' if ok else 'FAIL'}] {text}")
        if not ok:
            problems.append(text)

    print("Sanity checks")

    warm = days["vol_ratio"].isna()
    check(warm.sum() == LOOKBACK and warm.iloc[:LOOKBACK].all() and not warm.iloc[LOOKBACK:].any(),
          f"exactly the first {LOOKBACK} sessions are warm-up, every later day has a vol_ratio")

    check((days["bars"] == BARS_IN_RANGE).all() and (days["volume"] > 0).all(),
          f"every opening range has {BARS_IN_RANGE} bars and positive total volume")

    vols = days["volume"].to_numpy(dtype=float)
    sample_pos = [LOOKBACK, LOOKBACK + 1, len(days) // 2, len(days) - 1]
    check(all(np.isclose(vols[p] / vols[p - LOOKBACK:p].mean(), days["vol_ratio"].iloc[p])
              for p in sample_pos),
          f"vol_ratio recalculated by hand from only the previous {LOOKBACK} sessions matches "
          f"(days at positions {sample_pos})")

    h1_file = OUT_DIR / "H1_trades_development.csv"
    if h1_file.exists():
        h1 = pd.read_csv(h1_file).sort_values("date")
        now = trades.sort_values("day")
        same = (len(h1) == len(now)
                and (pd.to_datetime(h1["date"]).dt.strftime("%Y-%m-%d").to_numpy()
                     == now["day"].dt.strftime("%Y-%m-%d").to_numpy()).all()
                and np.allclose(h1["gross_R"].to_numpy(float), now["gross_R"].to_numpy(float)))
        check(same, f"trades reproduce the H1 development trades exactly ({len(h1)} trades)")
    else:
        print("  [skipped] H1 regression check: results/H1_trades_development.csv not found")

    check(len(high_r) + len(low_r) == len(used) and used["group"].isin(["high", "low"]).all(),
          "high trades + low trades = all trades used (warm-up trades removed)")

    se_hand = np.sqrt(high_r.var(ddof=1) / len(high_r) + low_r.var(ddof=1) / len(low_r))
    check(abs(res["t"] - (high_r.mean() - low_r.mean()) / se_hand) < 1e-9,
          "two-sample t-statistic matches a hand calculation")

    if problems:
        raise SystemExit("\nStopping: a sanity check failed, so no results are shown.\n"
                         + "\n".join(f" - {p}" for p in problems))
    print()


# Drawing chart of mean R per trade by vol_ratio bucket
def draw_chart(buckets, path):
    surface, ink, ink2, grid = "#ffffff", "#191919", "#666666", "#e6e6e6"
    high_col, low_col = "#257de0", "#b8b8b8"

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=surface)
    ax.set_facecolor(surface)
    x = np.arange(len(buckets))
    # buckets at or above 1.0 are on the high side of the cut-off
    colors = [high_col if lab in ("1.0-1.4", ">= 1.4") else low_col for lab in buckets.index]
    ax.bar(x, buckets["mean_R"], width=0.6, color=colors, zorder=2)
    ax.errorbar(x, buckets["mean_R"], yerr=1.96 * buckets["se_R"], fmt="none",
                ecolor=ink2, elinewidth=1, capsize=3, zorder=3)
    ax.axhline(0, color=ink2, linewidth=1, zorder=3)

    ax.set_xticks(x)
    ax.set_xticklabels([f"{lab}\n({n} trades)" for lab, n in zip(buckets.index, buckets["trades"])],
                       fontsize=9, color=ink2)
    ax.tick_params(axis="y", labelsize=9, labelcolor=ink2, length=0)
    ax.tick_params(axis="x", length=0)
    ax.set_ylabel("Mean gross R per trade", color=ink2, fontsize=9)
    ax.set_xlabel(f"Opening-range volume / mean of previous {LOOKBACK} sessions", color=ink2,
                  fontsize=9)
    ax.yaxis.grid(True, color=grid, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(grid)
    ax.margins(y=0.12)

    ax.set_title("H5: mean R per trade by relative opening volume (development)",
                 loc="left", fontsize=12, color=ink, pad=14)
    fig.text(0.01, 0.01,
             "Blue: higher volume than recent average. Buckets do not straddle the "
             "cut-off. Whiskers: 95% interval. Gross of costs.", fontsize=8, color=ink2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150, facecolor=surface)
    plt.close(fig)


# Main
def main():
    rth = load_data(period=PERIOD)
    days = daily_opening(rth)

    trades, skipped = run_orb(rth)
    trades = trades.copy()
    trades["day"] = pd.to_datetime(trades["date"]).dt.normalize()
    merged = trades.merge(days[["vol_ratio", "width_ratio", "group", "range_group"]],
                          left_on="day", right_index=True, how="left")
    used = merged[merged["group"] != "warm-up"].copy()

    high_r = used.loc[used["group"] == "high", "gross_R"]
    low_r = used.loc[used["group"] == "low", "gross_R"]
    res = two_sample_test(high_r, low_r)

    print()
    run_checks(days, trades, used, res, high_r, low_r)

    # counts
    after_warm = days[days["group"] != "warm-up"]
    out(f"H5 relative opening volume | period: {PERIOD} | sessions: {len(days)}")
    out(f"H1 rule ({OR_START}-{OR_END} range, exit 15:59, stop 1R), gross of costs")
    out(f"vol_ratio = 09:30-09:59 volume  mean of previous {LOOKBACK} sessions; high if >="
        f" {CUTOFF:g}")
    out("")
    out(f"COUNTS")
    out(f"  warm-up sessions excluded : {LOOKBACK} ({int((merged['group'] == 'warm-up').sum())} "
        f"trades removed)")
    out(f"  sessions used             : {len(after_warm)} (high {int((after_warm['group'] == 'high').sum())}, "
        f"low {int((after_warm['group'] == 'low').sum())})")
    out(f"  trades used               : {len(used)} (high {len(high_r)}, low {len(low_r)})")
    out(f"  sessions with no trade    : {len(after_warm) - len(used)} "
        f"(skipped, both edges on one bar, over the whole period: {skipped})")
    out("")

    groups = pd.DataFrame({"high": group_row(used[used["group"] == "high"]),
                           "low": group_row(used[used["group"] == "low"])}).T
    groups["trades"] = groups["trades"].astype(int)
    out("BY GROUP")
    out(groups.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")

    # Primary
    out("PRIMARY TEST: mean gross R per trade, high minus low (two-sample, Welch)")
    out(f"   high mean R         : {res['mean_a']:+.4f}  ({res['n_a']} trades)")
    out(f"   low mean R          : {res['mean_b']:+.4f}  ({res['n_b']} trades)")
    out(f"   difference          : {res['diff']:+.4f} R per trade")
    out(f"   standard error      : {res['se']:.4f}")
    out(f"   t-statistic         : {res['t']:+.2f} (threshold {T_THRESHOLD:g})")
    out(f"   95% interval        : {res['ci_low']:+.4f} to {res['ci_high']:+.4f} R per trade")
    out(f"   MDE (80% power)     : {res['mde']:.4f} R per trade")
    out("")

    if res["diff"] <= 0:
        verdict = ("FALSIFIED: high-volume days did not do better than low-volume days "
                   "(difference is 0R or below).")
    elif res["t"] >= T_THRESHOLD:
        verdict = (
            "SUPPORTED: the difference is above 0R and t >= threshold. High-volume days looked "
            "better in this sample. Not confirmed until it survives the holdout.")
    else:
        verdict = "INCONCLUSIVE: the difference is above 0R but t is below the threshold."
    out(f"VERDICT: {verdict}")
    out(f"  A true difference above {res['ci_high']:+.4f} R per trade is unlikely given this data.")
    if res["ci_low"] <= res["mde"] <= res["ci_high"]:
        out(f"  Note: the MDE ({res['mde']:.4f}) lies inside the 95% interval, so this test cannot "
            "rule out a meaningful difference.")
    out("")

    # secondary
    sec_ticks = two_sample_test(used.loc[used["group"] == "high", "gross_ticks"],
                                used.loc[used["group"] == "low", "gross_ticks"])
    hi_ticks = used.loc[used["group"] == "high", "gross_ticks"]
    hi_se = hi_ticks.std(ddof=1) / np.sqrt(len(hi_ticks))
    out("SECONDARY")
    out(f"   high minus low in ticks : {sec_ticks['diff']:+.2f} ticks, t {sec_ticks['t']:+.2f}, "
        f"95% interval {sec_ticks['ci_low']:+.2f} to {sec_ticks['ci_high']:+.2f}, MDE {sec_ticks['mde']:.2f}")
    out(f"   high group on its own   : {hi_ticks.mean():+.2f} ticks per trade, t {t_stat(hi_ticks):+.2f}, "
        f"95% interval {hi_ticks.mean() - 1.96 * hi_se:+.2f} to {hi_ticks.mean() + 1.96 * hi_se:+.2f}, "
        f"MDE {min_detectable_effect(hi_ticks):.2f}")
    out("")

    # descriptive
    used["bucket"] = pd.cut(used["vol_ratio"], bins=BUCKET_EDGES, labels=BUCKET_LABELS, right=False)
    buckets = pd.DataFrame({lab: group_row(used[used["bucket"] == lab]) for lab in BUCKET_LABELS}).T
    buckets["trades"] = buckets["trades"].astype(int)
    buckets.index.name = "vol_ratio bucket"
    out("BY VOL_RATIO BUCKET")
    out(buckets.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")

    corr = after_warm["vol_ratio"].corr(after_warm["width_ratio"])
    out("OVERLAP WITH H3")
    out(f"   correlation between vol_ratio and width_ratio (all sessions used): {corr:+.3f}")
    two_by_two = pd.DataFrame([{"volume": v, "range": r, **group_row(g)}
                               for (v, r), g in used.groupby(["group", "range_group"])]
                              ).set_index(["volume", "range"])
    two_by_two["trades"] = two_by_two["trades"].astype(int)
    out(two_by_two.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")
    out("Reading rule: SUPPORTED means looked better in this sample, never confirmed.")

    (OUT_DIR / f"H5_output_{PERIOD}.txt").write_text("\n".join(output_lines) + "\n",
                                                     encoding="utf-8")
    used.drop(columns=["bucket"]).to_csv(OUT_DIR / f"H5_trades_{PERIOD}.csv", index=False)
    draw_chart(buckets, FIG_DIR / f"h5_mean_R_by_volume_{PERIOD}.png")
    print()
    print(f"Saved: results/H5_output_{PERIOD}.txt, results/H5_trades_{PERIOD}.csv, "
          f"results/figures/h5_mean_R_by_volume_{PERIOD}.png")


if __name__ == "__main__":
    main()
