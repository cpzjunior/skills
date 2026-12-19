| 🇺🇸 [en](README.md) | 🇪🇸 [es](README.es.md) | 🇮🇹 [it](README.it.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|---|---|

# Skills

Una raccolta di skill per agenti, organizzata per dominio. Ogni skill è una cartella con un
file `SKILL.md`, nel formato aperto [Agent Skills](https://agentskills.io/specification),
quindi funziona con Claude Code e con altri agenti che leggono `SKILL.md`.

## Domini

| Dominio | Skill | Cosa fa |
|---|---|---|
| Sviluppo di giochi | [`game-development`](game-development/SKILL.md) | Indirizza le attività sui giochi alla skill giusta |
| | [`create-didactic-monogame`](game-development/create-didactic-monogame/SKILL.md) | Crea giochi 2D didattici e completamente documentati con MonoGame (C#/.NET) |

Un dominio è un router: un `SKILL.md` breve con una tabella che punta alle skill nelle
cartelle al suo interno. L'agente legge il router e apre solo la skill di cui il compito ha
bisogno, invece di leggere tutte le skill del progetto.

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
- [Crappy Bird](https://github.com/cpzjunior/crappy-bird)

## Contributi e licenza

I contributi sono benvenuti: vedi il [CONTRIBUTING](CONTRIBUTING.it.md). Le skill sono sotto
la [licenza CC BY 4.0](LICENSE).
