---
name: market-strategy-review
description: >
  Review a launch plan made with market-launch-plan against real results: compare each KPI
  with its forecast range, trace every deviation to the assumption behind it, tell a wrong
  assumption from poor execution, an outside change or plain noise, and adjust the strategy
  (scale, keep or cut channels, move budget) in a new revision of the plan. Use when the
  user brings campaign, sales or analytics results for a planned launch, asks whether the
  plan is working, what to cut or scale, why a KPI missed, or it is a KPI's review date.
---

# Market strategy review

Read this whole file, then [references/lessons-learned.md](references/lessons-learned.md),
before you start: the lessons make sense only after the rest.

A review answers one question: which assumption of the plan was wrong, and what does that
change? Reporting that a number went down is not a review. The plan's assumptions, written
by `../market-launch-plan/SKILL.md`, are what make the question answerable.

This skill reads and recommends. It never changes campaigns, moves money or contacts anyone.

## Language

Talk in the user's language and write the review in the language of the person who will read
it; when another agent relays the request, use the original requester's. Keep the headings,
field names and table columns in English, as in
`../market-launch-plan/references/plan-format.md` and the review format in
[references/variance.md](references/variance.md).

## Workflow

1. **Intake.** Read the latest `launch-plan.md` and the real results: an export, a
   spreadsheet, a report or numbers the user types. A connected analytics or ads tool may be
   read, never changed. Note the period, the source of each number and what the user says
   happened (launch date moved, budget not spent, a creative changed). Ask whether the fixed
   and non-media costs were spent as planned, because users tend to report only media spend
   and the realized ROI needs all of it. Without a plan made
   by market-launch-plan, offer to write one first from what the user remembers, marking
   every assumption `user` and `low`, because without it no deviation can be traced.
2. **Is it too early?** For each KPI, compare the data with its `min_sample` and
   `review_on`. Until both are reached, say what is still missing and conclude nothing about
   that KPI, as [references/variance.md](references/variance.md) says. When the sample
   cannot arrive within the horizon, say so and offer a weak-signal reading or a way to
   reach it, because otherwise the assumption is never tested.
3. **Compare.** Place each KPI below the pessimistic value, within the range or above the
   optimistic value, using its `direction`. A KPI that cites more than one assumption (a CAC
   built from cost per click and conversion) gets one value and one verdict per assumption
   too, because a CAC within range can hide two assumptions missing in opposite directions.
   Compare the sizing table's rows with the measured values as well.
4. **Diagnose.** Trace each deviation to its assumption and name its cause: wrong
   assumption, execution different from the plan, outside change, or noise, with the
   signals in [references/variance.md](references/variance.md). Give the evidence for the
   cause; when two fit, say so.
5. **Adjust.** Add a `measured` assumption row for every result the revision computes from,
   linked to the review file that records it. For a wrong assumption, the measured row
   replaces it from now on; keep the old one and its forecast in "What changed and why", and
   recompute the ROI of the channels that still depend on it. For execution, the fix is to
   run the plan as written, not to change the assumption. Apply each KPI's rule (scale, keep,
   cut) whatever the verdict, because the rule is what the user approved and the range is
   only a forecast; explain a rule that fires inside the range.
6. **Gates.** Moving money between channels beyond what the rules already decide, changing
   the total, changing the positioning or adding a rule goes back to the user for approval.
   Every revision returns the status to `proposed`; set `budget_approved` to `no` when the
   allocation changed and `positioning_approved` to `no` when the positioning did, and keep
   the replaced dates in "What changed and why".
7. **Deliver.** See "Deliver".

## Principles

- Every conclusion cites the KPI, the assumption and the data it rests on.
- Never invent the missing data: ask for it, or leave the KPI as too early.
- One result is not a trend. Say how much data a conclusion rests on.
- Keep history: a new revision adds, it does not erase the forecast that failed.
- A result above the optimistic value is a deviation too: find the assumption, because the
  plan may be leaving money on the table.

## Deliver

1. **The review file:** `reviews/YYYY-MM-DD.md` next to the plan, in the format in
   [references/variance.md](references/variance.md).
2. **The new revision of the plan:** first save the reviewed one as `launch-plan.r<N>.md`,
   so the failed forecast survives whole. Then write `launch-plan.md` with the revision
   number raised, in the current format of `plan-format.md` (list each format change), the
   changed assumptions, the recomputed budget and ROI, and a dated entry in "What changed
   and why". Finished test rows show the realized values; cut rows stay, as the format says.
   Leave Market and Positioning as they were, with a one-line note, unless the review
   reopens gate 1. Check it with `python ../market-launch-plan/scripts/plan_check.py
   launch-plan.md` (from this skill's folder, with the plan's path); if this skill was
   copied without market-launch-plan, say the check could not run.
3. **The summary in the conversation:** what worked, which assumption was wrong and by how
   much, what to scale, keep or cut, and the decisions that wait for the user.

Write next to the plan when it is in a folder; when the plan came in the conversation, ask
where to write, and otherwise show the files in the conversation.

## Learning for the next plan

When this review and an earlier one, of this plan or another, show the same assumption
missing in the same direction (CAC always higher than forecast, conversion always lower),
propose a lesson for `../market-launch-plan/references/lessons-learned.md` in one line with
the evidence. A defect in how the plan was built (a composite KPI, a sample the plan could
never reach) needs one review, not two. Either is added only after the user approves.

## When another agent calls this skill

The agent that asks does not own the budget. Recommend the adjustments, keep the revised
plan `proposed`, tag what the agent passed on as `delegated`, and return the decisions that
wait for the owner as part of the output.

## Improving this skill

At the end of a task, propose new lessons learned as
[references/lessons-learned.md](references/lessons-learned.md) says. Add them only after the
user approves.
