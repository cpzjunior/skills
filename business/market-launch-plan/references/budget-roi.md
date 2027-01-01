# Budget and ROI

## The model

Use one horizon for the whole plan (the one from intake) and state it in the header.

- **Customers from a channel** = cost ÷ CAC, or reach × click rate × conversion when the
  plan models the funnel.
- **Gain** = customers × ticket × purchases in the horizon × gross margin × share of sales
  kept after refunds. Gain is gross profit, not revenue: revenue overstates the return by the
  cost of what was sold. Online sales often carry a legal right of withdrawal (7 days in
  Brazil), so price refunds as an assumption.
- **ROI** = (gain − cost) ÷ cost, in percent.
- **Break-even CAC** = gross profit per customer. A channel whose pessimistic CAC is above
  it loses money in the pessimistic case.
- **Pays for itself on paper:** likely ROI at least 0, and its pessimistic loss fits the
  tolerance. A channel that pays only in the optimistic case stays out, or becomes a small
  test when the user wants to learn about it.
- **Pay per sale** (affiliates, commission-only partners): put the commission into the gain
  (gross profit per sale − commission) and the cost at the cap you agree to pay, because the
  table has one cost for all scenarios.
- **No money cost** (the user's list, organic content): cost 0 and ROI `n/a`; its gain still
  counts in the total.

Repeat purchases after the horizon are upside: mention them, and keep them out of the ROI,
because they are the least certain part of the forecast.

## Three scenarios

For each channel, move its critical assumptions (CAC or the funnel rates, conversion,
ticket) to their plausible extremes to get the pessimistic and optimistic gains, and cite
the assumption ids that set each extreme. A range that is narrow only because it was
invented narrow is worse than a wide honest one.

## Fitting the budget

1. Fixed launch costs (page, creative, tools) are one row with gain 0, because no channel
   returns them alone.
2. Test rows come first and stay small: enough to reach the minimum sample, no more.
3. Scale rows hold the rest, released only by the exit rules.
4. A `reserve` row keeps money unallocated to move to the channels that win the test. The
   check script counts its cost and skips its ROI.
5. The rows add up to the total row, and the total stays within the user's maximum budget.

## Loss tolerance

In the pessimistic case the exit rules stop the scale rows, so the money at risk is what
the test phase and the fixed costs spend. Write it under the budget table in this line:

`At risk: <cost> cost, <loss> worst-case loss, <roi>% pessimistic ROI`

where cost is the sum of the rows outside the scale phase, loss is what those rows lose in
the pessimistic case (cost − pessimistic gain, row by row, when positive) and ROI is
(pessimistic gain − cost) ÷ cost over the same rows. Use that ROI as the plan's pessimistic
ROI in the KPIs. When the loss passes the user's tolerance, cut or shrink the test rows with
the worst pessimistic ROI. If a scale row runs without an exit rule, it is not scale: give it
the test phase.

## Gate 2

Before showing it, compare each KPI's minimum sample with the volume the plan likely
produces, and fix the test or the rule where it does not fit, as `kpis.md` says. Show the
budget table, the line "At risk" against the tolerance, the hours a week the plan needs, and the three assumptions with the most weight and the least evidence. Ask where to
save the plan. Ask the
user to approve, change or cut. Record the approval with its date in the header.
