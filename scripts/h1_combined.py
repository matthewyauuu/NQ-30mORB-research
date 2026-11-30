"""
scripts/h1_combined.py

Produces the extra reporting required by Amendment 1 of hypotheses/H1_baseline_orb.md,
from the SAVED trade files. It does not run the strategy and does not touch the price data.

    - holdout mean, t-statistic, 95% interval and minimum detectable effect (MDE)
    - the chance that a zero-edge strategy would pass the 2-tick rule on the holdout
    - the pooled development + holdout result as one sample, with its t-statistic

Reads:
    results/H1_trades_development.csv
    results/H1_trades_holdout.csv      (only exists after the single holdout run)
"""
from statistics import NormalDist

import numpy as np
import pandas as pd

from src.data import ROOT
from src.stats import min_detectable_effect, t_stat

PASS_TICKS = 2.0          # the pre-registered confirmation rule: holdout mean >= 2 ticks
T_THRESHOLD = 2.0
RESULTS = ROOT / "results"
DEV_FILE = RESULTS / "H1_trades_development.csv"
HOLD_FILE = RESULTS / "H1_trades_holdout.csv"


def describe(name, ticks):
    """Mean, standard error, t, 95% interval and MDE for one set of trades (in ticks)."""
    ticks = np.asarray(ticks, dtype=float)
    n = len(ticks)
    mean = ticks.mean()
    se = ticks.std(ddof=1) / np.sqrt(n)
    t = t_stat(ticks)
    mde = min_detectable_effect(ticks)
    print(f"{name}")
    print(f"   trades              : {n}")
    print(f"   mean gross ticks    : {mean:+.2f}")
    print(f"   standard error      : {se:.2f} ticks")
    print(f"   t-statistic         : {t:+.2f} (threshold {T_THRESHOLD:g})")
    print(f"   95% interval        : {mean - 1.96 * se:+.2f} to {mean + 1.96 * se:+.2f} ticks")
    print(f"   MDE (80% power)     : {mde:.2f} ticks")
    return {"n": n, "mean": mean, "se": se, "t": t, "mde": mde}


def zero_edge_pass_chance(se):
    """Chance that a strategy with a true mean of 0 gets a sample mean >= 2 ticks.

    With true mean 0 the sample mean is roughly normal with standard deviation = se,
    so the chance is P(Z >= 2 / se).
    """
    return 1 - NormalDist().cdf(PASS_TICKS / se)


def main():
    if not DEV_FILE.exists():
        raise SystemExit(f"Missing {DEV_FILE.name}. Run the H1 development script first.")
    dev = pd.read_csv(DEV_FILE)

    print("H1 combined reporting (Amendment 1)")
    print()
    dev_stats = describe("DEVELOPMENT (for reference)", dev["gross_ticks"])
    print(f"   zero-edge chance of passing the {PASS_TICKS:g}-tick rule at this size: "
          f"{100 * zero_edge_pass_chance(dev_stats['se']):.1f}%")
    print()

    if not HOLD_FILE.exists():
        print("[dry run] results/H1_trades_holdout.csv not found: the holdout has not been run yet.")
        print("          Nothing below is available until the single holdout run has been done.")
        return

    hold = pd.read_csv(HOLD_FILE)
    hold_stats = describe("HOLDOUT", hold["gross_ticks"])
    chance = zero_edge_pass_chance(hold_stats["se"])
    print(f"   zero-edge chance of passing the {PASS_TICKS:g}-tick rule: {100 * chance:.1f}%")
    passed = hold_stats["mean"] >= PASS_TICKS
    print(f"   pre-registered rule (holdout mean >= {PASS_TICKS:g} ticks): "
          f"{'PASSED' if passed else 'NOT PASSED'}")
    if passed and hold_stats["t"] < T_THRESHOLD:
        print('   Amendment 1 wording: "consistent with an edge, not confirmed" '
              "(passed the rule, t below threshold)")
    print()

    pooled = pd.concat([dev["gross_ticks"], hold["gross_ticks"]], ignore_index=True)
    describe("POOLED development + holdout (one sample)", pooled)


if __name__ == "__main__":
    main()
