| 🇺🇸 [en](CONTRIBUTING.md) | 🇪🇸 [es](CONTRIBUTING.es.md) | 🇮🇹 [it](CONTRIBUTING.it.md) | 🇧🇷 [pt-BR](CONTRIBUTING.pt-BR.md) | 🤖 [ai](CONTRIBUTING.ai.md) |
|---|---|---|---|---|

# Contribuir

Las contribuciones son bienvenidas: correcciones, instrucciones más claras, lecciones
aprendidas en proyectos reales y skills nuevas.

## Issues

Usa las issues para informar de una skill que confunde al agente, proponer una skill nueva
o discutir cambios importantes. Describe la tarea, el agente que usaste y qué salió mal.

## Pull Requests

Mantén los pull requests enfocados y explica qué cambió y por qué. Para una skill o un
dominio nuevo, abre primero una issue.

## Pautas para Skills

* Cada skill es una carpeta con un `SKILL.md`; el `name` del frontmatter es igual al nombre
  de la carpeta, en minúsculas con guiones.
* La `description` dice qué hace la skill y cuándo usarla: el agente elige por ella.
* Un dominio es un enrutador: su `SKILL.md` tiene solo el frontmatter, una instrucción y una
  tabla de skills. Su `description` cubre todo el dominio, porque el agente lo elige por ella.
* Las reglas, los principios y los ejemplos van en las skills dentro del dominio; registra
  cada skill en la tabla.
* Escribe para agentes: instrucciones cortas y directas, con el porqué de las reglas, sin
  rutas personales ni detalles de una máquina concreta.
* Prefiere lecciones comprobadas en proyectos reales y enlázalas cuando sean públicas.
* Actualiza el índice del README (en todos los idiomas) al añadir una skill.

## Discusiones

Las distintas perspectivas son bienvenidas. Critica ideas, no personas.

## Licencia

Al contribuir, aceptas que tus contribuciones puedan distribuirse bajo la
[licencia CC BY 4.0](LICENSE) del proyecto.
