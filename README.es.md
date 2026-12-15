| 🇺🇸 [en](README.md) | 🇪🇸 [es](README.es.md) | 🇮🇹 [it](README.it.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|---|---|

# Skills

Una colección de skills para agentes, organizada por dominio. Cada skill es una carpeta con
un archivo `SKILL.md`, en el formato abierto [Agent Skills](https://agentskills.io/specification),
así que funciona en Claude Code y en otros agentes que leen `SKILL.md`.

## Dominios

| Dominio | Skill | Qué hace |
|---|---|---|
| Desarrollo de juegos | [`game-development`](game-development/SKILL.md) | Principios comunes a cualquier juego y enrutamiento a sub-skills especializadas |
| | [`create-didactic-monogame`](game-development/create-didactic-monogame/SKILL.md) | Crea juegos 2D didácticos y totalmente documentados con MonoGame (C#/.NET) |

Un dominio también es una skill: contiene los principios del dominio y una tabla de
enrutamiento, y sus sub-skills están en carpetas dentro de él. El agente solo lee una
sub-skill cuando la tarea la necesita.

## Instalación

Copia la carpeta del dominio completa (lleva sus sub-skills) a la carpeta de skills de tu
agente, por ejemplo en Claude Code:

```bash
git clone https://github.com/cpzjunior/skills
cp -r skills/game-development ~/.claude/skills/
```

Si ya tienes otra skill llamada `game-development`, copia la carpeta con otro nombre.

## Hechos con estas skills

- [Paddle Grand Master](https://github.com/cpzjunior/paddle-grand-master)
- [Air Hockey Pro](https://github.com/cpzjunior/air-hockey-pro)

## Contribución y licencia

Las contribuciones son bienvenidas: consulta el [CONTRIBUTING](CONTRIBUTING.es.md). Las
skills están bajo la [licencia CC BY 4.0](LICENSE).
