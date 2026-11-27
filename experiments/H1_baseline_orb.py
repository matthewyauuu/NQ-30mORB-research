"""
experiments/h1_baseline_orb.py

Runs H1 exactly as written in hypotheses/H1_baseline_orb.md:
a 30-minute opening range breakout on NQ, stop one range width away,
exit at the close, every weekday.

Run once, from the top folder of the project:
    python -m experiments.h1_baseline_orb

Outputs:
    printed report                  (also saved to results/H1_output.txt)
    results/H1_trades.csv           every trade (ignored by git: contains licensed prices)
    results/figures/h1_equity.png   cumulative profit chart
"""

import pandas as pd

from src.data import ROOT, load_data
from src.orb import POINT_VALUE, TICK_SIZE, run_orb
from src.stats import max_drawdown, min_detectable_effect, profit_factor, t_stat, win_rate

PERIOD = "development"

FALSIFY_BELOW_TICKS = 2.0
T_THRESHOLD = 2.0
EDGE_WORTH_TRADING_TICKS = 5.0

COMMISSION_RT = 0.0

SLIPPAGE_TICKS_RT = [0, 1, 2, 4]

RESULTS_DIR = ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
DOLLARS_PER_TICK = TICK_SIZE * POINT_VALUE

# Everything printed is also collected here, then saved to a text file.
report = []


def out(line=""):
    """Print a line and keep a copy for the saved report."""
    print(line)
    report.append(line)


def checks(trades):
    """Checks that catch logic bugs. Any failure means: stop and fix the code, don't read the
    results."""
    problems = []
    entry = pd.to_datetime(trades["entry_time"], format="%H:%M").dt.time
    exit_ = pd.to_datetime(trades["exit_time"], format="%H:%M").dt.time
    if (exit_ < entry).any():
        problems.append(f"{(exit_ < entry).sum()} trades exit BEFORE they enter")
    if (trades["entry_time"] < "10:00").any():
        problems.append("some trades enter before 10:00")
    plain_stops = trades[trades["exit_reason"] == "stop"]
    if not plain_stops.empty and (plain_stops["gross_R"].round(6) != -1.0).any():
        problems.append("some plain stop exits are not exactly -1R")
    if (trades["gross_R"] < -1.0).any() and not (trades["exit_reason"] == "stop (gap)").any():
        problems.append("losses bigger than 1R without an opening gap")
    if trades["date"].duplicated().any():
        problems.append("more than one trade on the same day")
    return problems


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    FIGURES_DIR.mkdir(exist_ok=True)

    rth = load_data(period=PERIOD)
    trades, skipped = run_orb(rth)
    n_days = len(set(rth.index.date))

    out()
    out("=" * 72)
    out(f"H1 BASELINE: 30-MINUTE ORB ON NQ, 1R STOP, EXIT AT CLOSE   [period: {PERIOD}]")
    out("=" * 72)
    out(f"Trading days: {n_days}   Trades: {len(trades)}   No trade: "
        f"{n_days - len(trades) - skipped}   Skipped (both sides on one bar): {skipped}")

    if trades.empty:
        out("No trades. Nothing to analyse.")
        return

    problems = checks(trades)
    if problems:
        out("\n CHECKS FAILED: fix the code before reading results!")
        for p in problems:
            out(f"   - {p}")
        return
    out("Checks passed.")

    g = trades["gross_ticks"]
    out(f"Long: {(trades['direction'] == 'long').sum()}   Short: "
        f"{(trades['direction'] == 'short').sum()}")
    out(f"Exits: {trades['exit_reason'].value_counts().to_dict()}")
    out(f"Median opening range width: {trades['width_pts'].median():.2f} points "
        f"({trades['width_pts'].median() / TICK_SIZE:.0f} ticks)")

    # Gross results
    mde = min_detectable_effect(g)
    t = t_stat(g)
    out("\n --- GROSS (before costs) ---")
    out(f"Win rate: {win_rate(g):.1%}")
    out(f"Mean per trade: {g.mean():+.2f} ticks")
    out(f"Median per trade: {g.median():+.2f} ticks")
    out(f"Std dev per trade: {g.std():.2f} ticks")
    out(f"t-statistic: {t:.2f}")
    out(f"Profit factor: {profit_factor(g):.2f}")
    out(f"Max drawdown (1 contract): ${max_drawdown(g.cumsum()) * DOLLARS_PER_TICK:,.0f}")
    out(f"Minimum detectable effect (80% power, 5% two-sided): {mde:.1f} ticks per trade")

    # Net results
    out("\n --- NET (after costs), 1 contract ---")
    out(f"Commission per round trip: ${COMMISSION_RT:.2f}")
    out(f"{'Slippage ticks':>15} {'Cost $':>8} {'Mean ticks':>11} {'t':>6} {'PF':>6} {'Total $':>11}"
        f" {'Max DD $':>10}")
    for slip in SLIPPAGE_TICKS_RT:
        cost_ticks = COMMISSION_RT / DOLLARS_PER_TICK + slip
        net = g - cost_ticks
        equity = net.cumsum() * DOLLARS_PER_TICK
        out(f"{slip:>15} {cost_ticks * DOLLARS_PER_TICK:>8.2f} {net.mean():>+11.2f} "
            f"{t_stat(net):>6.2f} {profit_factor(net):>6.2f} {equity.iloc[-1]:>+11,.0f} "
            f"{max_drawdown(equity):>10,.0f}")

    # Descriptive breakdowns
    out("\n--- BREAKDOWNS: gross ticks per trade (descriptive only) ---")
    by_dir = trades.groupby("direction")["gross_ticks"].agg(["count", "mean", "sum"])
    out(by_dir.round(1).to_string())
    out()
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    by_day = trades.groupby("weekday")["gross_ticks"].agg(["count", "mean", "sum"])
    out(by_day.reindex([d for d in days if d in by_day.index]).round(1).to_string())
    out()
    trades["month"] = pd.to_datetime(trades["date"]).dt.to_period("M")
    by_month = trades.groupby("month")["gross_ticks"].agg(["count", "mean", "sum"])
    out(by_month.round(1).to_string())

    out()
    trades["year"] = pd.to_datetime(trades["date"]).dt.year
    by_year = trades.groupby("year")["gross_ticks"].agg(["count", "mean", "sum"])
    out(by_year.round(1).to_string())

    total = g.sum()
    if total > 0:
        top_share = by_month["sum"].max() / total
        out(f"\nBest month's share of total gross profit: {top_share:.0%}"
            + ("  <-- one month supplies over half the profit" if top_share > 0.5 else ""))
        top_year = by_year["sum"].max() / total
        out(f"Best year's share of total gross profit: {top_year:.0%}"
            + ("  <-- one year supplies over half the profit" if top_year > 0.5 else ""))
    out(f"Months with positive gross profit: {(by_month['sum'] > 0).sum()} of {len(by_month)}")
    out(f"Years with positive gross profit: {(by_year['sum'] > 0).sum()} of {len(by_year)}")

    # Verdict
    out("\n--- VERDICT (as pre-registered in hypotheses/H1_baseline_orb.md) ---")
    if PERIOD == "holdout":
        if g.mean() >= FALSIFY_BELOW_TICKS:
            out(f"Holdout mean gross edge {g.mean():+.2f} ticks >= {FALSIFY_BELOW_TICKS} ticks -> H1 CONFIRMED")
        else:
            out(f"Holdout mean gross edge {g.mean():+.2f} ticks < {FALSIFY_BELOW_TICKS} ticks -> H1 NOT CONFIRMED")
    elif g.mean() < FALSIFY_BELOW_TICKS:
        out(f"Falsification condition: mean gross edge {g.mean():+.2f} ticks < {FALSIFY_BELOW_TICKS}"
            f" ticks -> H1 FALSIFIED")
    else:
        out(f"Falsification condition: mean gross edge {g.mean():+.2f} ticks >= "
            f"{FALSIFY_BELOW_TICKS} ticks -> H1 NOT falsified")

    if t >= T_THRESHOLD and g.mean() >= FALSIFY_BELOW_TICKS:
        reading = "Evidence of an edge. Check the net results and whether one month dominates."
    elif t <= -T_THRESHOLD:
        reading = "Evidence the rule LOSES money before costs."
    elif mde > EDGE_WORTH_TRADING_TICKS:
        reading = (f"Not significant, and the MDE ({mde:.1f} ticks) is larger than an edge worth "
                   f"trading ({EDGE_WORTH_TRADING_TICKS:.0f} ticks): UNDERPOWERED. A real edge "
                   f"smaller than {mde:.1f} ticks could be hidden in the noise.")
    else:
        reading = "Not significant, and the test had enough power: no edge of a tradable size found"
    out(f"Reading: {reading}")

    # Saving to file
    trades.to_csv(RESULTS_DIR / f"H1_trades_{PERIOD}.csv", index=False)
    (RESULTS_DIR / f"H1_output_{PERIOD}.txt").write_text("\n".join(report), encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    dates = pd.to_datetime(trades["date"])
    plt.figure(figsize=(10, 5))
    plt.plot(dates, g.cumsum() * DOLLARS_PER_TICK, label="Gross")
    plt.plot(dates, (g-1).cumsum() * DOLLARS_PER_TICK, label="Net (1 tick slippage)")
    plt.axhline(0, color="grey", linewidth=0.8)
    plt.title(f"H1 baseline ORB on NQ ({PERIOD}): cumulative profit, 1 contract")
    plt.ylabel("$")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / f"h1_equity_{PERIOD}.png", dpi=150)

    print(f"\nSaved: results/H1_output_{PERIOD}.txt, results/H1_trades_{PERIOD}.csv, "
          f"results/figures/h1_equity_{PERIOD}.png")


if __name__ == "__main__":
    main()
