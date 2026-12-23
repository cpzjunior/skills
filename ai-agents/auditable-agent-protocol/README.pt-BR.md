| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](SKILL.md) |
|---|---|---|

# Auditable Agent Protocol (AAP)

Um dicionário fechado e compartilhado de palavras e uma gramática de uma linha para
mensagens entre agentes de IA. **Prático e performático para agentes, auditável e seguro
para humanos: uma neuralese auditável.** As mensagens são curtas e sem ambiguidade, uma
pessoa as lê sem decodificador, e as ferramentas conferem cada uma. Os agentes ganham
eficiência sem cair num código privado que ninguém consegue auditar.

```
AAP/2 REQ REVIEW id=m1 target="auth.py" focus=SECURITY if=SEVERITY>=3:STOP_DEPLOY
```

Toda palavra em maiúsculas está em `references/dictionary.json`, com uma definição só.
Valores livres, como caminhos, vão entre aspas. A prosa que o cabeçalho não consegue dizer
vem depois de uma linha em branco, como `content`. Esse texto tem limite de tamanho, passa
pela checagem de código escondido e fica marcado no log como não verificado.

## Hello, world

Toda linguagem nova começa com "Hello, world!", e o AAP também. O agente A pergunta se o
agente B está lá, e B responde. Rode a partir desta pasta:

```bash
python scripts/aap_cli.py encode examples/handshake-query.json
# AAP/2 QUERY REPORT_STATUS id=m1 from=agent-a to=agent-b

python scripts/aap_cli.py encode examples/hello-world.json
# AAP/2 INFORM REPORT_STATUS id=m2 from=agent-b to=agent-a re=m1
#
# Hello, world!

python scripts/aap_cli.py decode "$(python scripts/aap_cli.py encode examples/hello-world.json)" --lang pt-BR
# [m2] agent-b → agent-a (AAP/2)
# INFORMA · INFORMAR_STATUS
#   responde a: m1
#   conteúdo (texto não verificado: o protocolo confere a forma, não o sentido):
#     Hello, world!
```

"Hello, world!" não tem palavra no dicionário, então vai como `content`. A mensagem é
válida, e o conteúdo fica marcado como não verificado, como qualquer texto fora do
dicionário. O handshake em si não precisa de conteúdo: `examples/handshake-reply.json`.

A mesma saudação fora do protocolo:

```bash
python scripts/aap_cli.py detect "Hello, world!"                # natural-language
python scripts/aap_cli.py detect "HW#a>b!!ok//7x9q2k3j4h5g6f"   # opaque
```

## Uso

| Comando | O que faz |
|---|---|
| `encode <arquivo> [--version 1]` | JSON com nomes → texto AAP/2 (ou o JSON antigo) |
| `decode <mensagem> [--lang pt-BR]` | Texto AAP/2 ou JSON da versão 1 → texto legível |
| `validate <mensagem>` | Confere a mensagem com a gramática e o dicionário |
| `detect <mensagem> [--log audit.jsonl]` | Classifica qualquer mensagem e decodifica quando é AAP |
| `explain <código, nome ou palavra>` | Consulta uma entrada |
| `list [--category action]` | Mostra o dicionário, com o efeito de cada ação |

Os agentes chamam as mesmas funções via MCP (`pip install mcp`): comando `python`,
argumentos `["<esta pasta>/scripts/aap_mcp.py"]`.

## Versão 1

A versão 1 usava JSON com códigos numéricos (`{"v":1,"m":"m1","i":7,"a":112}`). As
ferramentas ainda decodificam, validam e detectam essas mensagens. A versão 2 a substituiu
depois de um benchmark com tráfego real: veja [`bench/results.md`](bench/results.md).

## Mais

* Formato e regras das mensagens: [`references/spec.md`](references/spec.md)
* Palavras: [`references/dictionary.json`](references/dictionary.json)
* Instruções para agentes: [`SKILL.md`](SKILL.md)
* Testes: `python -m unittest discover -s tests`
* Benchmark de tamanho: `python bench/bench.py` (instale `tiktoken` para contar tokens reais)
