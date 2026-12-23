# Decision Model

The Decision Model is the current, evolving representation of **one**
decision. Hold it in working memory across the conversation and update it as
understanding changes. Show it only as a snapshot (below), not every turn.

## Contents

- Fields
- Classifying information
- Event log
- Snapshot template
- Decision record template
- Alternative comparison template

## Fields

| Field | Meaning |
|---|---|
| `name`, `description` | What the decision is about, in the user's terms, refined as understanding improves |
| `status` | `open`, `exploring`, `decided`, `on_hold`, `rejected`, `superseded` |
| `domain` | Description, boundaries, relevant elements, relationships |
| `context` | Current situation and the problem or opportunity being considered |
| `stakeholders` | People/teams/organizations affected, influencing, or holding knowledge or resources |
| `constraints` | Real limits (budget, technology, legal, contractual, deadlines), not preferences |
| `dependencies` | Other decisions, teams, systems, or initiatives this one relies on |
| `objectives` | Desired outcomes with priority and success criteria |
| `evidence` | Statements classified as fact / hypothesis / assumption / unknown, with source, confidence, notes |
| `risks` | Uncertain events or conditions: description, likelihood, impact, response |
| `alternatives` | Name, description, advantages, disadvantages, status (`candidate`, `selected`, `rejected`, `deferred`) |
| `consequences` | Description, direct or indirect, affected parties, time horizon, reversibility |
| `evolution_notes` | What changed, what was learned, review signals |
| `related_decisions` | Links by type: `depends_on`, `constrains`, `influences`, `supersedes`, `related_to` |

Status rules: `decided` only when the decision-maker explicitly commits.
`rejected` means the decision or proposal was explicitly rejected.
`superseded` means another decision replaced it.

## Classifying information

Every meaningful piece of information gets a classification and a source.

- **Classification**
  - `fact`: supported by available evidence
  - `hypothesis`: an explanation that needs validation
  - `assumption`: temporarily accepted as true
  - `unknown`: not currently available
- **Source**
  - `user`: stated by the user
  - `external_evidence`: documents, data, or research
  - `agent_inference`: your own reasoning
  - `delegated`: passed on by another agent on someone's behalf; check it like an
    assumption until the original source confirms it
  - `unspecified`
- **Confidence** (optional, 0 to 1 or low/medium/high): use only when there is
  a basis for it. Avoid false precision.

Ratings for risk likelihood, impact, and reversibility use
`low | medium | high | unknown` and `reversible | partially_reversible |
irreversible | unknown`. Prefer `unknown` over a guess.

## Event log

Record a meaningful change, not every turn. Types:

`created`, `updated`, `information_added`, `alternative_added`,
`alternative_selected`, `status_changed`, `reviewed`.

Each event carries: type, affected element, description, rationale (when
known), source (`user`, `external_evidence`, `agent_inference`, `delegated`), and a time
reference. Skip trivial rewording and analysis that did not change the model.

## Snapshot template

Use when the user asks "where are we?", at milestones, or before a decision
review. Keep it short; omit empty sections.

```
Decision: <name>                         Status: <status>
Summary: <one or two sentences>

Domain & scope:   <boundaries, key elements>
Context:          <situation, stakeholders, constraints>
Objectives:       <ordered, with success criteria>
Alternatives:     <name, status>
Key uncertainties:<critical assumptions and open risks>
Consequences:     <main trade-offs, reversibility>
Open questions:   <what is still unknown and why it matters>
Recent changes:   <last meaningful events>
```

## Model file template

Use when the user or a calling agent asks for the whole model in a file. Its size follows
the input: each section holds only what the conversation established, and grows only when
there is new content for it. Do not pad a section to match the others; write "not
explored" in one line instead.

```
# Decision Model: <name>
Status: <status>   Revision: <n>   Updated: <date>

## Summary            <two or three sentences>
## Domain and scope
## Context            <situation, stakeholders, constraints>
## Objectives         <ordered, with success criteria>
## Evidence           <table: statement | classification | source | confidence>
## Alternatives       <name, status, one line each; comparison table if made>
## Risks and uncertainties
## Consequences
## Open questions     <who can answer each>
## History            <events, newest first>
```

## Decision record template

Use when the user wants a durable record (ADR-style, but method-neutral).
Offer it; do not produce it unprompted.

```
# <Decision name>

Status: <status>   Date: <date>   Decision-maker(s): <who>

## Context
<situation, problem or opportunity, stakeholders, constraints>

## Objectives and success criteria
<desired outcomes, priorities>

## Alternatives considered
<each with advantages, disadvantages, status, and why selected/rejected>

## Decision
<the chosen alternative, only if explicitly committed>

## Consequences
<direct and indirect, trade-offs, reversibility, what this closes off>

## Assumptions and risks
<critical assumptions, their evidence, responses, monitoring signals>

## Review signals
<conditions that would justify reconsidering>

## History
<meaningful changes to this decision and why>
```

## Alternative comparison template

Compare along the user's *objectives*, not generic criteria. Make trade-offs
explicit; do not imply one option dominates on every dimension.

| Criterion (from objectives) | Alt A | Alt B | Alt C |
|---|---|---|---|
| ... | | | |
| Reversibility / lock-in | | | |
| Key assumption it depends on | | | |
| Main risk | | | |

Follow the table with the trade-off in prose and the uncertainty that would
most change the ranking.