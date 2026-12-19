| 🇺🇸 [en](README.md) | 🇪🇸 [es](README.es.md) | 🇮🇹 [it](README.it.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|---|---|

# Skills

Uma coleção de skills para agentes, organizada por domínio. Cada skill é uma pasta com um
arquivo `SKILL.md`, no formato aberto [Agent Skills](https://agentskills.io/specification),
então funciona no Claude Code e em outros agentes que leem `SKILL.md`.

## Domínios

| Domínio | Skill | O que faz |
|---|---|---|
| Desenvolvimento de jogos | [`game-development`](game-development/SKILL.md) | Direciona tarefas de jogos para a skill certa |
| | [`create-didactic-monogame`](game-development/create-didactic-monogame/SKILL.md) | Cria jogos 2D didáticos e totalmente documentados com MonoGame (C#/.NET) |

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

## Feitos com estas skills

- [Paddle Grand Master](https://github.com/cpzjunior/paddle-grand-master)
- [Air Hockey Pro](https://github.com/cpzjunior/air-hockey-pro)
- [Crappy Bird](https://github.com/cpzjunior/crappy-bird)

## Contribuição e licença

Contribuições são bem-vindas: veja o [CONTRIBUTING](CONTRIBUTING.pt-BR.md). As skills estão
sob a [licença CC BY 4.0](LICENSE).
