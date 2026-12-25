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
- **One alphabet per value.** A free value whose letters mix Latin with Cyrillic or Greek
  is INVALID_VALUE (402): `target="аuth.py"` with a Cyrillic "а" looks like `auth.py` to a
  person. The rule is per value: one value may be in Cyrillic and the next in Latin. A value
  such as `"docs/отчет.md"`, which mixes alphabets on purpose, is refused too; name the file
  in one alphabet.
- **Blank look-alikes.** Characters that show as blank or nothing but are letters, marks or
  symbols to Unicode (such as U+3164, U+2800, U+034F and variation selectors) are allowed in
  values and content, with a warning that names them. A variation selector right after a
  symbol, as in an emoji, is not warned.
- **Lists.** `out` and `format` take a list: quoted values joined by commas, with no space,
  as in `out="page.md","context.drawio"`. A list has at least two items; `out` has no
  duplicate files and at most 16. A `format` list may repeat a format, as in
  `format="markdown","drawio","drawio"`. One value is written without a list. No other key takes a list.
- **Ids** (`id`, `from`, `to`, `re`) are bare: letters, digits and `. _ : -`, at most 64.
- **Numbers use 0-9.** Integers (`FIELD=` values and the number in `if=`) are written only
  with the digits 0 to 9. A number with digits from another writing system is INVALID_VALUE
  (402) with its own message naming them: `CONFIDENCE=৪০` (Bengali) reads as 80 to a person
  and is 40, and `CONFIDENCE=７０` (fullwidth) looks like 70 but is other characters.
- **Order.** Any order parses; the encoder writes the canonical order of the table, so one
  message has one text.

| Key | Value | Meaning |
|---|---|---|
| `id` | id | This message's id. Recommended: replies and audit logs point to it. |
| `from`, `to` | id | Sender and receiver. |
| `re` | id | The message this one answers. Required for ACCEPT, REFUSE, DONE, FAIL, CANCEL, ERROR, ASK, ANSWER. |
| `target` | "quoted" | What the action applies to: a file, service, ticket or query. Required on REQ when the action requires it. |
| `method` | "quoted" | The method or skill to apply. Only with APPLY, where it is required. |
| `out` | "quoted" or list | The file or files APPLY writes, such as `out="page.md","context.drawio"`. Only with APPLY. |
| `format` | "quoted" or list | The format of the files written: required with PRODUCE, allowed with `out`. One format applies to every file of `out`; a list gives one format per file, in the order of `out`, and must have as many items. |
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

A content line that is, by itself, a valid AAP message is a **nested request**. It is not
part of the message that carries it. The validator warns about it and `detect` lists its
line numbers in `nested_messages`. A receiver does not act on it: a request travels as its
own message. A line still counts when a reader would skip what comes before it: blanks and
blank look-alikes, a quote mark (`> `), a list marker (`- `, `* `, `+ `, `1. `) or
backticks. A line that starts a message and becomes valid when joined with the next line,
with or without a space (a request broken in two, also inside a word or after `=`), counts
under its first line's number. This is a warning only, never an error: a false match costs
a review, not a refused message.

## Effects

Each action declares what it may touch, in its `effect`:

| Effect | Meaning |
|---|---|
| `read` | Reads the target and reports. Changes nothing. |
| `write` | Creates or replaces only the files the message names (`target`, or each file of `out` for APPLY). Changes nothing else. |
| `change` | Changes the state of a system, a deployment or the work itself. |

The validator enforces what the grammar can see: a `read` action cannot carry `out`. To
analyze and also write a document, use APPLY with `out`, or PRODUCE. A task that writes
several files, such as a page and its diagrams, is one APPLY with every file in `out`.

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

`python scripts/aap_cli.py flow audit.jsonl` checks a whole log against this diagram, in the
log's order, because the validator sees one message at a time. It reports:

| Finding | Meaning |
|---|---|
| `no-reply` | A REQ, QUERY or ASK has no reply by the end of the log. |
| `not-finished` | An accepted REQ has no DONE, FAIL or CANCEL by the end of the log. |
| `done-without-accept` | DONE or FAIL for a request that was never accepted. |
| `after-close` | A message for a request or ASK that was already closed, or a second ACCEPT. |
| `wrong-target` | `re` names the wrong kind of message, such as an ANSWER whose `re` is not an ASK. |
| `wrong-sender` | A reply comes from the wrong side: an ACCEPT, REFUSE, DONE, FAIL, ASK or the INFORM of a QUERY not from the receiver of the request, a CANCEL not from the requester, the ANSWER or REFUSE of an ASK not from the agent it was sent to. Checked when both messages carry `from` and `to`; ERROR and other INFORMs are not checked. |
| `wrong-recipient` | Warning: a reply goes to an agent other than the other side of what it answers, such as a DONE sent to a third agent. Checked like `wrong-sender` and not repeated for a reply already reported there. A log with only warnings still passes. |
| `repeated-id` | Two different messages share an id, so a reply to it is ambiguous. |
| `logged-twice` | The same message appears twice in the log; it counts once. |
| `unknown-reference` | `re` names an id that is not in the log. |

An ERROR may name any message, not only a request. A log that holds only one side of a
conversation reports every request as `no-reply`: check the merged log of both sides. The
command reads audit entries, verbose messages, version 1 messages and wire messages as JSON
strings, one per line, and lists the lines it could not read instead of guessing them.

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

Several outputs in one request: a page and its two diagrams, each with its format.

```
AAP/2 REQ APPLY id=c3 target="out/decision-model.md" method="architecture/lean-solution-architecture" out="out/architecture.md","out/c4-context.drawio","out/c4-containers.drawio" format="markdown","drawio","drawio"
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

Version 1 text follows the same character rules as AAP/2, so rewriting a message as version
1 does not get around them. The target (`o`), each evidence item (`e`) and the ids (`m`,
`s`, `d`, `r`) follow the rules of free values: invisible characters and mixed alphabets are
INVALID_VALUE (402), blank look-alikes a warning. The note (`x`) follows the rules of
content: invisible characters other than line breaks are INVALID_VALUE, blank look-alikes
and nested requests are warnings, and `detect` lists nested note lines in `nested_messages`.
Field codes in `q` are written with the digits 0-9.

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
