"""Run from the skill folder: python -m unittest discover -s tests"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_skills  # noqa: E402
import openapi_groups  # noqa: E402


def op(tags=None, ref=None, summary="do it"):
    body = {"summary": summary, "responses": {"200": {"description": "ok"}}}
    if tags is not None:
        body["tags"] = tags
    if ref:
        body["responses"]["200"]["content"] = {
            "application/json": {"schema": {"$ref": f"#/components/schemas/{ref}"}}}
    return body


def spec(paths, **extra):
    return {"openapi": "3.0.3", "info": {"title": "Shop", "version": "1.2.0"}, "paths": paths,
            **extra}


SHOP = spec({
    "/v1/books": {"get": op(["book"], "Book"), "post": op(["book"], "Book")},
    "/v1/books/{id}": {"get": op(["book"], "Book"), "delete": op(["book"])},
    "/v1/books/{id}/cover": {"put": op(["book"], "Cover")},
    "/v1/loans": {"get": op(["loan"], "Loan"), "post": op(["loan"], "Loan")},
    "/v1/loans/{id}": {"get": op(["loan"], "Loan"), "patch": op(["loan"], "Loan")},
    "/v1/members/login": {"post": op(["member"], "Book")},
}, tags=[{"name": "book", "description": "Everything about books"}])


class OpenApiGroupsTest(unittest.TestCase):
    def names(self, report):
        return {g["name"]: len(g["operations"]) for g in report["groups"]}

    def test_groups_by_first_tag_not_by_endpoint(self):
        report = openapi_groups.analyze(SHOP)
        self.assertEqual(self.names(report), {"book": 5, "loan": 4, "member": 1})
        self.assertEqual(report["operation_count"], 10)
        self.assertEqual(report["version"], "1.2.0")
        book = next(g for g in report["groups"] if g["name"] == "book")
        self.assertEqual(book["description"], "Everything about books")
        self.assertEqual(book["schemas"], ["Book", "Cover"])

    def test_small_group_gets_the_neighbor_sharing_most_schemas(self):
        member = next(g for g in openapi_groups.analyze(SHOP)["groups"] if g["name"] == "member")
        self.assertTrue(member["small"])
        self.assertEqual(member["merge_into"], "book")

    def test_merge_hint_is_not_won_by_the_largest_group(self):
        def uses(tag, *names):
            return {f"/{tag}/{n}": {"get": op([tag], n)} for n in names}
        paths = {}
        paths.update(uses("big", "Summary", "VersionRef", "Lang", *[f"Big{i}" for i in range(30)]))
        paths.update(uses("items", "VersionRef", "MachineSummary", "Item"))
        paths.update(uses("other1", "Summary", "Lang", "O1"))
        paths.update(uses("other2", "Summary", "Lang", "O2"))
        paths.update(uses("other3", "Lang", "O3"))
        paths["/machines"] = {"get": op(["machines"], "Summary"),
                              "post": op(["machines"], "VersionRef")}
        paths["/machines/{id}"] = {"get": op(["machines"], "Lang"),
                                   "put": op(["machines"], "MachineSummary")}
        groups = {g["name"]: g for g in openapi_groups.analyze(spec(paths), small=5)["groups"]}
        # big shares 3 schemas and items only 2, but big's are summaries many groups use.
        self.assertEqual(len(set(groups["machines"]["schemas"]) & set(groups["big"]["schemas"])), 3)
        self.assertEqual(groups["machines"]["merge_into"], "items")

    def test_x_tag_groups_win_over_tags(self):
        report = openapi_groups.analyze(dict(SHOP, **{"x-tagGroups": [
            {"name": "Catalog", "tags": ["book", "member"]}, {"name": "Lending", "tags": ["loan"]}]}))
        self.assertEqual(self.names(report), {"Catalog": 6, "Lending": 4})
        catalog = next(g for g in report["groups"] if g["name"] == "Catalog")
        self.assertEqual(catalog["basis"], "x-tagGroups")
        self.assertEqual(catalog["tags"], ["book", "member"])

    def test_untagged_operations_group_by_path_after_version_prefix(self):
        report = openapi_groups.analyze(spec({
            "/api/v2/invoices": {"get": op()}, "/api/v2/invoices/{id}": {"get": op()},
            "/api/v2/customers": {"get": op()}, "/": {"get": op()}}))
        self.assertEqual(self.names(report), {"invoices": 2, "customers": 1, "root": 1})
        self.assertTrue(all(g["basis"] == "path" for g in report["groups"]))

    def test_swagger_2_definitions_and_security(self):
        report = openapi_groups.analyze({
            "swagger": "2.0", "info": {"title": "Old", "version": "1"},
            "securityDefinitions": {"api_key": {"type": "apiKey"}},
            "paths": {"/pets": {"get": {"tags": ["pet"], "responses": {"200": {
                "schema": {"$ref": "#/definitions/Pet"}}}}}}})
        self.assertEqual(report["groups"][0]["schemas"], ["Pet"])
        self.assertEqual(report["security"], ["api_key"])
        self.assertEqual(report["spec"], "swagger 2.0")

    def test_refs_are_followed_through_components_and_nested_schemas(self):
        report = openapi_groups.analyze(spec(
            {"/pets": {"post": {"tags": ["pet"],
                                "requestBody": {"$ref": "#/components/requestBodies/PetBody"},
                                "responses": {"200": {"$ref": "#/components/responses/PetOk"}}}}},
            components={
                "requestBodies": {"PetBody": {"content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/Pet"}}}}},
                "responses": {"PetOk": {"description": "ok", "content": {"application/json": {
                    "schema": {"$ref": "#/components/schemas/Pet"}}}}},
                "schemas": {"Pet": {"properties": {"tags": {"items": {
                    "$ref": "#/components/schemas/Tag"}}, "self": {"$ref": "#/components/schemas/Pet"}}},
                    "Tag": {"type": "object"}}}))
        self.assertEqual(report["groups"][0]["schemas"], ["Pet", "Tag"])

    def test_security_per_operation(self):
        report = openapi_groups.analyze(spec(
            {"/a": {"get": dict(op(["a"]), security=[{"oauth": ["read"]}])},
             "/b": {"get": dict(op(["a"]), security=[])}, "/c": {"get": op(["a"])}},
            security=[{"api_key": []}],
            components={"securitySchemes": {"api_key": {}, "oauth": {}}}))
        self.assertEqual([o["security"] for o in report["groups"][0]["operations"]],
                         [["oauth"], [], ["api_key"]])
        text = openapi_groups.render(report)
        self.assertIn("- GET /b: do it [auth: none]", text)
        self.assertIn("- GET /a: do it [auth: oauth]", text)

    def test_spec_from_stdin(self):
        out = io.StringIO()
        old = sys.stdin
        sys.stdin = io.StringIO(json.dumps(SHOP))
        try:
            with contextlib.redirect_stdout(out):
                self.assertEqual(openapi_groups.main(["-"]), 0)
        finally:
            sys.stdin = old
        self.assertIn("10 operations in 3 groups", out.getvalue())

    def test_range_warnings(self):
        few = openapi_groups.analyze(spec({"/a": {"get": op(["a"])}}))
        self.assertIn("under 3", few["warnings"][0])
        many = openapi_groups.analyze(spec({f"/r{i}": {"get": op([f"t{i}"])} for i in range(10)}))
        self.assertIn("over 9", many["warnings"][0])
        self.assertEqual(openapi_groups.analyze(SHOP)["warnings"], [])

    def test_deprecated_and_path_level_parameters(self):
        paths = {"/books/{id}": {"parameters": [{"$ref": "#/components/schemas/BookId"}],
                                 "get": dict(op(["book"]), deprecated=True)}}
        group = openapi_groups.analyze(spec(paths))["groups"][0]
        self.assertTrue(group["operations"][0]["deprecated"])
        self.assertEqual(group["schemas"], ["BookId"])

    def test_cli_reads_json_and_yaml_and_rejects_non_specs(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(out):
            path = Path(tmp) / "spec.json"
            path.write_text(json.dumps(SHOP), encoding="utf-8")
            self.assertEqual(openapi_groups.main([str(path)]), 0)
            self.assertEqual(openapi_groups.main([str(path), "--json"]), 0)
            bad = Path(tmp) / "bad.json"
            bad.write_text('{"info": {}}', encoding="utf-8")
            self.assertEqual(openapi_groups.main([str(bad)]), 2)
            try:
                import yaml  # noqa: F401
            except ImportError:
                return
            ypath = Path(tmp) / "spec.yaml"
            ypath.write_text("openapi: 3.0.0\ninfo: {title: Y, version: '2'}\npaths:\n"
                             "  /x:\n    get: {tags: [x], responses: {}}\n", encoding="utf-8")
            self.assertEqual(openapi_groups.main([str(ypath)]), 0)

    def test_render_lists_groups_and_merge_hint(self):
        text = openapi_groups.render(openapi_groups.analyze(SHOP))
        self.assertIn("| member | tags | 1 | 1 | small: merge into book? |", text)
        self.assertIn("- PUT /v1/books/{id}/cover: do it", text)


GUIDANCE = "\n".join(f"- Rule {i} with its reason." for i in range(25))


def skill_text(name, source="Source: Shop API 1.2.0, https://example.com/docs, read on 2026-12-24.",
               body=GUIDANCE, description="Manage the books of the Shop API: list, add, "
               "update and delete books and covers. Use for any book task."):
    return (f"---\nname: {name}\ndescription: >\n  {description}\n---\n\n# {name}\n\n"
            f"{source}\nIf the current documentation is a newer version, check the linked pages.\n\n"
            f"{body}\n\n## Where to look\n\n- [Books](https://example.com/docs/books)\n\n"
            "## Improving this skill\n\nPropose lessons learned.\n")


def router_text(names, extra=""):
    rows = "\n".join(f"| Task {n} | `{n}/SKILL.md` |" for n in names)
    return ("---\nname: shop\ndescription: Shop API domain. Use for anything about the Shop API; "
            f"routes to the matching skill.\n---\n\n# Shop\n\nRead only the skill that matches "
            f"the task.\n{extra}\n| Task | Skill |\n|---|---|\n{rows}\n")


class CheckSkillsTest(unittest.TestCase):
    def build(self, tmp, names=("shop-basics", "shop-books", "shop-loans"), router=None,
              skills=None):
        domain = Path(tmp) / "shop"
        domain.mkdir()
        (domain / "SKILL.md").write_text(router or router_text(names), encoding="utf-8")
        for name in names:
            (domain / name).mkdir()
            text = (skills or {}).get(name) or skill_text(name)
            (domain / name / "SKILL.md").write_text(text, encoding="utf-8")
        return domain

    def run_check(self, domain):
        report, count = check_skills.check(domain)
        return count, [(i["level"], i["where"], i["message"]) for i in report.items]

    def messages(self, items, level):
        return " | ".join(m for lv, _, m in items if lv == level)

    def test_valid_domain_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            count, items = self.run_check(self.build(tmp))
            self.assertEqual(count, 3)
            self.assertEqual(items, [])
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check_skills.main([str(Path(tmp) / "shop")]), 0)

    def test_current_folder_as_domain(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp)
            old = os.getcwd()
            os.chdir(domain)
            try:
                self.assertEqual(self.run_check(Path("."))[1], [])
            finally:
                os.chdir(old)

    def test_name_must_equal_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={"shop-books": skill_text("books")})
            self.assertIn("differs from folder", self.messages(self.run_check(domain)[1], "ERROR"))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(check_skills.main([str(domain)]), 1)

    def test_bad_name_and_missing_description(self):
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, names=("Shop_Books", "shop-a", "shop-b"),
                                skills={"Shop_Books": skill_text("Shop_Books"),
                                        "shop-a": "---\nname: shop-a\n---\nSource: x 2026-01-01\n"})
            errors = self.messages(self.run_check(domain)[1], "ERROR")
            self.assertIn("lowercase words joined by hyphens", errors)
            self.assertIn("no description", errors)

    def test_missing_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={"shop-books": "# Books\n"})
            self.assertIn("no frontmatter", self.messages(self.run_check(domain)[1], "ERROR"))

    def test_router_needs_a_table_and_every_skill_in_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, router=router_text(["shop-basics", "shop-books", "shop-gone"]))
            errors = self.messages(self.run_check(domain)[1], "ERROR")
            self.assertIn("table lists 'shop-gone'", errors)
            self.assertIn("skill is not in the router's table", errors)
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, router="---\nname: shop\ndescription: Shop API domain for "
                                            "every task about the Shop API.\n---\n# Shop\n")
            self.assertIn("no table of skills", self.messages(self.run_check(domain)[1], "ERROR"))

    def test_router_with_rules_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            extra = "\n".join(f"Always do thing {i}." for i in range(5))
            domain = self.build(tmp, router=router_text(
                ["shop-basics", "shop-books", "shop-loans"], extra))
            self.assertIn("router holds 6 lines", self.messages(self.run_check(domain)[1], "WARN"))

    def test_source_line_with_date_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={
                "shop-books": skill_text("shop-books", source="Based on the docs."),
                "shop-loans": skill_text("shop-loans", source="Source: Shop API, version not stated.")})
            errors = self.messages(self.run_check(domain)[1], "ERROR")
            self.assertIn("no 'Source:' line", errors)
            self.assertIn("no date as YYYY-MM-DD", errors)

    def test_range_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            count, items = self.run_check(self.build(tmp, names=("shop-books", "shop-loans")))
            self.assertEqual(count, 2)
            self.assertIn("2 skills, outside 3 to 9", self.messages(items, "WARN"))
        with tempfile.TemporaryDirectory() as tmp:
            names = tuple(f"shop-t{i}" for i in range(10))
            self.assertIn("10 skills, outside 3 to 9",
                          self.messages(self.run_check(self.build(tmp, names=names))[1], "WARN"))

    def test_micro_and_do_everything_skills_warn(self):
        long_body = "\n".join(f"- Rule {i}." for i in range(260))
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={
                "shop-books": skill_text("shop-books", body="- One rule."),
                "shop-loans": skill_text("shop-loans", body=long_body)})
            warnings = self.messages(self.run_check(domain)[1], "WARN")
            self.assertIn("a micro-skill", warnings)
            self.assertIn("split the theme or move lookup tables", warnings)

    def test_router_rows_may_be_markdown_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            names = ("shop-basics", "shop-books", "shop-loans")
            rows = "\n".join(f"| Task | [{n}]({n}/SKILL.md) |" for n in names)
            router = router_text(names).split("| Task | Skill |")[0] + "| Task | Skill |\n|---|---|\n" + rows
            self.assertEqual(self.run_check(self.build(tmp, router=router))[1], [])

    def test_source_line_needs_a_version_besides_the_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={
                "shop-books": skill_text("shop-books", source="Source: 2026-12-24 https://x.org/v1.2"),
                "shop-loans": skill_text("shop-loans", source="Source: Shop, version not stated, "
                                                              "read on 2026-12-24.")})
            items = self.run_check(domain)[1]
            self.assertEqual([w for lv, w, m in items if lv == "ERROR"], ["shop-books/SKILL.md"])
            self.assertIn("no version", self.messages(items, "ERROR"))

    def test_code_blocks_count_neither_as_guidance_nor_as_links(self):
        code = "```csharp\n" + "\n".join(f"var x{i} = {i};" for i in range(25)) + \
               "\n[a](missing.md)\n```"
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={"shop-books": skill_text("shop-books", body=code)})
            items = self.run_check(domain)[1]
            self.assertIn("a micro-skill", self.messages(items, "WARN"))
            self.assertEqual(self.messages(items, "ERROR"), "")

    def test_no_link_and_no_newer_version_sentence_warn(self):
        text = skill_text("shop-books").replace("https://example.com/docs/books", "books.md") \
            .replace("https://example.com/docs", "the Shop docs") \
            .replace("If the current documentation is a newer version, check the linked pages.", "")
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={"shop-books": text})
            (domain / "shop-books" / "books.md").write_text("x", encoding="utf-8")
            warnings = self.messages(self.run_check(domain)[1], "WARN")
            self.assertIn("no https link", warnings)
            self.assertIn("newer version", warnings)

    def test_lessons_must_be_the_last_section(self):
        text = skill_text("shop-books") + "\n## Extra\n\nMore text.\n"
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={"shop-books": text})
            self.assertIn("last section", self.messages(self.run_check(domain)[1], "WARN"))

    def test_angle_bracket_links_are_checked(self):
        body = GUIDANCE + "\nSee [b](<references/my file.md>)."
        with tempfile.TemporaryDirectory() as tmp:
            domain = self.build(tmp, skills={"shop-books": skill_text("shop-books", body=body)})
            self.assertIn("missing file references/my file.md",
                          self.messages(self.run_check(domain)[1], "ERROR"))

    def test_short_description_and_no_lessons_warn(self):
        with tempfile.TemporaryDirectory() as tmp:
            text = skill_text("shop-books", description="Books.").replace(
                "Propose lessons learned.", "Done.")
            domain = self.build(tmp, skills={"shop-books": text})
            warnings = self.messages(self.run_check(domain)[1], "WARN")
            self.assertIn("description is short", warnings)
            self.assertIn("lessons learned", warnings)

    def test_relative_links_must_exist(self):
        with tempfile.TemporaryDirectory() as tmp:
            body = GUIDANCE + "\nSee [options](references/options.md) and [site](https://x.org)."
            domain = self.build(tmp, skills={"shop-books": skill_text("shop-books", body=body)})
            self.assertIn("link to missing file references/options.md",
                          self.messages(self.run_check(domain)[1], "ERROR"))
            (domain / "shop-books" / "references").mkdir()
            (domain / "shop-books" / "references" / "options.md").write_text("x", encoding="utf-8")
            self.assertEqual(self.messages(self.run_check(domain)[1], "ERROR"), "")

    def test_this_skill_passes_its_own_frontmatter_rules(self):
        meta, _ = check_skills.parse(ROOT / "SKILL.md")
        self.assertEqual(meta["name"], ROOT.name)
        self.assertLess(len(meta["description"]), check_skills.MAX_DESCRIPTION)


if __name__ == "__main__":
    unittest.main()
