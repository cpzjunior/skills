---
name: market-launch-plan
description: >
  Map a market for opportunities and turn them into a launch plan driven by ROI: brand
  positioning, launch strategy in a test phase and a scale phase, budget per channel with
  ROI in pessimistic, likely and optimistic scenarios, and the KPIs to review later. Every
  number cites a written assumption with its source. Use when the user wants to launch a
  product, brand or service, asks where the opportunity in a market is, how to position
  against competitors, which channels to use, how much to spend and what return to expect,
  or wants a go-to-market, marketing plan or launch budget, even if they never say ROI.
---

# Market launch plan

Read this whole file, then [references/lessons-learned.md](references/lessons-learned.md),
before you start: the lessons make sense only after the rest.

The ROI is the axis of the plan. A positioning or a channel enters only if it pays for
itself on paper, with its assumptions written down, before any money is spent. Every
forecast is a bet; writing its assumptions down is what lets
`../market-strategy-review/SKILL.md` find, with real data, which one was wrong.

This skill plans. It never spends money, creates campaigns, publishes anything or contacts
anyone.

## Language

Talk in the user's language and write the plan in the language of the person who will read
it; when another agent relays the request, use the original requester's. Keep the plan's
headings, field names and table columns in English, as
[references/plan-format.md](references/plan-format.md) defines them, because the check
script and the other skills read them.

## Workflow

Read each reference only when you reach its step.

1. **Intake.** Take the product, the market and region and the likely audience. Ask the
   money numbers in one message, because they are one decision: maximum budget, currency,
   horizon (for example 90 days), price, gross margin and how much the user accepts to lose
   in the pessimistic scenario. Then ask, one at a time, how many hours a week they can give
   the launch, the audience they already have and where it is (which network, list or
   community), and their data (sales, traffic, past campaigns). Ask only for what only the
   user knows; mark the rest as assumptions and go on.
2. **Market.** Research the market as [references/market.md](references/market.md) says:
   size it from the bottom up, map the competitors and what their customers complain about.
3. **Opportunities and positioning.** Find the gaps and write 2 or 3 positioning candidates,
   at least one that breaks the sector's usual pattern, each with a rough ROI range, as
   [references/positioning.md](references/positioning.md) says.
4. **Gate 1: positioning.** Recommend one candidate with the reason and stop until the user
   approves it, changes it or picks another. Positioning costs brand, so it is theirs.
5. **Launch.** Pick channels and tactics by expected ROI and split them into a test phase
   and a scale phase with an exit rule, as [references/launch.md](references/launch.md)
   says. Size each test to buy its minimum sample, computed as
   [references/kpis.md](references/kpis.md) says, before the budget step.
6. **Budget and ROI.** Compute cost, gain and ROI per channel in three scenarios. A channel
   pays for itself on paper when its likely ROI is at least 0 and its pessimistic loss fits
   the tolerance; cut or shrink the others, as
   [references/budget-roi.md](references/budget-roi.md) says.
7. **KPIs.** One KPI per critical assumption, with its range, minimum sample, review date
   and decision rule, as [references/kpis.md](references/kpis.md) says.
8. **Gate 2: budget.** Show the budget table, the pessimistic loss and the test phase's
   cost, and stop until the user approves, changes or cuts it. Budget costs money, so it
   is theirs.
9. **Deliver.** Write `launch-plan.md` in the format of
   [references/plan-format.md](references/plan-format.md) and run
   `python scripts/plan_check.py launch-plan.md` from this skill's folder (pass the plan's
   path). Fix every error; fix or explain every warning.

Gates can come back: a new fact after gate 1 that changes the ranking of the candidates
reopens gate 1, and any change of total or allocation after gate 2 reopens gate 2.

## No invented numbers

- Every number in the plan cites an assumption id (`A1`, `A2`...) from the assumptions
  table, in the table's `assumptions` column or as `[A3]` in prose.
- Each assumption carries a classification (`fact`, `hypothesis`, `assumption`, `unknown`)
  and a source: `user`, `external_evidence` (with link and the date you read it),
  `agent_inference` (with the reasoning in the statement), `delegated` (passed on by
  another agent; treat it as an assumption until its origin confirms it) or `measured`
  (real results, written by market-strategy-review). An inference is never a `fact`.
- When no source gives a number, mark it `unknown` and either ask the user or use a wide
  range labeled `agent_inference` with the reasoning. Say in the plan which numbers carry
  the most weight and the least evidence.
- A number derived from cited ones (a break-even, an exit threshold, a minimum sample)
  names the ids it comes from instead of getting an assumption row of its own.
- Always three scenarios. Build them by moving the critical assumptions to their plausible
  extremes, not by adding a fixed percentage to the likely case.
- Without a web search tool, say so at the start and mark every market figure as an
  assumption from the user or an inference.
- A competitor's claim about itself is evidence of the claim, not of the fact: classify it
  as `hypothesis`.

## Status

The plan's status is `proposed` until the user approves both gates, then `approved`. Record
each approval with its date. A revision written after approval goes back to `proposed`
until the user approves what changed.

## When another agent calls this skill

The agent that asks is not the owner of the budget or the brand, and the owner is not in
the run. Keep the status `proposed`, tag what the agent passed on as `delegated`, recommend
at each gate instead of deciding, and return the two gate questions as part of the output.

## Deliver

1. **The plan:** `launch-plan.md`, checked by the script. Ask where to save it at gate 2;
   without an answer, check a temporary copy and show the plan in the conversation, because
   the script needs a file.
2. **The summary in the conversation:** the chosen positioning, the test phase (channels,
   cost, what it validates, exit rule), the ROI range of the whole plan, the pessimistic
   loss, and the three assumptions with the most weight and the least evidence.
3. **Next step:** when the review dates come, run `../market-strategy-review/SKILL.md` with
   the real data.

When the user must first choose between markets, products or other hard-to-reverse bets,
suggest framing that choice with `../decision-architecture/SKILL.md`, without blocking.

## Improving this skill

At the end of a task, propose new lessons learned as
[references/lessons-learned.md](references/lessons-learned.md) says. Add them only after the
user approves.
