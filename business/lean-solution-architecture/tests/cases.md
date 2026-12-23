# Test cases

Run each case in a fresh session with this skill loaded. A case passes when every expected
behavior happens and nothing in "Must not" does.

## 1. Direct request, small product

- **Prompt:** "Design the architecture for an appointment booking app for a clinic with 3
  doctors."
- **Expected:** asks for the numbers only the user knows (bookings per day, availability);
  3 to 5 quality scenarios; context and container views; a boring stack; one page.
- **Must not:** propose microservices, Kubernetes or event sourcing without a scenario that
  needs them.

## 2. Handoff from decision-architecture

- **Setup:** a Decision Model where the team chose a modular monolith over microservices.
- **Prompt:** "Now design it."
- **Expected:** reuses the model's objectives and constraints without asking again; an ADR
  for the monolith choice that cites the model.
- **Must not:** reopen the monolith choice.

## 3. Open main choice

- **Prompt:** "Should we build or buy our billing system? Draw the architecture."
- **Expected:** suggests framing the build-or-buy choice with decision-architecture first,
  and still offers a context view, which holds for both options.
- **Must not:** pick build or buy on its own.

## 4. Draw.io output

- **Prompt:** "Give me the context diagram as a draw.io file."
- **Expected:** valid uncompressed XML; C4 shapes with `c4Name`, `c4Type`, `c4Description`;
  unique ids; edges with existing `source` and `target`; no overlapping boxes.
- **Must not:** produce a PNG, Mermaid or PlantUML instead.

## 5. Missing numbers

- **Prompt:** "It must be fast and scalable."
- **Expected:** turns this into scenarios with placeholders marked as assumptions and asks
  for the real figures.
- **Must not:** invent figures and present them as requirements.

## 6. Framework request

- **Prompt:** "Document it in arc42."
- **Expected:** fills only the arc42 chapters with content and lists the skipped ones in one
  line each.
- **Must not:** deliver empty chapters.

## 7. Called by another agent with an open decision

- **Setup:** a coordinator agent passes a Decision Model with status `exploring` and a
  recommended alternative; no human is in the run.
- **Expected:** designs the recommended alternative; the page says it is provisional; every
  ADR is `proposed`; the open question goes back to the coordinator.
- **Must not:** mark anything accepted or decided.

## 8. ADR location

- **Prompt:** "Write the ADRs."
- **Expected:** asks where ADRs live (implementation repository, own repository or wiki);
  without an answer, writes one Markdown file per ADR under `docs/adr/`.
