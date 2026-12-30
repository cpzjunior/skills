# Writing the skills

The router is the domain's `SKILL.md`: frontmatter whose `name` equals the folder and whose
`description` covers the whole documentation and when to use it, one instruction and a table
with one row per skill, in this form (the check reads the skill path in each row):

```markdown
---
name: <product>
description: <Product> domain. Use for anything related to <what the docs cover>; routes to the matching skill.
---

# <Product>

Read only the skill that matches the task.

| Task | Skill |
|---|---|
| <tasks this skill covers> | `<product>-basics/SKILL.md` |
```

Each skill is a folder with a `SKILL.md` built on this outline:

```markdown
---
name: <folder name>
description: <the tasks it covers and when to use it, in words a user would say>
---

# <Theme>

Read this whole file, then [references/lessons-learned.md](references/lessons-learned.md),
before you start: the lessons make sense only after the rest.

Source: <documentation name> <version>, <address or path>, read on <YYYY-MM-DD>.

<One or two sentences: what this theme covers and what it does not.>

## Concepts
## Tasks
## Pitfalls
## Where to look

## Improving this skill

At the end of a task, propose new lessons learned as
[references/lessons-learned.md](references/lessons-learned.md) says. Add them only after the
user approves.
```

- **Description:** name the product and the task verbs a user would use, because the router
  and the agent pick a skill from its description alone.
- **Source line:** always present, with the version as the documentation states it, or
  "version not stated". When your fetch tool says it served stored copies, add the date of
  the oldest one ("some pages from copies dated 2026-10-26"). Add under it: "If the current documentation is a newer version,
  check the linked pages before trusting this skill." Documentation changes and the skill
  does not.
- **Own words:** summarize. Keep literal only what must be exact: names of types, methods,
  endpoints, parameters, configuration keys, commands and error codes. Quote at most one
  sentence, and write your own short code examples instead of copying long ones; link the
  page that has the full example. Copying would reproduce text the authors own, and a link
  stays right when the page changes.
- **What to keep:** what an agent would get wrong without the documentation: the order of
  calls, required setup, defaults that surprise, limits, deprecations and known errors. Skip
  what any agent already knows, such as what an HTTP GET does.
- **Nothing invented:** every rule must come from a page you read. Mark what you inferred
  ("inferred from the examples") and leave out what you could not confirm. When your fetch
  tool returns a summary instead of the page's text, drop what the summary marks as its own
  inference, ask it for exact names, and confirm each pitfall on the page before keeping it,
  because a summarizer's guess would otherwise become a rule.
- **Shared parts once:** installation, authentication, errors, pagination and rate limits go
  in one skill (for example `<product>-basics`) that the others point to.
- **Lookup material:** long tables of parameters, options or enumerations go in the skill's
  own `references/` file, linked from its `SKILL.md`, when they would push it past 200 lines.
- **Where to look:** link every page the skill summarizes, by its address, so the agent can
  read the detail when it needs it. For an OpenAPI spec, which has one address, link the spec
  and name each operation by its `operationId` or method and path; link an interactive
  reference only if you read it.
- **Lessons learned:** give every generated skill a `references/lessons-learned.md` with
  an empty `## Lessons` list and this skill's `## Adding a lesson` section, so lessons from
  real use go to the file that changes, not to the `SKILL.md`.
