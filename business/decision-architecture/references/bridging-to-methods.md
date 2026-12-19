# Bridging to Methods and Frameworks

Decision Architecture is a layer of understanding *before* method choice. Use
this file only when the user asks which framework/method to use, or when the
decision is mature enough that a method would now help. The point is to let
the structure of the decision suggest the practice, not the reverse.

## Principles

- Frameworks are not interchangeable, and they do not need to be. What
  transfers across them is the *concepts* (current vs desired state, evidence
  and hypotheses, recorded rationale, constraints, alternatives,
  consequences), not the frameworks themselves.
- Do not recommend a framework because it is popular. Recommend a practice
  because a specific need in the Decision Model calls for it.
- Match effort to the decision. A small reversible choice rarely needs a
  formal method.
- Offer the choice as a suggestion with the reason, and say what the method
  will *not* give the user.

## Mapping needs in the model to practices

| Need visible in the model | Practices that commonly fit |
|---|---|
| Rationale, context, and consequences must survive over time | ADR (Architecture Decision Records) |
| An architecture and its decisions must be documented and communicated | arc42 |
| Moving from a current state to a target state: gaps, transition, governance | TOGAF-style architecture development |
| Critical hypotheses can be tested cheaply before committing | Lean Startup-style experiments, spikes, prototypes, pilots |
| Delivery, scope, schedule, and resources must be organized after the choice | PMBOK-style project management |
| Several quantifiable criteria with clear weights | A weighted decision matrix |
| Exposure to specific failure modes dominates | A formal risk register or pre-mortem |

This table is a starting point, not a rule. Treat any mapping as a hypothesis
the user can reject.

## How to hand off

1. State which part of the model motivates the suggestion
   ("Your main open issue is an unvalidated assumption about load, so a small
   experiment may beat more analysis").
2. Offer to prepare the input for that method from the model (for instance, a
   draft ADR from the decision record template in `decision-model.md`).
3. Keep the Decision Model as the source of truth; documents produced for a
   method are views of it, and the model keeps evolving after them.

## Reference

Decision Architecture Handbook, CC BY 4.0:
https://github.com/cpzjunior/decision-architecture-handbook