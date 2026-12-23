# Picking framework parts

Use a part when the question in the first column exists for this solution. Skip the rest,
and say so in one line, so the reader knows it was a choice and not an oversight.

| Question the solution has | Part to use | Leave out |
|---|---|---|
| Who uses it and which systems does it talk to? | C4 system context | Full arc42 chapter 3 prose |
| What runs where, and how do the parts talk? | C4 containers | Deployment views, unless hosting is a risk |
| How does one risky container work inside? | C4 components, for that container only | Components for every container |
| How fast, available, secure or cheap must it be? | Quality attribute scenarios (ATAM style) | A full ATAM workshop |
| Which choices will hurt to undo? | ADR (context, decision, consequences) | ADRs for reversible choices |
| What must the team never break? | Fitness functions in CI | Manual architecture reviews as the only check |
| Is the design still right after months? | Re-run the scenarios against production metrics | Rewriting the documents |
| Does the organization need a target state and a roadmap? | TOGAF-style current and target state, one page | The full ADM cycle |
| Must the document follow a known template? | arc42 headings, filled only where there is content | Empty arc42 chapters |

## Minimal ADR

```markdown
# ADR-NNN: <decision in a few words>

Status: proposed | accepted | superseded by ADR-NNN
Context: the forces and the quality scenario this serves.
Decision: what was chosen.
Alternatives: what else was considered and why not.
Consequences: what gets easier, what gets harder, what to watch.
```
