"""
experiments/h4_regime_filter.py

Pre-registered in hypotheses/H4_regime_filter.md. Development period only.

Question: does the H1 opening range breakout have an edge when it only trades
in the direction of the 200-day EMA?

    regime at 10:00: 09:59 close vs the 200-day EMA of daily closes as of yesterday
    up   -> keep the H1 trade only if it is long
    down -> keep the H1 trade only if it is short

Primary: mean gross ticks per kept trade, H1 thresholds.
Secondary: with-regime minus against-regime mean R (two-sample).

Run from the project root:
    python -m experiments.h4_regime_filter
"""
import numpy as np
import pandas as pd

from src.data import ROOT, load_data
from src.orb import run_orb
from src.stats import min_detectable_effect, t_stat, two_sample_test

PERIOD = "development"
EMA_SPAN = 200            # days in the EMA, and the number of warm-up sessions
FALSIFY_BELOW_TICKS = 2.0
T_THRESHOLD = 2.0

if PERIOD != "development":
    raise SystemExit("H4 is pre-registered for the development period only. Do not run it on the "
                     "holdout.")

OUT_DIR = ROOT / "results"
OUT_DIR.mkdir(exist_ok=True)
output_lines = []


def out(text=""):
    """Print a line and keep it for the saved output file."""
    print(text)
    output_lines.append(text)


def daily_regime(rth):
    day = rth.index.date
    daily_close = rth.groupby(day)["close"].last()
    bar_0959 = rth.between_time("09:59", "09:59")
    close_0959 = bar_0959.groupby(bar_0959.index.date)["close"].last()

    days = pd.DataFrame({"daily_close": daily_close, "close_0959": close_0959})
    days.index = pd.to_datetime(days.index)
    days.index.name = "date"

    ema = days["daily_close"].ewm(span=EMA_SPAN, adjust=False, min_periods=EMA_SPAN).mean()
    days["ema_prev"] = ema.shift(1)

    days["regime"] = "warm-up"
    ready = days["ema_prev"].notna()
    days.loc[ready & (days["close_0959"] > days["ema_prev"]), "regime"] = "up"
    days.loc[ready & (days["close_0959"] < days["ema_prev"]), "regime"] = "down"
    days.loc[ready & (days["close_0959"] == days["ema_prev"]), "regime"] = "equal"
    return days


def stats_row(g):
    """Trades, mean ticks, mean R and win rate for one group of trades."""
    return {"trades": len(g), "mean_ticks": g["gross_ticks"].mean(), "mean_R": g["gross_R"].mean(),
            "win_rate_pct": 100 * (g["gross_R"] > 0).mean() if len(g) else np.nan}


# Checks
def run_checks(days, trades, post, kept, removed, equal, ticks, t):
    problems = []

    def check(ok, text):
        print(f"  [{'ok' if ok else 'FAIL'}] {text}")
        if not ok:
            problems.append(text)

    print("Sanity checks")

    warm = days["ema_prev"].isna()
    check(warm.sum() == EMA_SPAN and warm.iloc[:EMA_SPAN].all() and not warm.iloc[EMA_SPAN:].any(),
          f"exactly the first {EMA_SPAN} sessions are warm-up, every later day has an EMA")

    # no lookahead: rebuild the EMA by hand from closes up to day t-1 only
    closes = days["daily_close"].to_numpy()
    alpha = 2 / (EMA_SPAN + 1)
    ema_hand = np.empty(len(closes))
    ema_hand[0] = closes[0]
    for i in range(1, len(closes)):
        ema_hand[i] = alpha * closes[i] + (1 - alpha) * ema_hand[i - 1]
    sample_pos = [EMA_SPAN, EMA_SPAN + 1, len(days) // 2, len(days) - 1]
    check(all(np.isclose(ema_hand[p - 1], days["ema_prev"].iloc[p]) for p in sample_pos),
          f"EMA recalculated by hand from earlier closes only matches (days at positions {sample_pos})")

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

    kept_ok = (((kept["direction"] == "long") & (kept["regime"] == "up"))
               | ((kept["direction"] == "short") & (kept["regime"] == "down"))).all()
    check(kept_ok and len(kept) + len(removed) + len(equal) == len(post),
          "every kept trade matches the regime; kept + removed + equal = H1 trades after warm-up")

    check(abs(t - ticks.mean() / (ticks.std(ddof=1) / np.sqrt(len(ticks)))) < 1e-9,
          "t-statistic matches a hand calculation")

    if problems:
        raise SystemExit("\nStopping: a sanity check failed, so no results are shown.\n"
                         + "\n".join(f" - {p}" for p in problems))
    print()


# Main
def main():
    rth = load_data(period=PERIOD)
    days = daily_regime(rth)

    trades, skipped = run_orb(rth)
    trades = trades.copy()
    trades["day"] = pd.to_datetime(trades["date"]).dt.normalize()
    trades = trades.merge(days[["ema_prev", "close_0959", "regime"]], left_on="day", right_index=
                          True, how="left")

    post = trades[trades["regime"] != "warm-up"]
    with_regime = (((post["direction"] == "long") & (post["regime"] == "up")) |
                   ((post["direction"] == "short") & (post["regime"] == "down")))
    equal = post[post["regime"] == "equal"]
    kept = post[with_regime]
    removed = post[~with_regime & (post["regime"] != "equal")]

    ticks = kept["gross_ticks"]
    mean_ticks = ticks.mean()
    se = ticks.std(ddof=1) / np.sqrt(len(ticks))
    t = t_stat(ticks)
    mde = min_detectable_effect(ticks)

    # secondary: Welch t-statistic for with_regime trades and not with_regime trades, in R and ticks
    sec_r = two_sample_test(kept["gross_R"], removed["gross_R"])
    sec_ticks = two_sample_test(kept["gross_ticks"], removed["gross_ticks"])

    print()
    run_checks(days, trades, post, kept, removed, equal, ticks, t)

    used_days = days[days["regime"] != "warm-up"]
    out(f"H4 regime filter (200-day EMA) | period: {PERIOD} | sessions: {len(days)}")
    out("H1 rule, keep only trades in the direction of the regime, gross of costs")
    out("")
    out("COUNTS")
    out(f"   warm up sessions excluded : {EMA_SPAN}")
    out(f"   sessions used             : {len(used_days)} "
        f"(up {int((used_days['regime'] == 'up').sum())}, down "
        f"{int((used_days['regime'] == 'down').sum())})")
    out(f"   H1 trades after warm-up   : {len(post)}")
    out(f"   kept (with regime)        : {len(kept)}")
    out(f"   removed (against regime)  : {len(removed)}")
    out(f"   removed (equal to EMA)    : {len(equal)}")
    out("")

    out("PRIMARY TEST: mean gross ticks per H4 trade (decides the verdict)")
    out(f"   trades              : {len(ticks)}")
    out(f"   mean gross ticks    : {mean_ticks:+.2f}   (mean gross R {kept['gross_R'].mean():+.4f}, "
        "reported, does not decide)")
    out(f"   standard error      : {se:.2f} ticks")
    out(f"   t-statistic         : {t:+.2f} (threshold {T_THRESHOLD:g})")
    out(f"   95% interval        : {mean_ticks - 1.96 * se:+.2f} to {mean_ticks + 1.96 * se:+.2f} ticks")
    out(f"   MDE (80% power)     : {mde:.2f} ticks")
    out("")

    if mean_ticks < FALSIFY_BELOW_TICKS:
        verdict = f"FALSIFIED: mean gross ticks per trade is below {FALSIFY_BELOW_TICKS:g}."
    elif t >= T_THRESHOLD:
        verdict = (
            f"SUPPORTED: mean is at or above {FALSIFY_BELOW_TICKS:g} ticks and t >= threshold. "
            "Looked profitable before costs in this sample. Not confirmed until the holdout.")
    else:
        verdict = (
            f"INCONCLUSIVE: mean is at or above {FALSIFY_BELOW_TICKS:g} ticks but t is below "
            "the threshold.")
    out(f"VERDICT: {verdict}")
    out(f"  A true mean above {mean_ticks + 1.96 * se:+.2f} ticks per trade "
        f"is unlikely given this data.")
    if t < T_THRESHOLD and mean_ticks < mde:
        out(f"  Note: the mean is below the MDE ({mde:.2f} ticks), so this test is underpowered "
            "for effects that small.")
    out("")

    out("SECONDARY: with regime minus against regime")
    for name, r, unit in (("R", sec_r, "R"), ("ticks", sec_ticks, "ticks")):
        out(f"   in {name:5s}: with {r['mean_a']:+.4f}, against {r['mean_b']:+.4f}, difference "
            f"{r['diff']:+.4f} {unit}, t {r['t']:+.2f}, 95% interval {r['ci_low']:+.4f} to "
            f"{r['ci_high']:+.4f}, MDE {r['mde']:.4f}")
    if sec_r["diff"] <= 0:
        out("   The filter itself does not add anything in R: with-regime trades did not beat "
            "against-regime trades.")
    out("")

    # 2x2 table
    out("DIRECTION x REGIME")
    two_by_two = pd.DataFrame([{"direction": d, "regime": rg, **stats_row(g)}
                               for (d, rg), g in post[post["regime"] != "equal"]
                              .groupby(["direction", "regime"])]).set_index(["direction", "regime"])
    out(two_by_two.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")

    out("H4 vs H1 over the same post-warm-up sessions (descriptive)")
    comparison = pd.DataFrame({"H1 (all trades)": stats_row(post), "H4 (kept)": stats_row(kept)}).T
    comparison["trades"] = comparison["trades"].astype(int)
    out(comparison.to_string(float_format=lambda v: f"{v:.4f}"))
    out("")
    out("Reading rule: SUPPORTED means looked profitable before costs in this sample, "
        "never confirmed.")

    (OUT_DIR / f"H4_output_{PERIOD}.txt").write_text("\n".join(output_lines) + "\n",
                                                     encoding="utf-8")
    post.assign(kept=with_regime).to_csv(OUT_DIR / f"H4_trades_{PERIOD}.csv", index=False)
    print()
    print(f"Saved: results/H4_output_{PERIOD}.txt, results/H4_trades_{PERIOD}.csv")


if __name__ == "__main__":
    main()
