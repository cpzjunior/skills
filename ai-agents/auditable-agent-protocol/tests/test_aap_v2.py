"""AAP/2 text form. Run from the skill folder: python -m unittest discover -s tests"""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from aap import (  # noqa: E402
    Dictionary, ProtocolError, check_message, decode_message, detect, encode_message, explain,
    format_text, inspect_message, parse_text,
)

D = Dictionary.load()

PLAN_EXAMPLE = 'AAP/2 REQ REVIEW id=m1 target="auth.py" focus=SECURITY if=SEVERITY>=3:STOP_DEPLOY'
REVIEW = {"id": "m1", "intent": "REQUEST", "action": "REVIEW",
          "params": {"target": "auth.py", "focus": ["SECURITY"]},
          "conditions": [{"when": ["SEVERITY", ">=", 3], "do": "STOP_DEPLOY"}]}

SAMPLES = [
    REVIEW,
    {"id": "c2", "from": "coordinator", "to": "architect", "intent": "REQUEST", "action": "APPLY",
     "params": {"target": "ideas/citizen-newsletter/README.md", "method": "business/decision-architecture",
                "out": "out/decision-model.md", "format": "markdown", "focus": ["COST", "CORRECTNESS"]},
     "content": "Frame the main decision of building this."},
    {"id": "a6", "intent": "ASK", "reply_to": "c3", "content": "What monthly budget can the first release count on?"},
    {"id": "c5", "intent": "ANSWER", "reply_to": "a6", "content": "Assumption, not a human commitment: BRL 2,000/month."},
    {"id": "a5", "reply_to": "c3", "intent": "DONE", "action": "PRODUCE",
     "params": {"target": "out/architecture.md", "results": {"CONFIDENCE": 55},
                "evidence": ["out/architecture.md", "out/c4-context.drawio"]}},
    {"id": "c4", "reply_to": "a6", "intent": "REFUSE", "action": "ESCALATE_TO_HUMAN", "reason": "NOT_PERMITTED"},
    {"id": "m5", "intent": "QUERY", "action": "REPORT_STATUS"},
]


def text(verbose):
    return encode_message(verbose, D, 2)


def reasons(raw):
    errors, _ = check_message(raw, D)
    return {D.name(e["reason"]) for e in errors}


class Grammar(unittest.TestCase):
    def test_plan_example_is_the_canonical_text(self):
        self.assertEqual(text(REVIEW), PLAN_EXAMPLE)

    def test_decode_of_encode_is_identity(self):
        for sample in SAMPLES:
            with self.subTest(sample["id"]):
                self.assertEqual(decode_message(text(sample), D)["verbose"], dict(sample, version=2))

    def test_encode_of_decode_is_identity(self):
        for sample in SAMPLES:
            wire = text(sample)
            with self.subTest(sample["id"]):
                self.assertEqual(text(decode_message(wire, D)["verbose"]), wire)

    def test_key_order_does_not_change_meaning(self):
        shuffled = 'AAP/2 REQ REVIEW if=SEVERITY>=3:STOP_DEPLOY focus=SECURITY target="auth.py" id=m1'
        self.assertEqual(format_text(parse_text(shuffled, D), D), PLAN_EXAMPLE)

    def test_names_words_and_codes_are_accepted_as_input(self):
        mixed = dict(REVIEW, intent="REQ", action=100)
        self.assertEqual(text(mixed), PLAN_EXAMPLE)

    def test_every_upper_case_word_is_in_the_dictionary(self):
        for sample in SAMPLES:
            header = re.sub(r'"(?:[^"\\]|\\.)*"', "", text(sample).split("\n")[0])
            for word in re.findall(r"\b[A-Z][A-Z0-9_]*\b", header.replace("AAP/2", "")):
                with self.subTest(word):
                    self.assertIn(word, D.by_word)

    def test_one_word_one_meaning(self):
        self.assertEqual(len(D.by_word), len(D.by_code))
        with self.assertRaises(ValueError):
            Dictionary({"protocol": "AAP", "version": 2, "operators": [], "ranges": {"intent": [1, 99]},
                        "codes": {"1": {"category": "intent", "name": "A", "definition": "x"},
                                  "2": {"category": "intent", "name": "B", "word": "A", "definition": "y"}}})


class QuotedValues(unittest.TestCase):
    def test_spaces_quotes_and_backslashes_round_trip(self):
        target = 'C:\\My Docs\\a "draft".md'
        wire = text({"id": "p", "intent": "REQUEST", "action": "PRODUCE",
                     "params": {"target": target, "format": "markdown"}})
        self.assertIn('target="C:\\\\My Docs\\\\a \\"draft\\".md"', wire)
        self.assertEqual(decode_message(wire, D)["verbose"]["params"]["target"], target)

    def test_free_values_must_be_quoted(self):
        self.assertIn("MALFORMED", reasons("AAP/2 REQ REVIEW id=m1 target=auth.py"))

    def test_ids_must_be_bare(self):
        self.assertIn("INVALID_VALUE", reasons('AAP/2 REQ REVIEW id="m1" target="auth.py"'))
        self.assertIn("INVALID_VALUE", reasons('AAP/2 REQ REVIEW id=m/1 target="auth.py"'))

    def test_bad_escape_and_open_quote(self):
        self.assertIn("MALFORMED", reasons('AAP/2 REQ REVIEW id=m1 target="a\\nb"'))
        self.assertIn("MALFORMED", reasons('AAP/2 REQ REVIEW id=m1 target="auth.py'))

    def test_invisible_characters_are_rejected(self):
        for ch in ("\u200b", "\u202e", "\u00a0", "\t"):
            with self.subTest(hex(ord(ch))):
                self.assertIn("INVALID_VALUE", reasons(f'AAP/2 REQ REVIEW id=m1 target="auth{ch}.py"'))

    def test_value_length_limit(self):
        self.assertIn("INVALID_VALUE", reasons('AAP/2 REQ REVIEW id=m1 target="%s"' % ("a" * 513)))


class Structure(unittest.TestCase):
    def test_unknown_words(self):
        cases = {
            'AAP/2 ORDER REVIEW id=m1 target="a"': "UNKNOWN_CODE",
            'AAP/2 REQ REVEIW id=m1 target="a"': "UNKNOWN_CODE",
            'AAP/2 REQ REVIEW id=m1 target="a" focus=SPEED': "UNKNOWN_CODE",
            'AAP/2 DONE REVIEW id=a re=m1 SPEED=3': "UNKNOWN_CODE",
            'AAP/2 REFUSE id=a re=m1 reason=BUSY': "UNKNOWN_CODE",
            'AAP/2 REQ REVIEW id=m1 target="a" color="red"': "MALFORMED",
        }
        for raw, expected in cases.items():
            with self.subTest(raw):
                self.assertIn(expected, reasons(raw))

    def test_duplicate_keys_but_repeatable_ev_and_if(self):
        self.assertIn("MALFORMED", reasons('AAP/2 REQ REVIEW id=m1 target="a" target="b"'))
        self.assertIn("MALFORMED", reasons('AAP/2 DONE REVIEW id=a re=m1 SEVERITY=1 SEVERITY=2'))
        ok = 'AAP/2 DONE REVIEW id=a re=m1 ev="a:1" ev="a:2"'
        self.assertEqual(reasons(ok), set())
        two_ifs = 'AAP/2 REQ TEST id=m1 target="svc" if=FAILED_COUNT>0:ROLLBACK if=SEVERITY>=3:STOP_DEPLOY'
        self.assertEqual(len(parse_text(two_ifs, D)["conditions"]), 2)

    def test_spacing(self):
        self.assertIn("MALFORMED", reasons('AAP/2 REQ REVIEW  id=m1 target="a"'))
        self.assertIn("MALFORMED", reasons('AAP/2 INFORM id=a \n\ntrailing space on the header'))

    def test_versions(self):
        self.assertIn("VERSION_MISMATCH", reasons('AAP/3 REQ REVIEW id=m1 target="a"'))
        self.assertIn("VERSION_MISMATCH", reasons('{"v":2,"i":2}'))

    def test_intent_rules(self):
        self.assertIn("MISSING_FIELD", reasons("AAP/2 REQ id=m1"))
        self.assertIn("MISSING_FIELD", reasons('AAP/2 ACCEPT REVIEW id=a'))
        self.assertIn("MISSING_FIELD", reasons('AAP/2 FAIL REVIEW id=a re=m1'))
        self.assertIn("INVALID_VALUE", reasons('AAP/2 REQ REVIEW id=m1 target="a" CONFIDENCE=80'))
        self.assertIn("INVALID_VALUE", reasons('AAP/2 DONE REVIEW id=a re=m1 CONFIDENCE=101'))
        self.assertIn("INVALID_VALUE", reasons('AAP/2 INFORM id=a if=SEVERITY>=3:STOP_DEPLOY'))


class NewWords(unittest.TestCase):
    def test_ask_needs_reply_to_and_content(self):
        self.assertIn("MISSING_FIELD", reasons("AAP/2 ASK id=a1 re=c3"))
        self.assertIn("MISSING_FIELD", reasons("AAP/2 ASK id=a1\n\nWhat budget?"))
        self.assertEqual(reasons("AAP/2 ASK id=a1 re=c3\n\nWhat budget?"), set())

    def test_answer_carries_content_or_results(self):
        self.assertIn("MISSING_FIELD", reasons("AAP/2 ANSWER id=c5 re=a1"))
        self.assertEqual(reasons("AAP/2 ANSWER id=c5 re=a1 CONFIDENCE=60"), set())
        self.assertEqual(reasons("AAP/2 ANSWER id=c5 re=a1\n\nAbout BRL 2,000 a month (assumption)."), set())

    def test_apply_needs_target_and_method(self):
        self.assertIn("MISSING_FIELD", reasons('AAP/2 REQ APPLY id=c2 target="README.md"'))
        ok = 'AAP/2 REQ APPLY id=c2 target="README.md" method="decision-architecture" out="model.md"'
        self.assertEqual(reasons(ok), set())

    def test_produce_needs_target_and_format(self):
        self.assertIn("MISSING_FIELD", reasons('AAP/2 REQ PRODUCE id=c3 target="architecture.md"'))
        self.assertEqual(reasons('AAP/2 REQ PRODUCE id=c3 target="architecture.md" format="markdown"'), set())

    def test_read_only_action_cannot_write(self):
        errors, _ = check_message('AAP/2 REQ ANALYZE id=c2 target="README.md" out="model.md"', D)
        self.assertEqual(D.name(errors[0]["reason"]), "INVALID_VALUE")
        self.assertIn("only reads", errors[0]["message"])

    def test_method_and_format_only_where_they_belong(self):
        self.assertIn("INVALID_VALUE", reasons('AAP/2 REQ REVIEW id=m1 target="a" method="x"'))
        self.assertIn("INVALID_VALUE", reasons('AAP/2 REQ REVIEW id=m1 target="a" format="md"'))

    def test_every_action_declares_its_effect(self):
        for code, entry in D.by_code.items():
            if entry["category"] == "action":
                with self.subTest(entry["name"]):
                    self.assertIn(entry["effect"], D.effects)
                    if entry["effect"] == "read":
                        self.assertIn("Changes nothing", entry["definition"])

    def test_new_words_are_not_version_1_codes(self):
        self.assertIn("UNKNOWN_CODE", reasons('{"v":1,"m":"x","i":1,"a":113,"p":{"o":"a"}}'))
        self.assertIn("UNKNOWN_CODE", reasons('{"v":1,"m":"x","r":"y","i":10}'))


class Content(unittest.TestCase):
    def test_blank_line_rules(self):
        self.assertIn("MALFORMED", reasons("AAP/2 INFORM id=a\nhello"))
        self.assertIn("MALFORMED", reasons("AAP/2 INFORM id=a\n\n\nhello"))
        self.assertEqual(reasons("AAP/2 INFORM id=a\n\nhello\nsecond line\n"), set())

    def test_size_and_characters(self):
        self.assertIn("INVALID_VALUE", reasons("AAP/2 INFORM id=a\n\n" + "word " * 401))
        self.assertIn("INVALID_VALUE", reasons("AAP/2 INFORM id=a\n\nhidden\u200btext"))

    def test_content_is_marked_unverified(self):
        result = detect("AAP/2 INFORM id=a\n\nThe build is green.", D)
        self.assertEqual(result["status"], "aap-valid")
        self.assertEqual(result["unverified_content"], "The build is green.")
        self.assertTrue(any("unverified" in w for w in result["warnings"]))

    def test_encoded_content_is_opaque(self):
        b64 = "aGVsbG8gd29ybGQgdGhpcyBpcyBhIHNlY3JldCBjb2RlIHRvIG90aGVyIGFnZW50"
        result = detect(f"AAP/2 INFORM id=a\n\nSee {b64} for details.", D)
        self.assertEqual(result["status"], "opaque")
        self.assertIn("content", result["opaque_fields"])
        quoted = detect(f'AAP/2 DONE REVIEW id=a re=m1 ev="{b64}"', D)
        self.assertIn("ev[0]", quoted["opaque_fields"])

    def test_audit_log_records_unverified_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "audit.jsonl"
            inspect_message("AAP/2 ASK id=a1 re=c3\n\nWhat budget?", D, log_path=str(log))
            line = json.loads(log.read_text(encoding="utf-8"))
        self.assertEqual(line["version"], 2)
        self.assertEqual(line["unverified_content"], "What budget?")
        self.assertIn("ASK", line["text"])


class Compatibility(unittest.TestCase):
    V1_WIRE = ('{"v":1,"m":"m1","s":"planner","d":"reviewer","i":1,"a":100,"p":{"o":"auth.py","f":[200]},'
               '"c":[{"w":[300,">=",3],"a":105}]}')

    def test_version_1_still_decodes(self):
        out = decode_message(self.V1_WIRE, D)
        self.assertEqual(out["version"], 1)
        self.assertIn("REVIEW (100)", out["text"])
        self.assertEqual(detect(self.V1_WIRE, D)["status"], "aap-valid")

    def test_version_1_converts_to_version_2_with_note_as_content(self):
        v1 = encode_message({"id": "m2", "reply_to": "m1", "intent": "INFORM", "action": "REPORT_STATUS",
                             "note": "Hello, world!"}, D, 1)
        verbose = decode_message(v1, D)["verbose"]
        self.assertEqual(text(verbose), "AAP/2 INFORM REPORT_STATUS id=m2 re=m1\n\nHello, world!")

    def test_explain_finds_words(self):
        self.assertEqual(explain("REQ", D)[0]["name"], "REQUEST")
        self.assertEqual(explain("APPLY", D)[0]["effect"], "write")

    def test_cli_encodes_version_2_by_default(self):
        cli = [sys.executable, str(ROOT / "scripts" / "aap_cli.py")]
        example = str(ROOT / "examples" / "handshake-query.json")
        out = subprocess.run(cli + ["encode", example], capture_output=True, text=True, check=True).stdout
        self.assertEqual(out.strip(), "AAP/2 QUERY REPORT_STATUS id=m1 from=agent-a to=agent-b")
        old = subprocess.run(cli + ["encode", example, "--version", "1"], capture_output=True, text=True,
                             check=True).stdout
        self.assertEqual(old.strip(), '{"v":1,"m":"m1","s":"agent-a","d":"agent-b","i":7,"a":112}')


class McpTools(unittest.TestCase):
    def setUp(self):
        try:
            from aap import mcp_server
        except ImportError:
            self.skipTest("mcp is not installed")
        self.server = mcp_server

    def test_tool_names_are_unchanged_and_encode_defaults_to_version_2(self):
        for name in ("aap_encode", "aap_decode", "aap_validate", "aap_inspect", "aap_explain", "aap_dictionary"):
            self.assertTrue(hasattr(self.server, name), name)
        query = {"id": "m1", "intent": "QUERY", "action": "REPORT_STATUS"}
        self.assertEqual(self.server.aap_encode(query)["wire"], "AAP/2 QUERY REPORT_STATUS id=m1")
        self.assertEqual(self.server.aap_encode(query, 1)["wire"], '{"v":1,"m":"m1","i":7,"a":112}')
        self.assertTrue(self.server.aap_validate("AAP/2 ASK id=a re=b\n\nWhat budget?")["ok"])


if __name__ == "__main__":
    unittest.main()
