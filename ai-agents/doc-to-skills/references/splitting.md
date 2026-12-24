# Splitting a documentation into skills

A skill is worth having when an agent can pick it from its description and then finish a
task without reading another skill, except the basics one. Both extremes break that: a skill
that does everything is too long to read for one task and its description matches every
request; micro-skills each hold a few lines, repeat the same setup, and the router has to
choose among near-identical rows.

## The rule

Each skill covers one **theme**: a family of tasks someone does together. Examples: "books
and their covers", "loans and returns", "resizing and cropping images", "sending and tracking
emails". Never one endpoint, page, class or namespace per skill only because the
documentation is split that way.

## Finding the themes

1. List the tasks a user of the documentation does, in their words ("charge a card", "load a
   texture"), from the overview pages, guides, tags or namespaces.
2. Group the tasks that share the same objects, setup and errors. A task that needs objects
   from two groups goes where its main object lives.
3. Put what every theme needs (installation, authentication, errors, pagination, rate
   limits, the main loop of a framework) in one basics skill.
4. Name each skill by its theme, lowercase with hyphens, prefixed with the product when the
   names alone would be ambiguous (`acme-billing`, not `billing`).

The documentation's own groups (tags, sections, namespaces) are a starting point, not the
answer. Keep one when its tasks already form a family; regroup when it is a single endpoint
or class, or when it mixes unrelated chores.

## Too big or too small

- **Split** a theme when it mixes tasks that share nothing, or when its `SKILL.md` would pass
  200 lines even after moving lookup tables to `references/`.
- **Merge** a theme into its nearest neighbor when it only makes sense together with it, or
  when it would have fewer than about 20 lines of guidance. The nearest neighbor is the one
  that shares the objects or schemas few other themes use, because a summary every
  theme links to says nothing; `openapi_groups.py` suggests one for each small
  group.
- **Range:** 3 to 9 skills per documentation. Fewer is right for a small API or library;
  more may be right for a large platform, but first look for themes that could merge. When
  the count is outside the range, say why in the report.
- **References:** move to the skill's `references/` what the agent looks up but does not
  read on every task: parameter tables, option lists, enumerations, error code lists.

## Examples

| Source | Bad split | Good split |
|---|---|---|
| Library API with tags book, loan, member | One skill per endpoint (22 skills) | `library-basics` (auth, errors, members when they only serve login), `library-books`, `library-loans` |
| Image processing library documented per class | One skill per class (`Image`, `Resizer`, `JpegEncoder`...) | basics (load and save), transforms (resize, crop, rotate), filters and color, formats and metadata |
| Internal service docs | One skill "everything about the service" | setup and access, the main workflows by area, operations and troubleshooting |

The table in step 4 of the workflow is where the split is judged: if a row's tasks read like
unrelated chores, split it; if two rows read like the same chore, merge them.
