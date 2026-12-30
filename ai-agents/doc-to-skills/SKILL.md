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

Read this whole file, then [references/lessons-learned.md](references/lessons-learned.md),
before you start: the lessons make sense only after the rest.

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

Write the router and the skills as
[references/skill-template.md](references/skill-template.md) says: the router's form, the
outline of each skill and the rules for its content.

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

## Improving this skill

At the end of a task, propose new lessons learned as
[references/lessons-learned.md](references/lessons-learned.md) says. Add them only after the
user approves.
