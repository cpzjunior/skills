| 🇺🇸 [en](README.md) | 🇪🇸 [es](README.es.md) | 🇮🇹 [it](README.it.md) | 🇧🇷 [pt-BR](README.pt-BR.md) | 🤖 [ai](README.ai.md) |
|---|---|---|---|---|

# Skills

Una colección de skills para agentes, organizada por dominio. Cada skill es una carpeta con
un archivo `SKILL.md`, en el formato abierto [Agent Skills](https://agentskills.io/specification),
así que funciona en Claude Code y en otros agentes que leen `SKILL.md`.

## Dominios

| Dominio | Skill | Qué hace |
|---|---|---|
| Desarrollo de juegos | [`game-development`](game-development/SKILL.md) | Dirige las tareas de juegos a la skill adecuada |
| | [`create-didactic-monogame`](game-development/create-didactic-monogame/SKILL.md) | Crea juegos 2D didácticos y totalmente documentados con MonoGame (C#/.NET) |

Un dominio es un enrutador: un `SKILL.md` corto con una tabla que apunta a las skills en
carpetas dentro de él. El agente lee el enrutador y abre solo la skill que la tarea necesita,
en lugar de leer todas las skills del proyecto.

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
- [Crappy Bird](https://github.com/cpzjunior/crappy-bird)

## Contribución y licencia

Las contribuciones son bienvenidas: consulta el [CONTRIBUTING](CONTRIBUTING.es.md). Las
skills están bajo la [licencia CC BY 4.0](LICENSE).
