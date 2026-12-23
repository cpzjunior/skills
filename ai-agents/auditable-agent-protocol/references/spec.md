# AAP: Auditable Agent Protocol, version 1

AAP is a closed dictionary of numeric codes plus a strict JSON shape for messages between
agents. Its goals, in order:

1. **No ambiguity.** Every code has one written definition. A receiver never interprets
   tone or wording.
2. **Efficiency.** Codes and one-letter keys keep messages short.
3. **Auditability.** Any person, or any agent that can read `dictionary.json`, decodes a
   message exactly. Readability lives in the decoder, not in the wire message.

AAP does not decode codes that agents invent on their own, nor model activations. It
prevents private codes by giving agents a shared one, and flags messages that leave it.

## Wire form

A message is one JSON object, serialized with no spaces and keys in the order below.
Unknown keys are errors. A repeated key, at any depth, is MALFORMED (408): parsers keep only
one of the values, so the raw text and the parsed message would say different things.

| Key | Verbose name | Type | Rule |
|---|---|---|---|
| `v` | `version` | integer | Required. Dictionary version. |
| `m` | `id` | string | Message id. Recommended: replies and audit logs point to it. |
| `s` | `from` | string | Sender id. |
| `d` | `to` | string | Receiver id. |
| `r` | `reply_to` | string | Id of the message answered. Required for ACCEPT, REFUSE, DONE, FAIL, CANCEL, ERROR. |
| `i` | `intent` | intent code | Required. |
| `a` | `action` | action code | Required for REQUEST and QUERY. |
| `p` | `params` | object | See below. |
| `c` | `conditions` | list | Only on REQUEST. See below. |
| `k` | `reason` | reason code | Required for REFUSE, FAIL, ERROR. |
| `x` | `note` | string | Free text. Outside the protocol: always flagged for review. |

### Params (`p`)

| Key | Verbose name | Type | Rule |
|---|---|---|---|
| `o` | `target` | string | What the action applies to: a file, service, ticket or query. Required on REQUEST when the action lists `target` in `requires`. |
| `f` | `focus` | list of focus codes | Aspects to prioritize. No duplicates. |
| `q` | `results` | object: field code (as string) → integer | Only on INFORM, DONE, FAIL. Values respect the field's `min`/`max`. |
| `e` | `evidence` | list of strings | References that support the result, such as `file:line` or URLs. |

### Conditions (`c`)

Each item is `{"w": [field, operator, integer], "a": action}`. Meaning: after performing the
requested action, if its result field compares true, also perform action `a` on the **same
target**. Operators: `>=`, `<=`, `==`, `!=`, `>`, `<`. Conditions run in list order. The
receiver reports their outcome in its DONE message.

## Code ranges

Each category has its own range, so a number alone tells its category.

| Range | Category | Use |
|---|---|---|
| 1–99 | intent | What the message does: request, inform, accept, refuse, done, fail, query, cancel, error. |
| 100–199 | action | The operation requested or reported. |
| 200–299 | focus | Aspects to prioritize. |
| 300–399 | field | Measurable results, usable in `q` and in conditions. |
| 400–499 | reason | Why something was refused, failed or rejected. |

The codes and their definitions are in `dictionary.json`. That file is the source of truth.

### CONFIDENCE (303)

CONFIDENCE is the sender's probability, in percent, that the reported result is correct:
that someone who checks its `evidence` would confirm it. It is not effort, completeness, or
a forecast that the result will survive later changes. A result resting on an assumption
counts as correct when it is correct under that assumption; state the assumption in `note`.
Send it only when you can estimate it, and use it in a condition only with that meaning,
for example `[303, "<", 60]`: "if the result is more likely wrong than this threshold allows".

Version 1 first said only "Sender's confidence in the result, in percent", which left the
measure open. The scale and unit are unchanged, so this clarification keeps version 1.

## Conversation flow

```
REQUEST ──► ACCEPT ──► DONE | FAIL
        └─► REFUSE
        └─► ERROR      (the request broke the protocol)
QUERY   ──► INFORM | REFUSE | ERROR
CANCEL  (by the requester, any time before DONE)
```

## Example

Prose: "Review auth.py for security. If anything is high severity or worse, block its
deployment."

```json
{"v":1,"m":"m1","s":"planner","d":"reviewer","i":1,"a":100,"p":{"o":"auth.py","f":[200]},"c":[{"w":[300,">=",3],"a":105}]}
```

Decoded:

```
[m1] planner → reviewer (dictionary v1)
REQUEST (1) · REVIEW (100)
  target: auth.py
  focus: SECURITY (200)
  IF SEVERITY (300) >= 3 → STOP_DEPLOY (105)
```

Reply:

```json
{"v":1,"m":"m3","r":"m1","i":5,"a":100,"p":{"o":"auth.py","q":{"300":3,"301":2},"e":["auth.py:42","auth.py:88"]}}
```

## Example: handshake (hello world)

To check that another agent is reachable, ask for its status and wait for an INFORM that
answers it. Files: `examples/handshake-query.json`, `examples/handshake-reply.json`.

```json
{"v":1,"m":"m1","s":"agent-a","d":"agent-b","i":7,"a":112}
{"v":1,"m":"m2","s":"agent-b","d":"agent-a","r":"m1","i":2,"a":112}
```

```
[m1] agent-a → agent-b (dictionary v1)
QUERY (7) · REPORT_STATUS (112)

[m2] agent-b → agent-a (dictionary v1)
INFORM (2) · REPORT_STATUS (112)
  reply to: m1
```

The traditional "Hello, world!" has no code, so it travels as a `note`
(`examples/hello-world.json`). The message stays valid, and the note is flagged for review
like any free text:

```json
{"v":1,"m":"m2","s":"agent-b","d":"agent-a","r":"m1","i":2,"a":112,"x":"Hello, world!"}
```

## Versioning

- Codes are never reused or redefined. A changed meaning gets a new code.
- Adding codes raises `version`. A receiver that lacks a version answers ERROR with
  `VERSION_MISMATCH` (409) instead of guessing.
- Add a code only when agents repeatedly need free text (`x`) for the same meaning; that is
  the evidence that the dictionary has a gap.

## Detection of non-AAP messages

`detect` sorts any message into: `aap-valid`, `aap-invalid`, `structured-unknown` (JSON
without a shared dictionary), `natural-language` or `opaque` (looks like an invented code
or an encoding).

The `opaque` check also runs on the free text of a valid message: `note`, `target`,
`evidence` and the ids. A valid envelope whose free text looks like base64, long hex or
symbol shorthand is `opaque`, with `envelope_valid: true` and `opaque_fields` naming the
fields, because an encoding there would otherwise pass as `aap-valid`. Paths, URLs, UUIDs
and 40- or 64-character hex digests pass.

The check is a heuristic. It cannot reveal meaning hidden in ordinary prose, and a sender
can split an encoding into word-sized pieces to evade it.
