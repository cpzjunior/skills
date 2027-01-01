# Plan format: launch-plan.md

`launch-plan.md` is the contract between this skill, `../../market-strategy-review/SKILL.md`
and any skill that executes the plan later. Keep the headings and the table columns in
English, exactly as below, because `scripts/plan_check.py` finds the tables by their columns;
write the content in the reader's language.

## Rules for tables

- Numbers are plain: `12000`, `0.5`, `35%`. No currency symbols (the currency is in the
  header) and no thousands separators, because `1.000` would read as one.
- Percentages carry `%`. ROI is always in percent, or `n/a` in a row whose cost is 0.
- The `assumptions` column lists ids separated by commas: `A1, A3`.
- Leave a cell empty only where the column says it may be.

## Sections

| Section | Required | Content |
|---|---|---|
| `## Header` | yes | The field and value table below |
| `## Assumptions` | yes | One row per assumption |
| `## Market and opportunities` | yes | Prose, the sizing table (`factor`, `pessimistic`, `likely`, `optimistic`, `assumptions`, optional `direction`) and the gaps, citing `[A1]` |
| `## Positioning` | yes | The candidates table (optional `gain_likely`) and a line `Chosen: <candidate>` |
| `## Launch` | yes | The launch table |
| `## Budget and ROI` | yes | The budget table and the line `At risk: <cost> cost, <loss> worst-case loss, <roi>% pessimistic ROI` |
| `## KPIs` | yes | The KPI table |
| `## What changed and why` | from revision 2 | Dated entries: what changed, why, and the source |

Header fields: `product`, `market`, `horizon`, `currency`, `total_budget`,
`loss_tolerance`, `status` (`proposed` or `approved`), `revision` (1, 2, ...), `date`,
`positioning_approved` and `budget_approved` (`no`, or the date of the approval).

Assumption columns: `id`, `statement`, `class` (`fact`, `hypothesis`, `assumption`,
`unknown`), `source` (`user`, `external_evidence`, `agent_inference`, `delegated`,
`measured`), `link` (required for `external_evidence` and `measured`; a file name is enough
for `measured`), `read_on` (the date, required for the same two), `confidence` (`low`,
`medium`, `high`, or empty). A `measured` row links the file that holds the data: the
report or export, or the review file that records numbers the user typed.

Budget rows: one per channel and phase, plus `fixed costs` when there are any, optionally
`reserve`, and a last row `total`. The total's cost includes the reserve; its ROI uses the
cost without the reserve, because the reserve is spent only after a test wins. `reserve`
and `total` need no assumptions; every other row does. A row with cost 0 (an owned channel)
has ROI `n/a`, and its gain counts in the total. Each launch row's `budget_cap` matches the
cost of the budget row with the same channel and phase.

In a revision written after a review, a finished test row holds the realized gain in all
three gain columns, and its forecast moves to "What changed and why". A cut row stays in both
tables: in Launch with `budget_cap` 0 and the date and rule of the cut in `exit_rule`, in the
budget with cost 0, gain 0 and ROI `n/a`. Each entry of "What changed and why" starts with
its date (YYYY-MM-DD).

In the sizing and KPI tables, `direction` is `higher` when a higher value is better and
`lower` when a lower one is (a cost). The sizing table may leave it out; it then reads as
`higher`.

## Example

````markdown
# Launch plan: Garden kit

## Header

| field | value |
|---|---|
| product | Garden kit for apartments |
| market | Apartment dwellers in Sao Paulo |
| horizon | 90 days |
| currency | BRL |
| total_budget | 10000 |
| loss_tolerance | 3000 |
| status | proposed |
| revision | 1 |
| date | 2027-01-01 |
| positioning_approved | 2027-01-02 |
| budget_approved | no |

## Assumptions

| id | statement | class | source | link | read_on | confidence |
|---|---|---|---|---|---|---|
| A1 | The kit sells for 200 and is bought once in the horizon | fact | user | | | high |
| A2 | Gross margin is 50% | fact | user | | | high |
| A3 | CAC on paid social is 110, 60 or 45 | hypothesis | agent_inference | | | low |
| A4 | A micro-partner sells 5, 15 or 25 kits per 1000 spent | assumption | user | | | low |
| A5 | Competitors sell only large kits for houses | hypothesis | external_evidence | https://example.com/kits | 2027-01-01 | medium |
| A6 | Page and photos cost 1500 | fact | user | | | high |
| A7 | The 400-person list buys 1, 3 or 5 kits | assumption | user | | | low |

## Market and opportunities

Competitors sell kits sized for houses [A5]; no offer fits a balcony.

| factor | pessimistic | likely | optimistic | assumptions | direction |
|---|---|---|---|---|
| gross profit per customer | 100 | 100 | 100 | A1, A2 | higher |
| CAC on paid social | 110 | 60 | 45 | A3 | lower |

## Positioning

| candidate | for_whom | promise | roi_pessimistic | roi_likely | roi_optimistic | gain_likely | biggest_risk | assumptions |
|---|---|---|---|---|---|---|---|---|
| Balcony garden | Apartment dwellers | Fresh herbs in one square meter | -9% | 67% | 122% | 9167 | CAC above 100 | A3, A5 |
| Gift kit | People buying gifts | A gift that grows | -50% | 50% | 150% | 1500 | Seasonal demand | A4 |

Fixed launch costs are left out of the candidates, because they are the same for both.

Chosen: Balcony garden

## Launch

| phase | channel | tactic | budget_cap | duration | validates | exit_rule |
|---|---|---|---|---|---|---|
| test | paid social | Two ads for the balcony promise | 1500 | 3 weeks | A3 | Scale if CAC <= 70 after 25 sales; cut if CAC > 100 |
| test | micro-partners | Three partners with a code | 1000 | 3 weeks | A4 | Scale if 10 or more sales per 1000 |
| test | email list | Launch email and one reminder | 0 | 1 week | A7 | Repeat at the next batch if 3 or more sales |
| scale | paid social | The winning ad | 4000 | 6 weeks | A3 | Stop if CAC > 100 for 2 weeks |

## Budget and ROI

| channel | phase | cost | gain_pessimistic | gain_likely | gain_optimistic | roi_pessimistic | roi_likely | roi_optimistic | assumptions |
|---|---|---|---|---|---|---|---|---|---|
| fixed costs | test | 1500 | 0 | 0 | 0 | -100% | -100% | -100% | A6 |
| paid social | test | 1500 | 1364 | 2500 | 3333 | -9% | 67% | 122% | A1, A2, A3 |
| micro-partners | test | 1000 | 500 | 1500 | 2500 | -50% | 50% | 150% | A1, A2, A4 |
| email list | test | 0 | 100 | 300 | 500 | n/a | n/a | n/a | A1, A2, A7 |
| paid social | scale | 4000 | 3636 | 6667 | 8889 | -9% | 67% | 122% | A1, A2, A3 |
| reserve | scale | 2000 | | | | | | | |
| total | | 10000 | 5600 | 10967 | 15222 | -30% | 37% | 90% | |

At risk: 4000 cost, 2136 worst-case loss, -51% pessimistic ROI

## KPIs

| kpi | formula | assumption | direction | pessimistic | likely | optimistic | min_sample | review_on | rule |
|---|---|---|---|---|---|---|---|---|---|
| CAC paid social | ad spend / sales (ads report, store) | A3 | lower | 110 | 60 | 45 | 25 sales | 2027-01-22 | Scale if <= 70, cut if > 100 |
| Partner sales per 1000 | sales with code / spend x 1000 | A4 | higher | 5 | 15 | 25 | 1000 spent | 2027-01-22 | Scale if >= 10 |
| Plan ROI | (gross profit - cost) / cost | A1, A2, A3, A4, A7 | higher | -51% | 37% | 90% | 90 days | 2027-04-01 | Replan if below -51% |
````
