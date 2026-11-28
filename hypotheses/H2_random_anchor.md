# H2: Is the 09:30 opening range special? (random-anchor control)

**Status:** Pre-registered 2026-11-27. Not yet run.

## Question

H1 tested an opening range breakout (ORB) built on the first 30 minutes of the session. On the development data it was not falsified but also not significant (t = 1.75). H2 asks a narrower question: does the 09:30 anchor do better than the same strategy built on other times of day? If every anchor does about equally well, the opening range has no special role and any H1 result is just a generic breakout effect (or luck).

## Rule

Same ORB rule as H1, run from 15 different anchors:

- Anchors: 09:30, then every 15 minutes up to and including 13:00 (09:30, 09:45, ..., 13:00 = 15 anchors).
- Range: the 30 one-minute bars starting at the anchor (high and low of those bars).
- Trading window: the 150 minutes after the range ends. The trade is closed at the last bar of that window if the stop has not been hit. Exit times therefore run from 12:29 (anchor 09:30) to 15:59 (anchor 13:00).
- Entry, stop and fills are exactly as in H1: resting stops at the range edges, touch rule (high >= range high / low <= range low), entry at the edge or at the bar open if it gaps through, stop one range width away (1R), pessimistic fills (an entry-bar stop touch counts as a stop; a gap through the stop exits at the open).
- A day is skipped for an anchor if one bar reaches both edges.
- One trade at most per anchor per day.

## Why a fixed 150-minute window (not a 15:59 exit for every anchor)

If every anchor exited at 15:59, the anchors would have very different holding times:

| Anchor | Trading window with a 15:59 exit | Window in H2 |
|---|---|---|
| 09:30 (range ends 09:59) | about 6 hours | 150 min |
| 11:00 (range ends 11:29) | about 4.5 hours | 150 min |
| 13:00 (range ends 13:29) | 2.5 hours | 150 min |

The longer a trade is held, the more time price has to move, so R would be larger in size and more variable, and a trend would have more room to run. A result for 09:30 under a 15:59 exit could not be told apart from "09:30 was simply held longer". H2 is meant to isolate when the range was formed, so holding time is held equal.

13:00 is the last anchor because it is the latest start that still gets a full window before the close: its range ends at 13:29, and 13:29 plus 150 minutes is 15:59. A later anchor would have a shorter window and break the equal-window rule.

Consequence: in H2 the 09:30 anchor exits at 12:29, so it is a different strategy from H1 (which exits at 15:59). This is intended. H2 asks whether the open is special in a like-for-like comparison, not whether H1 was profitable.

## Why the anchors run from 09:30 to 13:00

**Why not earlier than 09:30.** Ranges formed before 09:30 (overnight and pre-market) are not tested, for four reasons:

1. The data pipeline keeps regular hours only (09:30 to 15:59). NQ futures trade almost around the clock, but all the data checks (390 bars per full day, holidays and half-days dropped) assume the regular session. Earlier anchors would need different loading and different checks.
2. 09:30 is the cash-market open, which is the event H1 was built around. "Is the open special?" only makes sense against other times inside the same session. Against the overnight market it becomes a different question, because overnight volume and participants differ.
3. The H1 fill assumptions were designed for a liquid session. Overnight spreads and slippage are worse, and those assumptions have not been worked out.
4. A range formed before 09:30 with a 150-minute window would run straight through the open, so the anchor effect and the open itself could not be separated.

**Why not later than 13:00.** 13:00 is the latest anchor that still gets a full 150-minute window before the close (range ends 13:29, window ends 15:59). A later anchor would have a shorter window and break the equal-window rule (see the previous section).

**Spacing.** Anchors every 15 minutes between 09:30 and 13:00 give 15 anchors. Neighbouring anchors overlap heavily, which is listed under Limitations.

Overnight and pre-market anchors are left for a separate pre-registered hypothesis, with their own data rules and cost assumptions.

## Data

Development period only (2016-11-27 to 2023-11-26, regular hours, full sessions). The holdout period (from 2023-11-27) is not used.

## Measurement

For each anchor `a` and day `t`, the result `R[a,t]` is the trade's gross result in R (1R = the range width in points). A day with no trade, or a skipped day, counts as 0R.

The primary test is the difference between the 09:30 anchor and every other anchors, per day:

`D[t] = R[09:30, t] - mean of R[a, t] over the other 14 anchors`

Report the mean of `D`, its standard error, the t-statistic (same function as H1), and the minimum detectable effect (MDE = 2.8 x standard error).

## Falsification

- **Falsified:** mean of `D` is 0R or below. The 09:30 anchor is no better than the others.
- **Supported:** mean of `D` is above 0R and t >= 2.0.
- **Inconclusive:** mean of `D` is above 0R but t < 2.0. Consistent with the 09:30 anchor being no different from the rest.

## Reading rules

- "Supported" means the 09:30 anchor looked better in this sample. It is not confirmed until it survives the holdout.
- If the mean of `D` is below the MDE and t < 2, say "underpowered", not "no effect".
- Falsified or inconclusive leads to H3 (volatility measured only from past data).

## Descriptive output (not part of the verdict)

- Mean R per anchor, its rank among the 15, and a bar chart.
- Trades per anchor (trade frequency), since 0R days enter the average.
- Under no special effect, 09:30 ranks first about 1 time in 15. The rank is reported for context only.

## Limitations

- The 15 anchors overlap in time, so they are strongly correlated. The "other 14" are not 14 independent controls.
- Skipped and no-trade days count as 0R, so the comparison mixes trade frequency with trade quality.
- Gross R only. No costs, so this says nothing about profitability.
- One window length (150 minutes) and one range length (30 minutes) were chosen in advance, with no tuning.
- The development data has already been seen once in H1. Any apparent edge here still needs the holdout.
- Scope: anchors cover the regular session only (09:30 to 13:00). Ranges formed before 09:30 (overnight and pre-market) are not tested. They would need data outside the regular-hours pipeline and different fill and cost assumptions, and a 150-minute window starting before the open would straddle the open itself. This is left for a separate pre-registered hypothesis.

## Disclosure

H2 was designed after seeing the H1 development result (t = 1.75). The hypothesis, the 15 anchors, the 150-minute window and the verdict rules above were fixed before any H2 code was run. H1 is not retested here.

## Holdout

Not used. If H2 supports the 09:30 anchor, the holdout is run once, at the end, for the surviving hypotheses.
