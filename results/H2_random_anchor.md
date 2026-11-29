# H2 results: is the 09:30 opening range special? (random-anchor control)

**Verdict (development): FALSIFIED.** The 09:30 anchor did not beat the same ORB built at other times of day.

| | |
|---|---|
| Pre-registration | [hypotheses/H2_random_anchor.md](../hypotheses/H2_random_anchor.md) |
| Script | `experiments/h2_random_anchor.py` |
| Run date | 2026-11-28 (single run) |
| Period | Development only, 2016-11-28 to 2023-11-22, 1,742 full sessions |
| Holdout | Not used |
| Raw output | [results/H2_output_development.txt](H2_output_development.txt) |
| Chart | [results/figures/h2_mean_R_by_anchor_development.png](figures/h2_mean_R_by_anchor_development.png) |

## Setup (as pre-registered)

- 15 anchors: 09:30, then every 15 minutes up to 13:00.
- 30-minute range at each anchor, then a fixed 150-minute trading window (exits from 12:29 for 09:30 to 15:59 for 13:00).
- H1 entry, stop (1R) and fill rules unchanged.
- Daily result in R for each anchor; a day with no trade or a skipped day counts as 0R.
- Primary test: `D[t] = R[09:30, t] - mean of R[other 14 anchors, t]`.

## Sanity checks

All 8 passed before any result was printed, including the regression check: the 09:30 anchor with a 15:59 exit reproduced the 1,734 H1 development trades exactly, so the shared code is unchanged.

## Primary test

| Measure | Value |
|---|---|
| Mean D | −0.0065 R per day |
| Standard error | 0.0235 |
| t-statistic | −0.28 (threshold 2.0) |
| 95% interval for the true D | −0.053 to +0.040 R per day |
| MDE (80% power) | 0.066 R per day |

Mean D is below 0R, so by the pre-registered rule the hypothesis is **falsified**.

## How to read this

- **No evidence the open is special.** The 09:30 anchor did slightly worse than the typical other anchor, by an amount (t = −0.28) well within what luck alone produces (within 78% share of zero-edge tests within the bell curve).
- **A large advantage is ruled out.** The 95% interval tops out at +0.040R per day, so a true 09:30 advantage bigger than about 0.04R per day is unlikely. That includes an edge as large as the MDE (0.066R per day), the size this test was able to detect 80% of the time.
- **A small advantage cannot be ruled out.** Values between 0 and about +0.04R per day still fit the data, as do small negative values. The script's "underpowered" note refers to this range. (no edge big enough for this test to see).

## Per-anchor results (descriptive, not part of the verdict)

| Anchor | Window end | Trades | % of days | Mean R per day | SE | Mean R per trade | Rank |
|---|---|---|---|---|---|---|---|
| **09:30** | 12:29 | 1694 | 97.2 | **0.0314** | 0.0214 | 0.0323 | **11** |
| 09:45 | 12:44 | 1699 | 97.5 | 0.0333 | 0.0221 | 0.0341 | 10 |
| 10:00 | 12:59 | 1718 | 98.6 | 0.0340 | 0.0231 | 0.0345 | 9 |
| 10:15 | 13:14 | 1723 | 98.9 | 0.0669 | 0.0259 | 0.0676 | 3 |
| 10:30 | 13:29 | 1723 | 98.9 | 0.0550 | 0.0254 | 0.0556 | 5 |
| 10:45 | 13:44 | 1714 | 98.4 | 0.0387 | 0.0256 | 0.0393 | 8 |
| 11:00 | 13:59 | 1719 | 98.7 | 0.0228 | 0.0246 | 0.0231 | 13 |
| 11:15 | 14:14 | 1727 | 99.1 | 0.0629 | 0.0290 | 0.0634 | 4 |
| 11:30 | 14:29 | 1725 | 99.0 | 0.0788 | 0.0308 | 0.0796 | 1 |
| 11:45 | 14:44 | 1726 | 99.1 | 0.0688 | 0.0318 | 0.0695 | 2 |
| 12:00 | 14:59 | 1727 | 99.1 | −0.0032 | 0.0290 | −0.0032 | 14 |
| 12:15 | 15:14 | 1733 | 99.5 | −0.0374 | 0.0307 | −0.0376 | 15 |
| 12:30 | 15:29 | 1735 | 99.6 | 0.0264 | 0.0330 | 0.0265 | 12 |
| 12:45 | 15:44 | 1736 | 99.7 | 0.0407 | 0.0320 | 0.0408 | 7 |
| 13:00 | 15:59 | 1738 | 99.8 | 0.0425 | 0.0341 | 0.0426 | 6 |

- 09:30 ranks 11 of 15. With no special effect it would rank first about 1 time in 15, so the rank is context only.
- Every anchor trades on 97% or more of days, so the 0R days barely affect the comparison; mean R per day and per trade are almost the same.
- With the 150-minute window, the 09:30 anchor trades on 1,694 days, compared with 1,734 in H1 (15:59 exit). The 40 extra H1 days broke out after 12:29.

### A pattern that is NOT a finding

13 of 15 anchors have a positive mean R per day, and four (10:15, 11:15, 11:30, 11:45) have per-anchor t-values between about 2.2 and 2.6. These are not evidence of an edge:

- they were not pre-registered as tests;
- they were picked out after looking at 15 results, and with 15 tries one or two reaching t above 2 by luck is expected;
- the anchors overlap in time, so they are strongly correlated, not 15 independent checks;

This suggests an idea for a separate, pre-registered test: a generic intraday breakout effect that isn't tied to the open.

## What this means for H1

H1's development result (positive, t = 1.75, not significant) does not appear to come from anything special about the opening range. The same rule earns similar small, gross amounts at most times of day.

## Limitations

- The 15 anchors overlap, so "the other 14" are not 14 independent controls.
- No-trade and skipped days count as 0R, mixing trade frequency with trade quality (small here, since every anchor trades on 97% or more of days).
- Gross R only; says nothing about profitability after costs.
- One range length (30 minutes) and one window length (150 minutes), fixed in advance with no tuning.
- Development data only, and this data had already been seen once in H1.

## Next steps

1. Per the pre-registration, a falsified H2 leads to **H3**: volatility, measured only from past data.
2. The generic-breakout pattern is logged as an idea, not tested.
3. The holdout is still unused. It is run once, at the end, for hypotheses still alive.
