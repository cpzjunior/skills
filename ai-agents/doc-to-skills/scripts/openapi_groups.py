"""Group the operations of an OpenAPI or Swagger spec into themes. Standard library only
(PyYAML is used for YAML specs when it is installed).

Usage:
  python openapi_groups.py spec.json [--json] [--small 3]
  python openapi_groups.py - < spec.yaml

Grouping, in this order: the spec's x-tagGroups (a grouping of tags made by its authors),
then each operation's first tag, then the first path segment after version prefixes such as
/api or /v2. For each group it lists the operations, the schemas they use and, for a group
with fewer operations than --small, the nearest group to merge it into: the one sharing the
most schemas, each weighted by how few groups use it, then the most path segments. A schema
that many groups use (a shared summary) says little; one that only two groups use links them., and each operation's security schemes. Schemas
are followed through every $ref, including request bodies, responses, parameters and
schemas nested in other schemas. It never makes a group per endpoint.
"""

import argparse
import json
import re
import sys
from pathlib import Path

METHODS = ("get", "put", "post", "delete", "patch", "options", "head", "trace")
REF = re.compile(r"#/((?:components/)?[A-Za-z]+)/([^\"'/#]+)")
SCHEMA_SECTIONS = ("components/schemas", "definitions")
VERSION_SEGMENT = re.compile(r"^(api|rest|v\d+(\.\d+)*)$", re.IGNORECASE)
MIN_SKILLS, MAX_SKILLS = 3, 9


class SpecError(Exception):
    """Raised when the file is not an OpenAPI or Swagger spec this script can read."""


def load(path):
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    if text.lstrip().startswith("{"):
        spec = json.loads(text)
    else:
        try:
            import yaml
        except ImportError as exc:
            raise SpecError("YAML spec needs PyYAML (pip install pyyaml); or convert it to JSON") from exc
        try:
            spec = yaml.safe_load(text)
        except yaml.YAMLError as exc:
            raise SpecError(f"not valid YAML: {exc}") from exc
    if not isinstance(spec, dict) or not isinstance(spec.get("paths"), dict):
        raise SpecError("no 'paths' object: not an OpenAPI or Swagger spec")
    return spec


def schemas_used(spec, node):
    """Names of the schemas a node reaches through $ref, following refs inside components."""
    found, seen, stack = set(), set(), [node]
    while stack:
        for section, name in REF.findall(json.dumps(stack.pop())):
            if (section, name) in seen:
                continue
            seen.add((section, name))
            if section in SCHEMA_SECTIONS:
                found.add(name)
            target = spec
            for key in section.split("/") + [name]:
                target = target.get(key) if isinstance(target, dict) else None
            if target is not None:
                stack.append(target)
    return sorted(found)


def security_of(spec, op):
    """Scheme names an operation needs: its own security, else the spec's; [] means none."""
    rules = op["security"] if "security" in op else spec.get("security") or []
    return sorted({name for rule in rules if isinstance(rule, dict) for name in rule})


def path_theme(path):
    for segment in path.strip("/").split("/"):
        if not segment or segment.startswith("{") or VERSION_SEGMENT.match(segment):
            continue
        return segment
    return "root"


def operations(spec):
    for path, item in spec["paths"].items():
        if not isinstance(item, dict):
            continue
        shared = item.get("parameters", [])
        for method in METHODS:
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            yield {
                "method": method.upper(),
                "path": path,
                "summary": op.get("summary") or op.get("operationId") or "",
                "tags": op.get("tags") or [],
                "deprecated": bool(op.get("deprecated")),
                "security": security_of(spec, op),
                "schemas": schemas_used(spec, [op, shared]),
            }


def group(spec):
    tag_groups = {}
    for entry in spec.get("x-tagGroups") or []:
        for tag in entry.get("tags", []):
            tag_groups.setdefault(tag, entry.get("name", tag))
    descriptions = {t.get("name"): t.get("description", "") for t in spec.get("tags") or []
                    if isinstance(t, dict)}
    by = "x-tagGroups" if tag_groups else "tags"
    groups = {}
    for op in operations(spec):
        if op["tags"]:
            name = tag_groups.get(op["tags"][0], op["tags"][0])
            basis = by if op["tags"][0] in tag_groups or not tag_groups else "tags"
        else:
            name, basis = path_theme(op["path"]), "path"
        g = groups.setdefault(name, {"name": name, "basis": basis, "tags": [], "description": "",
                                     "operations": [], "schemas": set()})
        for tag in op["tags"][:1]:
            if tag not in g["tags"]:
                g["tags"].append(tag)
                if not g["description"]:
                    g["description"] = descriptions.get(tag, "")
        g["operations"].append({k: op[k] for k in ("method", "path", "summary", "deprecated",
                                                    "security")})
        g["schemas"].update(op["schemas"])
    return list(groups.values())


def segments(g):
    return {s for op in g["operations"] for s in op["path"].strip("/").split("/")
            if s and not s.startswith("{") and not VERSION_SEGMENT.match(s)}


def nearest(g, others):
    users = {}
    for other in others:
        for name in other["schemas"]:
            users[name] = users.get(name, 0) + 1
    best, best_key = None, (0, 0)
    for other in others:
        if other is g:
            continue
        weight = sum(1 / users[name] for name in g["schemas"] & other["schemas"])
        key = (round(weight, 9), len(segments(g) & segments(other)))
        if key > best_key:
            best, best_key = other, key
    return best["name"] if best else None


def analyze(spec, small=3):
    groups = group(spec)
    for g in groups:
        g["small"] = len(g["operations"]) < small
        g["merge_into"] = nearest(g, groups) if g["small"] else None
    warnings = []
    if len(groups) < MIN_SKILLS:
        warnings.append(f"{len(groups)} groups, under {MIN_SKILLS}: fine for a small API; "
                        "say why in the report")
    if len(groups) > MAX_SKILLS:
        warnings.append(f"{len(groups)} groups, over {MAX_SKILLS}: merge related groups into "
                        "themes before writing skills")
    info = spec.get("info") or {}
    return {
        "title": info.get("title", ""),
        "version": info.get("version", "version not stated"),
        "spec": "swagger " + str(spec["swagger"]) if "swagger" in spec else "openapi " + str(spec.get("openapi", "?")),
        "security": sorted((spec.get("components") or {}).get("securitySchemes", {})
                           or spec.get("securityDefinitions", {})),
        "operation_count": sum(len(g["operations"]) for g in groups),
        "groups": [{**g, "schemas": sorted(g["schemas"])} for g in groups],
        "warnings": warnings,
    }


def render(report):
    lines = [f"# {report['title']} {report['version']} ({report['spec']})",
             f"{report['operation_count']} operations in {len(report['groups'])} groups. "
             f"Security schemes: {', '.join(report['security']) or 'none'}.", ""]
    lines.append("| Group | Basis | Operations | Schemas | Note |")
    lines.append("|---|---|---|---|---|")
    for g in report["groups"]:
        note = f"small: merge into {g['merge_into']}?" if g["small"] and g["merge_into"] else (
            "small" if g["small"] else "")
        lines.append(f"| {g['name']} | {g['basis']} | {len(g['operations'])} | "
                     f"{len(g['schemas'])} | {note} |")
    for g in report["groups"]:
        lines += ["", f"## {g['name']}"]
        if g["description"]:
            lines.append(g["description"].strip().splitlines()[0])
        if g["tags"] and g["tags"] != [g["name"]]:
            lines.append("Tags: " + ", ".join(g["tags"]))
        for op in g["operations"]:
            flag = f" [auth: {', '.join(op['security']) or 'none'}]"
            flag += " (deprecated)" if op["deprecated"] else ""
            summary = f": {op['summary']}" if op["summary"] else ""
            lines.append(f"- {op['method']} {op['path']}{summary}{flag}")
        if g["schemas"]:
            lines.append("Schemas: " + ", ".join(g["schemas"]))
    if report["warnings"]:
        lines += [""] + [f"WARN {w}" for w in report["warnings"]]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("spec")
    parser.add_argument("--json", action="store_true", help="print the groups as JSON")
    parser.add_argument("--small", type=int, default=3,
                        help="groups with fewer operations are flagged small (default 3)")
    args = parser.parse_args(argv)
    try:
        report = analyze(load(args.spec), args.small)
    except (OSError, ValueError, SpecError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2) if args.json else render(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
