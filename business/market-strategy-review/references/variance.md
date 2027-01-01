# Reading the results

## Before comparing

- **Check the data.** Same definition as the KPI's formula? Same period? Same currency? A
  platform's "conversions" may count clicks or views; a store's sales may include orders
  the campaign did not bring. When they differ, convert or say the KPI cannot be compared.
- **Attribution.** Say which sales each channel gets credit for (a code, a link, the
  platform's model). When channels overlap, show the total and do not split it by guess. A
  split the user gives counts when they say how they made it; otherwise carry the
  unassigned items (overlapping sales, a refund with no channel) as a range per channel
  with a firm total.
- **Too early.** A KPI is too early until both its `min_sample` and its `review_on` are
  reached. For a rate p measured on n tries, the margin is about
  1.96 × √(p(1 − p) ÷ n); when the margin covers both the measured value and the forecast's
  likely value, the result cannot tell them apart yet.

## Placing each KPI

| Verdict | With direction `higher` | With direction `lower` |
|---|---|---|
| `below` | actual < pessimistic | actual > pessimistic |
| `within` | pessimistic ≤ actual ≤ optimistic | pessimistic ≥ actual ≥ optimistic |
| `above` | actual > optimistic | actual < optimistic |
| `too_early` | sample or date not reached | same |

`below` is worse than the pessimistic case and `above` is better than the optimistic one,
whatever the direction.

When a KPI depends on several assumptions, give each its own line and verdict (cost per
click and click-to-sale rate under a CAC), because their deviations can cancel out in the
KPI. When a rule's decision rests on few results, say how many would flip it ("one more sale
would have kept the channel"), so the user reads a cut as the rule working, not as proof.

## Finding the cause

Go up the funnel: when a downstream KPI misses, first check the KPIs before it. A good click
rate with a bad conversion points at the page or the offer, not at the audience.

| Cause | Signals | What changes |
|---|---|---|
| Wrong assumption | The plan ran as written, the sample is enough, and the value is still out of range | The assumption, as a `measured` row, and the ROI that depends on it |
| Execution | Budget not spent or spent elsewhere, launch late, creative, price or offer different from the plan, tracking broken | Nothing in the assumptions; the fix is to run the plan as written, then review again |
| Outside change | A dated event with evidence: a competitor's move, a platform change, a season, news | A new assumption for the event, with its source; the old one may still hold once it passes |
| Noise | The margin covers the forecast | Nothing yet; say when the sample will be enough |

Ask the user about execution before blaming an assumption, because they know what actually
ran: the dates the channel really ran, whether the daily budget or the creative changed, and
whether delivery fell inside the plan's window. A pause that still spent the whole cap
compresses delivery and changes conversion without any assumption being wrong.

When a wrong assumption and execution both fit, record the measured value with the cause
left open, keep the old assumption for a clean re-test, and still apply the KPI's rule,
because the rule caps the loss whatever the cause.

## Adjusting

- Apply each KPI's rule as written in the plan, whatever the verdict. When the result falls
  in a gap between the rule's thresholds, or calls for a rule the plan does not have, keep
  the channel without scaling it, propose the rule and treat it as a gate, because keeping
  is the only reversible choice until the user answers.
- Recompute the channel's gain and ROI in three scenarios from the new assumption, not only
  the likely one.
- Money from cut channels returns to the reserve; moving it to another channel is the
  user's decision unless a rule in the plan already says where it goes.
- A wrong assumption in the positioning (the segment does not care about the promise)
  reopens gate 1 of market-launch-plan; say so instead of adjusting channels around it.
- When the cuts leave the rest of the horizon with no active channel, offer the next test
  that would settle the open assumption, because a plan with only a parked reserve learns
  nothing more.

## Review file format

````markdown
# Strategy review: <product>, <YYYY-MM-DD>

## Header

| field | value |
|---|---|
| plan_revision | <the revision reviewed> |
| period | <YYYY-MM-DD to YYYY-MM-DD> |
| data_sources | <reports and files used> |

## KPI results

| kpi | assumption | direction | pessimistic | likely | optimistic | actual | sample | verdict | cause |
|---|---|---|---|---|---|---|---|---|---|

## Assumption changes

| id | before | after | new id | evidence |
|---|---|---|---|---|

## Strategy changes

| change | reason | kpi rule or gate |
|---|---|---|

## Decisions for the owner

## Lessons proposed for market-launch-plan
````

Leave out a section with nothing in it, except "KPI results".
