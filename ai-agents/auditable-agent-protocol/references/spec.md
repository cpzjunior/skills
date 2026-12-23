# AAP: Auditable Agent Protocol, version 2

## Guiding principle

**Practical and performant for agents, auditable and safe for humans: an auditable
neuralese.** Every change to the protocol is judged by both halves:

- **For agents:** short messages, no ambiguity, one way to say each thing, nothing to
  interpret.
- **For humans:** any person reads a message without a decoder, any message can be checked
  mechanically, and nothing travels that a person could not see.

A change that helps one half and hurts the other needs evidence (see `bench/results.md`).

AAP is a closed dictionary of words plus a strict one-line grammar. It does not decode
codes that agents invent on their own, nor model activations. It prevents private codes by
giving agents a shared vocabulary, and flags messages that leave it.

## Message

```
AAP/2 REQ REVIEW id=m1 from=planner to=reviewer target="auth.py" focus=SECURITY if=SEVERITY>=3:STOP_DEPLOY
```

A message is a **header line**, then optionally a **blank line** and a **content** block:

```
AAP/2 ASK id=a6 from=architect to=coordinator re=c3

What monthly budget can the first release count on?
```

### Header

`AAP/2`, the intent word, the action word when there is one, then `key=value` pairs, all
separated by exactly one space.

- **Words.** Every upper-case word must be in `dictionary.json`, with one definition. An
  unknown word is UNKNOWN_CODE (400). Words are the dictionary names, except REQUEST,
  whose word is `REQ`.
- **Keys.** Lower-case keys are the grammar below. An unknown key is MALFORMED (408), and
  so is a repeated key, except `ev` and `if`, which repeat.
- **Free values** (`target`, `method`, `out`, `format`, `ev`) are always in double quotes.
  Inside, `\"` is a quote and `\\` a backslash; no other escape exists. At most 512
  characters. Control characters, zero-width and bidirectional marks and any space other
  than the plain space are INVALID_VALUE (402), because a person could not see them.
- **Ids** (`id`, `from`, `to`, `re`) are bare: letters, digits and `. _ : -`, at most 64.
- **Order.** Any order parses; the encoder writes the canonical order of the table, so one
  message has one text.

| Key | Value | Meaning |
|---|---|---|
| `id` | id | This message's id. Recommended: replies and audit logs point to it. |
| `from`, `to` | id | Sender and receiver. |
| `re` | id | The message this one answers. Required for ACCEPT, REFUSE, DONE, FAIL, CANCEL, ERROR, ASK, ANSWER. |
| `target` | "quoted" | What the action applies to: a file, service, ticket or query. Required on REQ when the action requires it. |
| `method` | "quoted" | The method or skill to apply. Only with APPLY, where it is required. |
| `out` | "quoted" | The file APPLY writes. Only with APPLY. |
| `format` | "quoted" | The format of the file written: required with PRODUCE, allowed with `out`. |
| `focus` | WORD,WORD | Focus words, comma-separated, no duplicates. |
| `FIELD` | integer | A result, such as `CONFIDENCE=70`. Only on INFORM, DONE, FAIL, ANSWER. Respects the field's `min` and `max`. |
| `ev` | "quoted" | Evidence for a result, such as `file:line` or a URL. Repeats. |
| `if` | FIELD op integer:ACTION | Only on REQ: after the action, if the result field compares true, also do ACTION on the same target. Operators: `>=`, `<=`, `==`, `!=`, `>`, `<`. Repeats; runs in order. |
| `reason` | WORD | Reason word. Required for REFUSE, FAIL, ERROR. |

### Content

Prose for what the header cannot say: the question of an ASK, the answer of an ANSWER,
the description of open work. It follows exactly one blank line, has at most 2,000
characters, and may contain line breaks but no other invisible characters.

Content is **unverified text**. The protocol checks its size, its characters and that it
does not look like an encoding; it does not check its meaning. Decoders and the audit log
label it as unverified (`unverified_content`). Anything the header can say goes in the
header.

## Effects

Each action declares what it may touch, in its `effect`:

| Effect | Meaning |
|---|---|
| `read` | Reads the target and reports. Changes nothing. |
| `write` | Creates or replaces only the files the message names (`target`, or `out` for APPLY). Changes nothing else. |
| `change` | Changes the state of a system, a deployment or the work itself. |

The validator enforces what the grammar can see: a `read` action cannot carry `out`. To
analyze and also write a document, use APPLY with `out`, or PRODUCE.

## Conversation flow

```
REQ     ──► ACCEPT ──► DONE | FAIL
        │      └─► ASK ──► ANSWER            (any number, before DONE or FAIL)
        ├─► REFUSE
        └─► ERROR        (the request broke the protocol)
QUERY   ──► INFORM | REFUSE | ERROR
CANCEL  (by the requester, any time before DONE)
```

ASK and ANSWER let the receiver of a request ask the requester for what it needs, without
escalating to a human. `re` of an ASK names the request; `re` of an ANSWER names the ASK.

## Examples

Review with a condition:

```
AAP/2 REQ REVIEW id=m1 from=planner to=reviewer target="auth.py" focus=SECURITY if=SEVERITY>=3:STOP_DEPLOY
AAP/2 DONE REVIEW id=m3 re=m1 target="auth.py" SEVERITY=3 FINDINGS_COUNT=2 ev="auth.py:42" ev="auth.py:88"
```

Open work: apply a method and write the result.

```
AAP/2 REQ APPLY id=c2 target="ideas/citizen-newsletter/README.md" method="business/decision-architecture" out="out/decision-model.md" format="markdown" focus=COST,CORRECTNESS

Frame the main decision of building this.
```

Handshake (hello world): ask for the other agent's status and wait for the INFORM.

```
AAP/2 QUERY REPORT_STATUS id=m1 from=agent-a to=agent-b
AAP/2 INFORM REPORT_STATUS id=m2 from=agent-b to=agent-a re=m1

Hello, world!
```

### CONFIDENCE

CONFIDENCE is the sender's probability, in percent, that the reported result is correct:
that someone who checks its evidence would confirm it. It is not effort, completeness, or a
forecast that the result will survive later changes. A result resting on an assumption
counts as correct when it is correct under that assumption; state the assumption in
content. Use it in a condition only with that meaning, for example `if=CONFIDENCE<60:...`.

## Versioning

- A word or code is never reused or redefined. A changed meaning gets a new entry.
- New entries carry `since` and raise `version`. A receiver that lacks a version answers
  ERROR with VERSION_MISMATCH instead of guessing.
- Add an entry only when agents repeatedly need content for the same meaning; that is the
  evidence that the dictionary has a gap.

## Version 1: the JSON form (still decoded)

Version 1 messages are JSON objects with numeric codes, such as
`{"v":1,"m":"m1","i":1,"a":100,"p":{"o":"auth.py","f":[200]}}`. The tools still decode,
validate and detect them. Entries with `since: 2` (ASK, ANSWER, APPLY, PRODUCE) are not
version 1 codes. Version 1 keys: `v` version, `m` id, `s` from, `d` to, `r` reply_to, `i`
intent, `a` action, `p` params (`o` target, `f` focus, `q` results, `e` evidence), `c`
conditions (`w` [field, operator, integer], `a` action), `k` reason, `x` note. A repeated
key is MALFORMED. A note becomes content when a message is re-encoded as AAP/2.

## Detection of non-AAP messages

`detect` sorts any message into: `aap-valid`, `aap-invalid`, `structured-unknown` (JSON
without a shared dictionary), `natural-language` or `opaque` (looks like an invented code
or an encoding).

The `opaque` check also runs on the free text of a valid message: content (note in version
1), quoted values, evidence and ids. A valid message whose free text looks like base64,
long hex or symbol shorthand is `opaque`, with `envelope_valid: true` and `opaque_fields`
naming the fields. Paths, URLs, UUIDs and 40- or 64-character hex digests pass.

The check is a heuristic. It cannot reveal meaning hidden in ordinary prose, and a sender
can split an encoding into word-sized pieces to evade it.
