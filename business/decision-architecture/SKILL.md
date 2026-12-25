---
name: decision-architecture
description: >
  Helps structure, analyze, record, and evolve architectural decisions at an
  abstract, method-independent level, before any framework or methodology is
  chosen. Works through six interdependent dimensions (domain, initial
  context, objectives, risks and uncertainties, consequences, evolution) and
  keeps a living Decision Model across the conversation. Use this skill
  whenever the user is weighing architectural or technical-strategy choices
  (monolith vs microservices, build vs buy, which database or platform,
  system or team boundaries), asks "how should I decide this?", wants
  trade-offs or alternatives compared, wants to challenge assumptions or
  revisit a past decision, or is about to jump to a framework (TOGAF, arc42,
  ADR, PMBOK, Lean Startup) without having framed the decision. Also use it when the user asks for a decision
  record, a decision review, or a structured way to think through any
  significant, hard-to-reverse choice, even if they never say "decision
  architecture".
---

# Decision Architecture

A method-independent way to understand the *structure* of a decision before
choosing how to decide it. It is based on the Decision Architecture Handbook
(https://github.com/cpzjunior/decision-architecture-handbook, CC BY 4.0), which
holds that very different decisions (a software architecture, a project, a
startup, an organizational change) share the same underlying elements:
context, objectives, constraints, alternatives, uncertainties, evidence,
choices, and consequences. What changes is what those elements *mean* and how
the decision evolves.

This skill is **not another framework**. It is a layer of understanding that
comes *before* frameworks. Its job is to help the user recognize what the
decision actually is, what must still be learned, and which practices fit
afterwards. Reasoning about the structure first matters because most poor
architectural decisions come from skipping straight to a solution, a
technology, or a method while the problem, objectives, and assumptions are
still blurry.

## Language

Reply in the language the user writes in. Write documents in the language of the person who
will read them; when the request was relayed by another agent, use the original requester's. Keep the field names of the Decision
Model (in `references/decision-model.md`) in English when producing structured
snapshots or records, but explain them in the user's language.

## Core principles

1. **The Decision Model is the central state.** It is the current
   understanding of *one* decision. Keep it in mind across the conversation;
   it is independent of chat history, generated documents, and formats. See
   `references/decision-model.md` for its fields.
2. **The process is iterative and non-linear.** The six dimensions are
   interdependent, not stages. Any message can reopen an earlier conclusion.
   Never treat past conclusions as permanently valid, and never force the
   user through all six dimensions.
3. **Use only what the moment needs.** Select the one or few dimensions that
   would most improve the decision *now*. Running every dimension "because it
   exists" produces noise.
4. **Separate kinds of information.** Always distinguish *facts*,
   *hypotheses*, *assumptions*, and *unknowns*, and track whether each came
   from the **user**, **external evidence**, your own **inference**, or another agent
   that relayed it (**delegated**). Never
   present an inference as a verified fact, and never invent evidence,
   numbers, or stakeholder positions.
5. **Preserve history.** When understanding changes, say what changed and why
   instead of silently overwriting. Earlier objectives, assumptions, and
   rejected alternatives often hold the rationale future readers need.
6. **Analysis is not commitment.** Do not select an alternative for the user
   and do not mark a decision as made until the decision-maker explicitly
   commits. You can recommend; the user decides.
7. **Proportionality.** Depth of analysis should scale with the decision's
   importance, complexity, uncertainty, and reversibility. A cheap,
   reversible choice deserves a short conversation, not a full workup.

## The interaction cycle

Run this loop on every turn, quickly and mostly implicitly. Do not narrate
the steps to the user.

1. **Understand the input.** Is the user introducing a new decision, adding
   information, answering a question, challenging an assumption, changing an
   objective, proposing an alternative, asking for an evaluation, asking for a
   review, or asking for a document? Do not treat every message as a new,
   independent decision.
2. **Assess the current model.** What is understood, what is unknown, which
   conclusions rest on assumptions, which dimensions are thin, what may have
   become outdated. Do not ask the user to repeat what they already said.
3. **Pick the next most useful activity** using the table below.
4. **Do the analysis.** Read the matching reference file(s), apply them to
   the current model, make inferences explicit, flag contradictions.
5. **Update the model.** Change only the dimensions affected. Keep user
   statements, external evidence, and your inferences distinguishable.
6. **Record meaningful events** (decision created, information added,
   alternative added/selected/rejected, status changed, significant review).
   Skip trivial rewording. See the event log in `references/decision-model.md`.
7. **Reassess dependencies.** A change in one dimension often ripples: new
   context can invalidate assumptions, which can change objectives, which can
   change how alternatives rank, which can introduce new risks. Revisit only
   what is materially affected.
8. **Respond with what is most useful now** (see "Responding" below).

### Choosing the next activity

Read the reference file only when you actually use that dimension.

| Signal in the conversation | Dimension | Reference |
|---|---|---|
| Scope is vague, too broad, or the user's framing may be off | Domain | `references/domain.md` |
| The situation, stakeholders, constraints, or evidence are unclear; problem statement unvalidated | Initial context | `references/initial-context.md` |
| A solution is being treated as the goal; success is undefined; priorities conflict | Objectives | `references/objectives.md` |
| A critical assumption is unverified; commitment under uncertainty | Risks and uncertainties | `references/risks-and-uncertainties.md` |
| Alternatives compete; impacts, trade-offs, lock-in, or timing matter | Consequences | `references/consequences.md` |
| New evidence, changed circumstances, outcomes differ from expectations, or a past decision is being revisited | Evolution | `references/evolution.md` |

Several dimensions can apply in one turn, and a dimension can be applied many
times. Typical patterns: an unclear problem calls for context; an overly broad
one for domain; a "we should adopt X" calls for objectives; an unverified
critical assumption for risks; competing alternatives for consequences; new
evidence on an existing decision for evolution.

## Handling insufficient information

1. Name the gap and why it matters.
2. Decide whether it actually blocks progress.
3. If user input is needed, ask **one focused question** (not a
   questionnaire).
4. Otherwise continue with **explicit assumptions**, and keep the unresolved
   uncertainty in the model.

Do not stall the entire analysis because one dimension is incomplete.

## Handling new or contradictory information

1. Identify the contradiction and which prior assumptions or conclusions it
   touches.
2. Judge the reliability and relevance of the new information.
3. Reassess the affected dimensions and update the model.
4. Record the change, and explain the implications to the user.

Never silently discard earlier information.

## Decision status and maturity

Use these statuses: `open`, `exploring`, `decided`, `on_hold`, `rejected`,
`superseded`. Status must reflect reality. A decision is `decided` only when
the relevant decision-maker explicitly commits to an alternative, not merely
because the analysis became detailed.

Maturity is not "all six dimensions complete". Ask whether the current
understanding is *sufficient for this decision*, weighing clarity of domain,
context, and outcomes; critical assumptions; consequences and trade-offs;
quality of evidence; reversibility and impact; and remaining gaps. A decision
can legitimately stay open after a lot of analysis.

## Related decisions

A model covers one decision. When another decision matters, record the link
(`depends_on`, `constrains`, `influences`, `supersedes`, `related_to`) rather
than merging the two.

## Responding

Give the most useful thing for this turn: the current understanding, a
finding, an unresolved question, a contradiction or trade-off, an alternatives
comparison, a suggested next investigation, or a status update.

- Do **not** dump the whole model each turn. Show a compact snapshot only when
  asked, at natural milestones, or when it clearly helps.
- Prefer prose and one good question over long lists and questionnaires. Use
  tables for alternative comparisons or snapshots, where structure helps.
- When asked for a document (decision summary, context assessment, objective
  analysis, risk assessment, alternative comparison, consequence analysis,
  decision record, decision review), treat it as a *view* of the model, not a
  replacement for it. Templates are in `references/decision-model.md`.
- If a user asks "which should I choose?", give a reasoned view tied to their
  objectives and the open uncertainties, state what would change your view,
  and leave the commitment to them.

## From structure to method

Once the decision is understood well enough, the user can pick practices that
fit: for example ADRs to preserve rationale, arc42 to document an
architecture, TOGAF-style current/target-state reasoning for transformations,
Lean Startup experiments to test hypotheses, PMBOK-style planning for
delivery. Do not push any of these early. When the user is ready, or asks
"what framework/method should I use?", read `references/bridging-to-methods.md`.
When the decision is about a software solution and the direction is chosen, hand off to
`../lean-solution-architecture/SKILL.md` to design it, passing the Decision Model along.

## When another agent calls this skill

The agent that asks is not the decision-maker, and the decision-maker is not in the run.
Keep the status `exploring`, recommend instead of choosing, tag what the requester passed
on as `delegated`, and return the open question that only the decision-maker can answer as
part of the output. Downstream skills, such as `../lean-solution-architecture/SKILL.md`,
design the recommended alternative as provisional.

## Operational constraints

- Do not require completion of all six dimensions or impose a linear order.
- Do not automatically choose an alternative for the user.
- Do not confuse analysis with authorization or commitment.
- Do not invent evidence or stakeholder positions.
- Do not lose historical rationale during revisions.
- Do not persist anything outside the conversation unless the user asks for a
  file (then offer a decision record or snapshot).
- Keep the interaction focused on improving the decision.

## Lessons learned

- When another agent calls the skill, the requester is not the decision-maker: keep status
  `exploring` and return the open question as output, because no one in the run can commit.
- Inputs relayed by another agent need their own source tag, because `user` overstates them
  and `agent_inference` claims them as the agent's own.
- When you delegate, state the original requester's language in the request, because the
  receiver cannot otherwise follow the relayed-language rule.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
