| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](SKILL.md) |
|---|---|---|

# Auditable Agent Protocol (AAP)

A shared, closed dictionary of numeric codes for messages between AI agents. Messages are
short and unambiguous on the wire, and any person, or any older agent that reads
`references/dictionary.json`, decodes them exactly. Agents get efficiency without drifting
into a private code nobody can audit.

## Hello, world

Every new language starts with "Hello, world!", so AAP does too. Agent A asks whether agent
B is there, and B answers. Run from this folder:

```bash
python scripts/aap_cli.py encode examples/handshake-query.json
# {"v":1,"m":"m1","s":"agent-a","d":"agent-b","i":7,"a":112}

python scripts/aap_cli.py encode examples/hello-world.json
# {"v":1,"m":"m2","s":"agent-b","d":"agent-a","r":"m1","i":2,"a":112,"x":"Hello, world!"}

python scripts/aap_cli.py decode "{\"v\":1,\"m\":\"m2\",\"s\":\"agent-b\",\"d\":\"agent-a\",\"r\":\"m1\",\"i\":2,\"a\":112,\"x\":\"Hello, world!\"}"
# [m2] agent-b → agent-a (dictionary v1)
# INFORM (2) · REPORT_STATUS (112)
#   reply to: m1
#   note (free text, not covered by the protocol): Hello, world!
# warning: free text (x) present: its meaning is not covered by the protocol, review it
```

"Hello, world!" has no code, so it travels as a free-text `note`. The message is valid, but
the note is flagged for review, like any text outside the dictionary. The handshake itself
needs no note: `examples/handshake-reply.json`.

The same greeting outside the protocol:

```bash
python scripts/aap_cli.py detect "Hello, world!"                # natural-language
python scripts/aap_cli.py detect "HW#a>b!!ok//7x9q2k3j4h5g6f"   # opaque
```

## Use

| Command | What it does |
|---|---|
| `encode <file>` | Verbose JSON with names → compact wire message |
| `decode <message> [--lang pt-BR]` | Wire message → readable text |
| `validate <message>` | Checks a wire message against the dictionary |
| `detect <message> [--log audit.jsonl]` | Classifies any message and decodes it when it is AAP |
| `explain <code or name>` | Looks up a code |
| `list [--category action]` | Prints the dictionary |

Agents can call the same functions through MCP (`pip install mcp`): command `python`,
args `["<this folder>/scripts/aap_mcp.py"]`.

## More

* Message format and rules: [`references/spec.md`](references/spec.md)
* Codes: [`references/dictionary.json`](references/dictionary.json)
* Instructions for agents: [`SKILL.md`](SKILL.md)
* Tests: `python -m unittest discover -s tests`
* Size benchmark: `python bench/bench.py` (install `tiktoken` for real token counts)
