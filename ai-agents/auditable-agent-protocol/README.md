| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](SKILL.md) |
|---|---|---|

# Auditable Agent Protocol (AAP)

A shared, closed dictionary of words and a one-line grammar for messages between AI
agents. **Practical and performant for agents, auditable and safe for humans: an auditable
neuralese.** Messages are short and unambiguous, a person reads them without a decoder,
and the tools check every one, so agents get efficiency without drifting into a private
code nobody can audit.

```
AAP/2 REQ REVIEW id=m1 target="auth.py" focus=SECURITY if=SEVERITY>=3:STOP_DEPLOY
```

Every upper-case word is in `references/dictionary.json` with one definition. Free values
such as paths are quoted. Prose that the header cannot say goes after a blank line as
`content`, which is size-limited, checked for hidden encodings and logged as unverified.

## Hello, world

Every new language starts with "Hello, world!", so AAP does too. Agent A asks whether agent
B is there, and B answers. Run from this folder:

```bash
python scripts/aap_cli.py encode examples/handshake-query.json
# AAP/2 QUERY REPORT_STATUS id=m1 from=agent-a to=agent-b

python scripts/aap_cli.py encode examples/hello-world.json
# AAP/2 INFORM REPORT_STATUS id=m2 from=agent-b to=agent-a re=m1
#
# Hello, world!

python scripts/aap_cli.py decode "$(python scripts/aap_cli.py encode examples/hello-world.json)"
# [m2] agent-b → agent-a (AAP/2)
# INFORM · REPORT_STATUS
#   reply to: m1
#   content (unverified text: the protocol checks its form, not its meaning):
#     Hello, world!
```

"Hello, world!" has no word in the dictionary, so it travels as content. The message is
valid, and the content is marked as unverified, like any text outside the dictionary. The
handshake itself needs no content: `examples/handshake-reply.json`.

The same greeting outside the protocol:

```bash
python scripts/aap_cli.py detect "Hello, world!"                # natural-language
python scripts/aap_cli.py detect "HW#a>b!!ok//7x9q2k3j4h5g6f"   # opaque
```

## Use

| Command | What it does |
|---|---|
| `encode <file> [--version 1]` | Verbose JSON with names → AAP/2 text (or the old JSON form) |
| `decode <message> [--lang pt-BR]` | AAP/2 text or version 1 JSON → readable text |
| `validate <message>` | Checks a message against the grammar and the dictionary |
| `detect <message> [--log audit.jsonl]` | Classifies any message and decodes it when it is AAP |
| `explain <code, name or word>` | Looks up an entry |
| `list [--category action]` | Prints the dictionary, with each action's effect |

Agents can call the same functions through MCP (`pip install mcp`): command `python`,
args `["<this folder>/scripts/aap_mcp.py"]`.

## Version 1

Version 1 used JSON with numeric codes (`{"v":1,"m":"m1","i":7,"a":112}`). The tools still
decode, validate and detect it. Version 2 replaced it after a benchmark on real traffic:
see [`bench/results.md`](bench/results.md).

## More

* Message format and rules: [`references/spec.md`](references/spec.md)
* Words: [`references/dictionary.json`](references/dictionary.json)
* Instructions for agents: [`SKILL.md`](SKILL.md)
* Tests: `python -m unittest discover -s tests`
* Size benchmark: `python bench/bench.py` (install `tiktoken` for real token counts)
