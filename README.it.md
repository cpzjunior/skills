| 🇺🇸 [en](README.md) | 🇪🇸 [es](README.es.md) | 🇮🇹 [it](README.it.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|---|---|

# Skills

Una raccolta di skill per agenti, organizzata per dominio. Ogni skill è una cartella con un
file `SKILL.md`, nel formato aperto [Agent Skills](https://agentskills.io/specification),
quindi funziona con Claude Code e con altri agenti che leggono `SKILL.md`.

## Domini

| Dominio | Skill | Cosa fa |
|---|---|---|
| Sviluppo di giochi | [`game-development`](game-development/SKILL.md) | Principi comuni a ogni gioco e instradamento verso sub-skill specializzate |
| | [`create-didactic-monogame`](game-development/create-didactic-monogame/SKILL.md) | Crea giochi 2D didattici e completamente documentati con MonoGame (C#/.NET) |

Anche un dominio è una skill: contiene i principi del dominio e una tabella di
instradamento, e le sue sub-skill stanno in cartelle al suo interno. L'agente legge una
sub-skill solo quando il compito ne ha bisogno.

## Installazione

Copia l'intera cartella del dominio (porta con sé le sub-skill) nella cartella delle skill
del tuo agente, per esempio in Claude Code:

```bash
git clone https://github.com/cpzjunior/skills
cp -r skills/game-development ~/.claude/skills/
```

Se hai già un'altra skill chiamata `game-development`, copia la cartella con un altro nome.

## Realizzati con queste skill

- [Paddle Grand Master](https://github.com/cpzjunior/paddle-grand-master)
- [Air Hockey Pro](https://github.com/cpzjunior/air-hockey-pro)

## Contributi e licenza

I contributi sono benvenuti: vedi il [CONTRIBUTING](CONTRIBUTING.it.md). Le skill sono sotto
la [licenza CC BY 4.0](LICENSE).
