# Game concept format

Copied from the `game-concepts` category of
[cpzjunior/project-ideas](https://github.com/cpzjunior/project-ideas)
(`game-concepts/CATEGORY.md` and `.skills/create-project-idea/SKILL.md`). If that repository
is available, compare with its `CATEGORY.md` before writing, because it may have changed.

## Files

- `README.pt-BR.md`: canonical, in Brazilian Portuguese.
- `README.md`: English translation, 1:1.
- Both start with the language bar, then a blank line:

```
| 🇺🇸 [en](README.md) | 🇧🇷 [pt-BR](README.pt-BR.md) |
|---|---|
```

## Structure

| pt-BR | English |
|---|---|
| `# Título` (`Name: Subtitle`, in English in both files) | `# Title` |
| `## Conceito` | `## Concept` |
| `## Objetivo` | `## Objective` |
| `## Mecânicas principais` | `## Main Mechanics` |
| `## Referências` | `## References` |
| `## Implementações` (optional, last) | `## Implementations` |

Implementations, one line per real project:
`- [Name](repository URL), por [user](profile URL): main technologies.` (English: `by`).

## Variants

- **beginner:** concise. Concept in two to four short paragraphs (premise, how it grows,
  a twist if the user has one); objective in one or two sentences; 4 to 7 mechanics as
  one-line bullets; 2 to 4 references as short bullets. Do not expand into a design
  specification.
- **advanced:** more developed. Concept covers the experience and the world; objective may
  name short and long goals; mechanics as bullets in the form `Name: what the player does
  and why it matters`, covering pillars, progression and relevant systems, with enough detail
  to show how the game works, without becoming a technical implementation plan (no
  classes, formulas or screens).

Example documents in project-ideas: `game-concepts/beginner/air-hockey-pro-the-path-to-glory/`
and `game-concepts/advanced/exoskeleton-sports-beyond-human-limits/`. Use them for depth only.

## Writing rules

- Explain what the game is, who it is for and how it plays.
- Separate what the concept proposes from what exists today.
- No invented products, companies, studies, statistics, URLs or sources; no unsupported
  metrics or claims that something is validated.
- Keep concept, objective and mechanics distinct and internally consistent.

## Translation

Translate every translatable word, nothing more. Keep headings (translated as in the table),
order, lists, links and formatting identical. Do not translate URLs, paths, code or names.
No summarizing, improving, notes or introductions.

## Validate

- Both files exist, start with the language bar and have the same sections in the same
  order.
- The English mirrors the Portuguese line by line.
- Every mechanic serves the objective; nothing in the objective lacks a mechanic.
- Every action of the 30-second loop agreed in the summary appears among the mechanics
  (the loop itself stays out of the documents, because this format has no section for it).
- When the idea came from "a game like X", the concept differs from X in fantasy, art
  direction and at least one rule, and References says what it keeps and what it changes.
- No wording copied from the examples.
- Every reference is real or was given by the user.
- The slug is English kebab case from the title: `name-subtitle`, without articles cut.
