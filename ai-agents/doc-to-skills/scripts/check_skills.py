"""Check a domain of skills generated from a documentation. Standard library only.

Usage:
  python check_skills.py DOMAIN_FOLDER [--json]

Errors (exit code 1): a SKILL.md without frontmatter, a name that is not lowercase with
hyphens or differs from its folder, a missing or too long description, a router without a
table of skills, a table row for a missing skill, a skill folder missing from the table, a
skill without a "Source:" line holding a version (or "version not stated") and a YYYY-MM-DD
date, a relative link to a missing file. Router rows may name a skill as `skill/SKILL.md` or
as a link [skill](skill/SKILL.md).

Warnings: a set outside 3 to 9 skills, a skill too small (a micro-skill to merge) or too
large (a do-everything skill to split or move to references/), a router that holds rules,
a short description, a skill with no https link to its source, without the sentence about a
newer version, or whose last section is not "Improving this skill". Lines inside code blocks
count neither as guidance nor as links.
"""

import argparse
import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
LINK = re.compile(r"\]\((?:<([^>]+)>|([^)\s]+))")
ROW_SKILL = re.compile(r"`([^`]+)/SKILL\.md`|\]\(<?([^)>\s]+)/SKILL\.md>?\)")
VERSION = re.compile(r"\bv?\d+(\.\d+)+\b|version", re.IGNORECASE)
URL = re.compile(r"https?://\S+")
MIN_SKILLS, MAX_SKILLS = 3, 9
MIN_BODY_LINES = 20         # guidance lines under which a skill is a micro-skill
MAX_LINES = 200             # lines over which a SKILL.md is a do-everything skill
MAX_NAME = 64
MAX_DESCRIPTION = 1024
MIN_DESCRIPTION = 60
ROUTER_EXTRA_LINES = 3      # lines besides heading, instruction and table a router may hold


def parse(path):
    """Return (frontmatter dict, body lines) of a SKILL.md, or (None, lines) without one."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None, lines
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None, lines
    meta, key = {}, None
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if match:
            key, value = match.group(1), match.group(2).strip()
            meta[key] = "" if value in (">", "|", ">-", "|-") else value.strip("'\"")
        elif key and line.startswith((" ", "\t")):
            meta[key] = (meta[key] + " " + line.strip()).strip()
    return meta, lines[end + 1:]


def prose(lines):
    """The lines outside fenced code blocks."""
    out, fenced = [], False
    for line in lines:
        if line.strip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return out


def check_meta(meta, folder, rel, report):
    if meta is None:
        report.error(rel, "no frontmatter between --- lines")
        return
    name = meta.get("name", "")
    if not name:
        report.error(rel, "frontmatter has no name")
    elif name != folder.name:
        report.error(rel, f"name '{name}' differs from folder '{folder.name}'")
    elif not NAME.match(name) or len(name) > MAX_NAME:
        report.error(rel, f"name '{name}' must be lowercase words joined by hyphens, "
                          f"at most {MAX_NAME} characters")
    description = meta.get("description", "")
    if not description:
        report.error(rel, "frontmatter has no description")
    elif len(description) > MAX_DESCRIPTION:
        report.error(rel, f"description has {len(description)} characters, over {MAX_DESCRIPTION}")
    elif len(description) < MIN_DESCRIPTION:
        report.warn(rel, "description is short: say what the skill does and when to use it")


def check_links(path, body, rel, report):
    for angled, plain in LINK.findall("\n".join(prose(body))):
        target = angled or plain
        if re.match(r"^[a-z]+:", target) or target.startswith("#"):
            continue
        if not (path.parent / target.split("#")[0]).exists():
            report.error(rel, f"link to missing file {target}")


def check_router(domain, report):
    path = domain / "SKILL.md"
    rel = "SKILL.md"
    if not path.exists():
        report.error(rel, "the domain has no router SKILL.md")
        return set()
    meta, body = parse(path)
    check_meta(meta, domain, rel, report)
    rows = [line for line in body if line.strip().startswith("|")]
    listed = set()
    for line in rows:
        listed.update((a or b).split("/")[-1] for a, b in ROW_SKILL.findall(line))
    if not listed:
        report.error(rel, "router has no table of skills (rows like | Task | `skill/SKILL.md` |)")
    extra = [line for line in body if line.strip() and not line.strip().startswith(("|", "#"))]
    if len(extra) > ROUTER_EXTRA_LINES:
        report.warn(rel, f"router holds {len(extra)} lines besides its table: keep one "
                         "instruction and move rules into the skills")
    check_links(path, body, rel, report)
    return listed


def check_skill(folder, report):
    path = folder / "SKILL.md"
    rel = f"{folder.name}/SKILL.md"
    meta, body = parse(path)
    check_meta(meta, folder, rel, report)
    text = "\n".join(prose(body))
    source = [line for line in prose(body) if line.strip().lower().startswith("source:")]
    if not source:
        report.error(rel, "no 'Source:' line with the documentation's name, version and date")
    else:
        if not DATE.search(source[0]):
            report.error(rel, "the Source line has no date as YYYY-MM-DD")
        if not VERSION.search(DATE.sub("", URL.sub("", source[0]))):
            report.error(rel, "the Source line has no version: write it, or 'version not stated'")
    guidance = [line for line in prose(body) if line.strip() and not line.strip().startswith("#")]
    total = len(path.read_text(encoding="utf-8").splitlines())
    if len(guidance) < MIN_BODY_LINES:
        report.warn(rel, f"only {len(guidance)} lines of guidance: a micro-skill; merge it "
                         "into its nearest theme")
    if total > MAX_LINES:
        report.warn(rel, f"{total} lines: split the theme or move lookup tables to references/")
    if not URL.search(text):
        report.warn(rel, "no https link: link the pages the skill summarizes")
    if "newer version" not in text.lower():
        report.warn(rel, "no sentence telling the agent to check the pages when the "
                         "documentation is a newer version")
    headings = [line.strip() for line in prose(body) if line.startswith("## ")]
    if not headings or headings[-1].lower() != "## improving this skill" \
            or "lessons learned" not in text.lower():
        report.warn(rel, "does not end by proposing lessons learned "
                         "(a last section '## Improving this skill')")
    check_links(path, body, rel, report)


class Report:
    def __init__(self):
        self.items = []

    def error(self, where, message):
        self.items.append({"level": "ERROR", "where": where, "message": message})

    def warn(self, where, message):
        self.items.append({"level": "WARN", "where": where, "message": message})

    @property
    def errors(self):
        return [i for i in self.items if i["level"] == "ERROR"]


def check(domain):
    domain = Path(domain).resolve()
    report = Report()
    listed = check_router(domain, report)
    folders = sorted(p.parent for p in domain.glob("*/SKILL.md"))
    names = {f.name for f in folders}
    for folder in folders:
        check_skill(folder, report)
        if listed and folder.name not in listed:
            report.error(f"{folder.name}/SKILL.md", "skill is not in the router's table")
    for name in sorted(listed - names):
        report.error("SKILL.md", f"table lists '{name}' but {name}/SKILL.md does not exist")
    count = len(folders)
    if count < MIN_SKILLS or count > MAX_SKILLS:
        report.warn(".", f"{count} skills, outside {MIN_SKILLS} to {MAX_SKILLS}: say why in "
                         "the report, or merge or split themes")
    return report, count


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("domain")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if not Path(args.domain).is_dir():
        print(f"error: {args.domain} is not a folder", file=sys.stderr)
        return 2
    report, count = check(args.domain)
    if args.json:
        print(json.dumps({"skills": count, "items": report.items}, indent=2))
    else:
        for item in report.items:
            print(f"{item['level']} {item['where']}: {item['message']}")
        print(f"{count} skills, {len(report.errors)} errors, "
              f"{len(report.items) - len(report.errors)} warnings")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
