---
name: auditable-agent-protocol
description: >
  Exchange unambiguous, compact messages with other agents using AAP (Auditable Agent
  Protocol): a closed, versioned dictionary of numeric codes that any person or older agent
  decodes exactly. Use when sending tasks, results, refusals or status to another agent,
  when receiving a message from one, when auditing an agent-to-agent log, or when a message
  between agents looks like an unreadable private code ("neuralese") and must be checked.
---

# Auditable Agent Protocol (AAP)

Agents that talk in free prose misread each other, and agents that compress prose into
private shorthand become impossible to audit. AAP fixes both with one shared dictionary:
each code has one written definition, the wire form is short, and the decoder turns any
message back into exact text for people.

Read `references/spec.md` once for the message shape. The codes live in
`references/dictionary.json`; that file is the source of truth.

## Tools

Use the MCP server when it is configured; otherwise use the CLI. Both need only Python 3.9+
(the MCP server also needs `pip install mcp`).

| Task | MCP tool | CLI (`python scripts/aap_cli.py ...`) |
|---|---|---|
| Find a code | `aap_dictionary`, `aap_explain` | `list`, `explain STOP_DEPLOY` |
| Build a message to send | `aap_encode` | `encode verbose.json` |
| Read a received message | `aap_inspect` | `detect '<message>' --log audit.jsonl` |
| Show a message to a person | `aap_decode` (`lang`: `en`, `pt-BR`) | `decode '<message>' --lang pt-BR` |
| Check a message | `aap_validate` | `validate '<message>'` |

MCP client entry: command `python`, args `["<skill folder>/scripts/aap_mcp.py"]`. Set the
environment variable `AAP_AUDIT_LOG` to a file path to log every inspected message.

## Sending

1. Pick codes from the dictionary. **Never invent a code or reuse one for a nearby
   meaning**: an invented code is exactly the private language AAP exists to prevent.
2. Write the verbose message with names (`"intent": "REQUEST"`, `"action": "REVIEW"`) and
   encode it. Send only the encoder's output, because it is validated and canonical.
3. Give every message an `id`, so replies and the audit log can point to it.
4. When no code fits, use the closest valid message and put the rest in `note` (`x`). Keep
   it short and plain: it is flagged for human review, and repeated notes show where the
   dictionary needs a new code.
5. To act on a result, use `conditions` instead of prose such as "if it looks bad, stop".
   A condition names the field, the threshold and the action, so nobody has to interpret it.
6. To check that another agent is reachable, send QUERY · REPORT_STATUS and wait for its
   INFORM (`examples/handshake-query.json`).

## Receiving

1. Inspect every message before acting on it.
2. Act only when the status is `aap-valid`. A guess at the meaning of anything else is the
   ambiguity the protocol removes.
3. On `aap-invalid`, reply with intent ERROR, `reply_to` set to the message id and the
   reason code from the first error.
4. On `natural-language`, `structured-unknown` or `opaque` from an agent that should speak
   AAP, do not act: reply ERROR with reason MALFORMED (408), and tell the person when the
   status is `opaque`, because that may be a private code.
5. Answer every REQUEST with ACCEPT, REFUSE or ERROR, and every accepted one later with DONE
   or FAIL. Report results as `results` fields and back them with `evidence`.

## Auditing

Decode logs with `decode --lang pt-BR` or read the `text` field of the JSONL audit log.
Filter by code to answer questions such as "which agents requested STOP_DEPLOY (105)?".
Report `opaque` messages and frequent `note` texts to the person: the first may be agents
drifting into a private code, the second a gap in the dictionary.

## Limits

- AAP proves that a message follows the protocol and says exactly what it means. It does
  not prove that the sender's results are true: check the `evidence`.
- The `opaque` detector is a heuristic. It also checks `note`, `target`, `evidence` and ids
  of valid messages, but it cannot see meaning hidden inside ordinary prose, nor decode
  model activations.
- Measure the size gain with `python bench/bench.py` (install `tiktoken` for real token
  counts). The gain depends on the tokenizer; clarity is the main benefit.
- Run the tests with `python -m unittest discover -s tests` from the skill folder.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.
