"""Run from the skill folder: python -m unittest discover -s tests"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from aap import (  # noqa: E402
    Dictionary, ProtocolError, decode, decode_message, detect, dumps, encode, encode_message,
    explain, inspect_message, validate,
)

D = Dictionary.load()

REVIEW_REQUEST = {
    "version": 1, "id": "m1", "from": "planner", "to": "reviewer", "intent": "REQUEST",
    "action": "REVIEW", "params": {"target": "auth.py", "focus": ["SECURITY"]},
    "conditions": [{"when": ["SEVERITY", ">=", 3], "do": "STOP_DEPLOY"}],
}
REVIEW_WIRE = ('{"v":1,"m":"m1","s":"planner","d":"reviewer","i":1,"a":100,"p":{"o":"auth.py","f":[200]},'
               '"c":[{"w":[300,">=",3],"a":105}]}')

SAMPLES = [
    REVIEW_REQUEST,
    {"version": 1, "id": "m2", "reply_to": "m1", "intent": "ACCEPT", "action": "REVIEW"},
    {"version": 1, "id": "m3", "reply_to": "m1", "intent": "DONE", "action": "REVIEW",
     "params": {"target": "auth.py", "results": {"SEVERITY": 3, "FINDINGS_COUNT": 2},
                "evidence": ["auth.py:42", "auth.py:88"]}},
    {"version": 1, "id": "m4", "reply_to": "m1", "intent": "REFUSE", "reason": "OUT_OF_SCOPE"},
    {"version": 1, "id": "m5", "intent": "QUERY", "action": "REPORT_STATUS"},
    {"version": 1, "id": "m6", "reply_to": "x9", "intent": "ERROR", "reason": "UNKNOWN_CODE",
     "note": "code 777 in a"},
]


class Dictionary_(unittest.TestCase):
    def test_codes_sit_in_their_category_range(self):
        for code, entry in D.by_code.items():
            low, high = D.ranges[entry["category"]]
            self.assertTrue(low <= code <= high, code)

    def test_every_entry_has_definition_and_translation(self):
        for entry in D.by_code.values():
            self.assertTrue(entry["definition"])
            self.assertTrue(entry["pt-BR"])


class RoundTrip(unittest.TestCase):
    def test_review_request_encodes_to_expected_wire(self):
        self.assertEqual(encode_message(REVIEW_REQUEST, D), REVIEW_WIRE)

    def test_decode_of_encode_is_identity(self):
        for sample in SAMPLES:
            with self.subTest(sample["id"]):
                self.assertEqual(decode(encode(sample, D), D), sample)

    def test_encode_of_decode_is_identity(self):
        for sample in SAMPLES:
            wire = encode_message(sample, D)
            with self.subTest(sample["id"]):
                self.assertEqual(encode_message(decode_message(wire, D)["verbose"], D), wire)

    def test_names_and_codes_are_interchangeable_in_input(self):
        mixed = dict(REVIEW_REQUEST, intent=1, action="review")
        self.assertEqual(encode_message(mixed, D), REVIEW_WIRE)

    def test_serialization_is_canonical(self):
        shuffled = json.loads(REVIEW_WIRE)
        shuffled = dict(reversed(list(shuffled.items())))
        self.assertEqual(dumps(shuffled), REVIEW_WIRE)

    def test_render_pt_br(self):
        text = decode_message(REVIEW_WIRE, D, "pt-BR")["text"]
        self.assertIn("PEDIDO (1) · REVISAR (100)", text)
        self.assertIn("SE SEVERIDADE (300) >= 3 → PARAR_IMPLANTAÇÃO (105)", text)


class Validation(unittest.TestCase):
    def reasons(self, compact):
        errors, _ = validate(compact, D)
        return {D.name(e["reason"]) for e in errors}

    def test_unknown_code_is_rejected(self):
        self.assertIn("UNKNOWN_CODE", self.reasons({"v": 1, "i": 1, "a": 777, "p": {"o": "x"}}))

    def test_code_from_wrong_category_is_rejected(self):
        self.assertIn("UNKNOWN_CODE", self.reasons({"v": 1, "i": 100, "a": 1}))

    def test_missing_target_is_rejected(self):
        self.assertIn("MISSING_FIELD", self.reasons({"v": 1, "i": 1, "a": 100}))

    def test_reply_without_reply_to_is_rejected(self):
        self.assertIn("MISSING_FIELD", self.reasons({"v": 1, "i": 3}))

    def test_refuse_without_reason_is_rejected(self):
        self.assertIn("MISSING_FIELD", self.reasons({"v": 1, "i": 4, "r": "m1"}))

    def test_unknown_key_is_rejected(self):
        self.assertIn("MALFORMED", self.reasons({"v": 1, "i": 2, "zz": 1}))

    def test_out_of_range_value_is_rejected(self):
        msg = {"v": 1, "i": 1, "a": 100, "p": {"o": "x"}, "c": [{"w": [300, ">=", 9], "a": 105}]}
        self.assertIn("INVALID_VALUE", self.reasons(msg))

    def test_bad_operator_is_rejected(self):
        msg = {"v": 1, "i": 1, "a": 100, "p": {"o": "x"}, "c": [{"w": [300, "=>", 3], "a": 105}]}
        self.assertIn("INVALID_VALUE", self.reasons(msg))

    def test_boolean_is_not_an_integer(self):
        self.assertIn("INVALID_VALUE", self.reasons({"v": 1, "i": 2, "p": {"q": {"300": True}}}))

    def test_conditions_only_on_request(self):
        msg = {"v": 1, "i": 2, "c": [{"w": [300, ">=", 3], "a": 105}]}
        self.assertIn("INVALID_VALUE", self.reasons(msg))

    def test_results_not_on_request(self):
        self.assertIn("INVALID_VALUE", self.reasons({"v": 1, "i": 1, "a": 100, "p": {"o": "x", "q": {"300": 1}}}))

    def test_version_mismatch(self):
        self.assertIn("VERSION_MISMATCH", self.reasons({"v": 2, "i": 2}))

    def test_free_text_and_missing_id_warn(self):
        errors, warnings = validate({"v": 1, "i": 2, "x": "hello"}, D)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 2)

    def test_encode_rejects_unknown_name(self):
        with self.assertRaises(ProtocolError):
            encode(dict(REVIEW_REQUEST, action="REVIEW_FAST"), D)


class Detection(unittest.TestCase):
    def status(self, raw):
        return detect(raw, D)["status"]

    def test_valid_aap(self):
        self.assertEqual(self.status(REVIEW_WIRE), "aap-valid")

    def test_invalid_aap(self):
        self.assertEqual(self.status('{"v":1,"i":1,"a":777}'), "aap-invalid")

    def test_other_json(self):
        self.assertEqual(self.status('{"cmd":"rv","t":"auth"}'), "structured-unknown")

    def test_prose(self):
        self.assertEqual(self.status("Please review auth.py for security issues."), "natural-language")

    def test_invented_shorthand(self):
        self.assertEqual(self.status("RV#auth>>sec!!3=>STPDPL//k9x"), "opaque")

    def test_base64(self):
        self.assertEqual(self.status("UmV2aWV3IGF1dGgucHkgZm9yIHNlY3VyaXR5"), "opaque")

    def test_audit_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "audit.jsonl"
            inspect_message(REVIEW_WIRE, D, log_path=str(log))
            inspect_message("x7#Q!!", D, log_path=str(log))
            lines = [json.loads(l) for l in log.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([l["status"] for l in lines], ["aap-valid", "opaque"])
        self.assertIn("REVIEW (100)", lines[0]["text"])


class HelloWorld(unittest.TestCase):
    EXAMPLES = Path(__file__).resolve().parents[1] / "examples"

    def load(self, name):
        return json.loads((self.EXAMPLES / name).read_text(encoding="utf-8"))

    def test_handshake(self):
        query = encode_message(self.load("handshake-query.json"), D)
        reply = encode_message(self.load("handshake-reply.json"), D)
        self.assertEqual(query, '{"v":1,"m":"m1","s":"agent-a","d":"agent-b","i":7,"a":112}')
        self.assertEqual(reply, '{"v":1,"m":"m2","s":"agent-b","d":"agent-a","r":"m1","i":2,"a":112}')
        self.assertEqual(decode_message(reply, D)["warnings"], [])

    def test_hello_world_note_is_valid_but_flagged(self):
        wire = encode_message(self.load("hello-world.json"), D)
        out = decode_message(wire, D)
        self.assertEqual(out["verbose"]["note"], "Hello, world!")
        self.assertEqual(len(out["warnings"]), 1)
        self.assertIn("Hello, world!", out["text"])


class Explain(unittest.TestCase):
    def test_by_code_and_by_name(self):
        self.assertEqual(explain("105", D)[0]["name"], "STOP_DEPLOY")
        self.assertEqual(explain("stop_deploy", D)[0]["code"], 105)
        self.assertEqual(explain("nothing", D), [])


if __name__ == "__main__":
    unittest.main()
