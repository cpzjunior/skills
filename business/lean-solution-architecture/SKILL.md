---
name: lean-solution-architecture
description: >
  Design a lean solution architecture for a software problem or a decided direction: quality
  attribute scenarios with numbers, C4 context and container views drawn as draw.io files,
  short ADRs for hard-to-reverse choices, and fitness functions that check the design in CI.
  Use when the user asks to design, sketch, document or review a solution architecture, draw
  an architecture diagram, pick the parts of arc42, C4, ADR or ATAM that fit, or continues
  from a decision structured with decision-architecture.
---

# Lean solution architecture

A solution architecture earns its place only by the questions it answers. Produce the
smallest set of views and decisions that lets the team build, review and change the
solution, and stop there: an unused section costs reading time and goes stale.

Talk in the user's language. Write documents in that language too; keep framework terms
(C4, ADR, quality attribute) in English.

## Workflow

1. **Intake.** Take the goal, the users, the constraints (budget, team, deadlines, mandated
   technology) and what already exists. When it comes from decision-architecture, reuse its
   Decision Model instead of asking again. If the main choice is still open, suggest framing
   it with `../decision-architecture/SKILL.md` first, without blocking. When the model is
   still `exploring` (always the case when another agent calls this skill), design the
   recommended alternative, mark the page as provisional and keep every ADR `proposed`.
2. **Quality scenarios.** Write 3 to 5 scenarios as source, stimulus, environment, response
   and a number, such as "1,000 concurrent users search; p95 under 200 ms". Ask for the
   numbers that only the user knows; mark the rest as assumptions. Every later choice cites
   the scenario it serves. Include team capacity (hours per week, skills)
   when people are the tightest constraint, as in volunteer or side projects.
3. **Views.** C4 system context and containers by default. Add components only when the
   user asks or one container holds a risk the other views cannot show. Draw each view as a
   `.drawio` file following [references/drawio.md](references/drawio.md).
4. **Decisions.** A short ADR only for what is hard to reverse (data store, integration
   style, hosting, identity). Everything else is one row in a decisions table: choice,
   reason, scenario served. ADRs are Markdown files, one per decision. Ask where they live:
   the implementation repository, a repository of their own, or a knowledge wiki; without
   an answer, use `docs/adr/` in the implementation repository.
5. **Risks and fitness functions.** For each risk, name an automated check that would
   catch the design drifting: a dependency rule between layers, a latency budget in a load
   test, a cost alert. Say when no cheap check exists.
6. **Deliver.** One page plus the diagrams, as described in "Deliver".

Pick framework parts with [references/frameworks.md](references/frameworks.md): use a part
only when it answers a question this solution has.

## Principles

- Constraints and quality scenarios drive the design; technology names come last.
- Prefer the boring option the team already runs, unless a scenario rules it out.
- Show alternatives only for decisions the user still has to make.
- Never invent numbers, costs or vendor limits. Mark assumptions and say how to check them.
- Keep each diagram at about 12 boxes or fewer; split it when it grows.

## Deliver

1. **Architecture page** (Markdown, about 80 lines): context and goal, quality scenarios,
   the views with one paragraph each, decisions table with links to the ADR files, risks
   with fitness functions, open questions. On a revision, add a short "What changed and why"
   section instead of rewriting history away.
2. **Diagrams:** one `.drawio` file per view, checked as in the reference and with
   `python scripts/drawio_check.py <files>`: fix every error, and fix or explain every
   warning (edges through boxes, crossing or running on top of each other, overlapping boxes,
   labels that do not fit their box, edge labels that sit on a box or on another label),
   because its geometry is an estimate. Say they open in app.diagrams.net and in the
   Draw.io Integration extension for VS Code.
3. **Next steps:** what to validate first, ordered by the risk it removes.

Write files only where the user asks; otherwise show them in the conversation.

## Lessons learned

- Route every edge with explicit ports and waypoints and check segments against boxes,
  because the reference's checks passed a diagram whose arrow ran through a container.
- When the Decision Model is still `exploring`, design the recommended alternative, mark
  the page provisional and keep ADRs `proposed`, because a run between agents never reaches
  a decided direction.
- When no implementation repository exists, write the ADRs to an `adr/` folder next to the
  page, because inlining them pushed the page past about 80 lines.
- Put an external system on the top row when it talks to both people, because the
  bottom-row rule forced a crossing.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
