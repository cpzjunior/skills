# KPIs

A KPI exists to test an assumption. One KPI per critical assumption, plus one for the plan's
overall ROI, whose pessimistic value is the one in the line "At risk" of the budget; a metric that tests no assumption (followers, impressions alone) stays out,
because it cannot tell the review which assumption was wrong.

## For each KPI

- **Formula:** from data the user can get (the platform's report, the store, the CRM). Name
  the data source.
- **Assumption:** the id it tests. A KPI built from several assumptions (a CAC from cost per
  click and conversion) gets one KPI per assumption beside it, because their deviations can
  cancel out in the combined number.
- **Direction:** `higher` when a higher value is better (conversion, ROI), `lower` when a
  lower one is (CAC, cost per click). It sets the order of the three values.
- **Range:** the pessimistic, likely and optimistic values, taken from the assumption, not
  chosen again.
- **Minimum sample:** how much data the value needs before it means anything. For a rate p
  measured on n tries, the margin of error is about 1.96 × √(p(1 − p) ÷ n). Choose n so the
  margin is smaller than the gap between the likely and the pessimistic value; say the
  sample in the unit the user sees (visits, clicks, leads). For a cost KPI (CAC, cost per
  lead), size the sample on the rate it divides by (the click-to-sale rate behind the CAC).
  For a count (leads in five weeks), the sample is the full period.
- **When the sample is out of reach:** if the plan's likely volume never reaches the sample,
  say so in the plan and write the rule for the sample the plan will have ("decide on the
  trend after 150 leads, as a weak signal"), because otherwise the review never concludes on
  that assumption.
- **Review on:** the date when the sample should be there, given the test's budget and
  duration.
- **Rule:** what each result decides, in the terms of the launch's exit rule: scale, keep,
  or cut.

Prefer leading KPIs (click rate, conversion, CAC) for the test phase, because they arrive in
days, and keep lagging ones (repeat purchase, ROI) for the scale phase.

## In the plan

Write the KPI table: kpi, formula, assumption, direction, pessimistic, likely, optimistic,
minimum sample, review on, rule. `../../market-strategy-review/SKILL.md` reads it to compare
with the real results.
