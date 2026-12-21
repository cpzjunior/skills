| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](SKILL.md) |
|---|---|---|

# Auditable Agent Protocol (AAP)

Um dicionário fechado e compartilhado de códigos numéricos para mensagens entre agentes de
IA. Na transmissão, as mensagens são curtas e sem ambiguidade. Qualquer pessoa, ou qualquer
agente mais antigo que leia `references/dictionary.json`, as decodifica com exatidão. Os
agentes ganham eficiência sem cair num código privado que ninguém consegue auditar.

## Hello, world

Toda linguagem nova começa com "Hello, world!", e o AAP também. O agente A pergunta se o
agente B está lá, e B responde. Rode a partir desta pasta:

```bash
python scripts/aap_cli.py encode examples/handshake-query.json
# {"v":1,"m":"m1","s":"agent-a","d":"agent-b","i":7,"a":112}

python scripts/aap_cli.py encode examples/hello-world.json
# {"v":1,"m":"m2","s":"agent-b","d":"agent-a","r":"m1","i":2,"a":112,"x":"Hello, world!"}

python scripts/aap_cli.py decode "{\"v\":1,\"m\":\"m2\",\"s\":\"agent-b\",\"d\":\"agent-a\",\"r\":\"m1\",\"i\":2,\"a\":112,\"x\":\"Hello, world!\"}" --lang pt-BR
# [m2] agent-b → agent-a (dicionário v1)
# INFORMA (2) · INFORMAR_STATUS (112)
#   responde a: m1
#   nota (texto livre, fora do protocolo): Hello, world!
# warning: free text (x) present: its meaning is not covered by the protocol, review it
```

"Hello, world!" não tem código, então vai como `note` (texto livre). A mensagem é válida,
mas a nota fica marcada para revisão, como qualquer texto fora do dicionário. O handshake
em si não precisa de nota: `examples/handshake-reply.json`.

A mesma saudação fora do protocolo:

```bash
python scripts/aap_cli.py detect "Hello, world!"                # natural-language
python scripts/aap_cli.py detect "HW#a>b!!ok//7x9q2k3j4h5g6f"   # opaque
```

## Uso

| Comando | O que faz |
|---|---|
| `encode <arquivo>` | JSON legível com nomes → mensagem compacta |
| `decode <mensagem> [--lang pt-BR]` | Mensagem compacta → texto legível |
| `validate <mensagem>` | Confere a mensagem com o dicionário |
| `detect <mensagem> [--log audit.jsonl]` | Classifica qualquer mensagem e decodifica quando é AAP |
| `explain <código ou nome>` | Consulta um código |
| `list [--category action]` | Mostra o dicionário |

Os agentes chamam as mesmas funções via MCP (`pip install mcp`): comando `python`,
argumentos `["<esta pasta>/scripts/aap_mcp.py"]`.

## Mais

* Formato e regras das mensagens: [`references/spec.md`](references/spec.md)
* Códigos: [`references/dictionary.json`](references/dictionary.json)
* Instruções para agentes: [`SKILL.md`](SKILL.md)
* Testes: `python -m unittest discover -s tests`
* Benchmark de tamanho: `python bench/bench.py` (instale `tiktoken` para contar tokens reais)
