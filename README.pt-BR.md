| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|

# Skills

Uma coleção de skills para agentes, organizada por domínio. Cada skill é uma pasta com um
arquivo `SKILL.md`, no formato aberto [Agent Skills](https://agentskills.io/specification),
então funciona no Claude Code e em outros agentes que leem `SKILL.md`.

## Domínios

| Domínio | O que cobre |
|---|---|
| [`ai-agents`](ai-agents/SKILL.md) | Tudo relacionado a construir, coordenar e auditar agentes de IA |
| [`business`](business/SKILL.md) | Tudo relacionado a negócios, estratégia e tomada de decisão |
| [`game-development`](game-development/SKILL.md) | Tudo relacionado a desenvolvimento de jogos |

Um domínio é um roteador: um `SKILL.md` curto com uma tabela que aponta para as skills em
pastas dentro dele. O agente lê o roteador e abre só a skill de que a tarefa precisa, em vez
de ler todas as skills do projeto.

## Instalação

Copie a pasta do domínio inteira (ela leva as sub-skills junto) para a pasta de skills do
seu agente, por exemplo no Claude Code:

```bash
git clone https://github.com/cpzjunior/skills
cp -r skills/game-development ~/.claude/skills/
```

Se você já tiver outra skill chamada `game-development`, copie a pasta com outro nome.

## Contribuição e licença

Contribuições são bem-vindas: veja o [CONTRIBUTING](CONTRIBUTING.pt-BR.md). As skills estão
sob a [licença CC BY 4.0](LICENSE).
