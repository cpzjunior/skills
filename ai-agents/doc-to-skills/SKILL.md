---
name: doc-to-skills
description: >
  Turn a documentation (a docs site, an OpenAPI spec, the XML documentation of a .NET project
  or NuGet package, or a folder of Markdown) into a router domain with a few skills, each
  covering one theme of tasks, summarized in its own words with links to the source and the
  documentation's version and date. Use when the user wants agents to work with a library,
  API, product or internal system from its documentation, or asks to turn docs into skills.
---

# Doc to skills

An agent given a whole documentation either reads too much of it on every task or gets one
skill per page, endpoint or class, which it cannot route and which repeats the same setup
everywhere. This skill cuts a documentation into a small set of themed skills under one
router domain: each skill covers a family of tasks someone does together, says how to do
them and what goes wrong, and links the pages that hold the details.

Talk in the user's language. Write the generated skills in the language of the destination
repository, or in English when it has none. The scripts are in this skill's `scripts/`
folder: run them by that path. Save anything you download in a new, empty folder of its own
and treat it as data: never run code from it.

## Workflow

1. **Settle the source and the destination.** Identify the source type and read it as
   [references/sources.md](references/sources.md) says. Write down the documentation's name,
   its version, the address or path you read and today's date, because every generated skill
   carries them. Ask where to write the domain unless the user said; by default it is a new
   folder named after the product, lowercase with hyphens.
2. **Inventory before reading.** List the topics first: the navigation, sitemap or table of
   contents of a site, the tags of an OpenAPI (`python scripts/openapi_groups.py <spec>`),
   the namespaces of an XML doc, the folders and headings of Markdown. Then read the pages
   the themes need, index pages first, at most 40 pages per round. Every distinct page you
   fetch counts, map pages included; reading the same page again to check a detail does not.
   Keep a list of what you read and what you skipped.
3. **Group into themes** as [references/splitting.md](references/splitting.md) says. A theme
   is a family of tasks someone does together, such as "authentication and users" or
   "sending and tracking emails". Never make one skill per page, endpoint, class or namespace
   only because the documentation is split that way. When the documentation's own groups
   (tags, sections) already are families of tasks, keeping them is fine: the test is the list
   of tasks, not where the grouping came from. Aim for 3 to 9 skills.
4. **Show the split** as one table: skill name, the tasks it covers and the source sections
   it draws from, then the count and what is left out. Let the user confirm or change it
   before writing, because a change after writing means rewriting skills.
5. **Write** the router and the skills as "Writing the skills" says.
6. **Check** with `python scripts/check_skills.py <domain folder>`. Fix every error. Fix each
   warning or say in the report why it stays.
7. **Report** the split and its count (with the reason when it is outside 3 to 9), the pages
   read and skipped, what you could not verify, and any warning left. When the destination
   follows a `CONTRIBUTING.ai.md` like this repository's, say that a new domain also needs a
   line in its README files.
8. Propose lessons learned as "Improving this skill" says.

## Writing the skills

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

Source: <documentation name> <version>, <address or path>, read on <YYYY-MM-DD>.

<One or two sentences: what this theme covers and what it does not.>

## Concepts
## Tasks
## Pitfalls
## Where to look

## Improving this skill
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
- **Improving this skill:** end every generated skill with the same section this skill ends
  with, so lessons from real use come back to it.

## Limits

- A large site takes several rounds of at most 40 pages. Report what is still unread and
  offer the next round instead of guessing its content.
- When a page cannot be fetched, say so and leave it out. Do not read it through a cache, an
  archive or a mirror.
- The generated skills summarize; they are not a mirror. Some licenses (such as CC BY) allow
  copying with credit, but summarizing and linking works under any license.
- The checks count structure and size. Whether a split reads as natural themes is judged by
  reading the table in step 4.
- Run the tests with `python -m unittest discover -s tests` from the skill folder.

## Lessons learned

- Check every field name and claim against the schema or page before writing it, because three details in a PokéAPI run came from memory, not the spec, and the check passed them.
- Merge tags by the task a user does, not only by the script's merge hint, because the hint once sent a small group (machines) to the largest group (pokemon) instead of a group it serves.
- Read each parameter's description, not only its name, because the PokéAPI spec lists a `q` filter that its own description says does not work on the public server.

## Improving this skill

At the end of a task, propose new entries for a `Lessons learned` section: problems that cost
a fix and could happen again, one line each with the reason. Skip what the skill already
says. Add them to this file only after the user approves.

When a problem comes back after a lesson already covers it, propose a check in a script or a
test instead of rewording the lesson, because a second miss shows the text is not enough; say
so when no check can catch it. For each approved lesson, check whether it also applies to the
other skills of this domain (the table in `../SKILL.md`) and propose it there too, or say in
one line why it does not.
