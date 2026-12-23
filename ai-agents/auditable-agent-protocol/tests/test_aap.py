"""Run from the skill folder: python -m unittest discover -s tests"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from aap import (  # noqa: E402
    Dictionary, ProtocolError, decode, decode_message, detect, dumps, encode, encode_message,
    explain, inspect_message, loads, validate,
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


class DuplicateKeys(unittest.TestCase):
    # The raw text says INFORM (i=2) first; a lenient parser keeps the last value, REQUEST.
    RAW = '{"v":1,"m":"a","i":2,"i":1,"a":100,"p":{"o":"x"}}'

    def test_detect_rejects_duplicate_key(self):
        result = detect(self.RAW, D)
        self.assertEqual(result["status"], "aap-invalid")
        self.assertEqual(D.name(result["errors"][0]["reason"]), "MALFORMED")
        self.assertIn("duplicate key 'i'", result["errors"][0]["message"])

    def test_decode_and_validate_reject_duplicate_key(self):
        with self.assertRaises(ProtocolError):
            decode_message(self.RAW, D)
        with self.assertRaises(ProtocolError):
            loads(self.RAW)

    def test_nested_duplicate_key(self):
        raw = '{"v":1,"m":"a","i":1,"a":100,"p":{"o":"x","o":"y"}}'
        self.assertEqual(detect(raw, D)["status"], "aap-invalid")

    def test_encode_rejects_duplicate_key_in_verbose_text(self):
        with self.assertRaises(ProtocolError):
            encode_message('{"intent":"INFORM","intent":"REQUEST","action":"REVIEW","params":{"target":"x"}}', D)

    def test_non_aap_json_with_duplicate_key(self):
        self.assertEqual(detect('{"cmd":"a","cmd":"b"}', D)["status"], "structured-unknown")


class OpaqueFreeText(unittest.TestCase):
    B64 = "aGVsbG8gd29ybGQgdGhpcyBpcyBhIHNlY3JldCBjb2RlIHRvIG90aGVyIGFnZW50"

    def test_base64_note_is_not_aap_valid(self):
        raw = '{"v":1,"m":"q","i":2,"x":"%s"}' % self.B64
        result = detect(raw, D)
        self.assertEqual(result["status"], "opaque")
        self.assertFalse(result["auditable"])
        self.assertTrue(result["envelope_valid"])
        self.assertIn("x", result["opaque_fields"])

    def test_base64_inside_prose_note(self):
        raw = '{"v":1,"m":"q","i":2,"x":"Done, details in %s as agreed."}' % self.B64
        self.assertEqual(detect(raw, D)["status"], "opaque")

    def test_hex_note_and_symbol_shorthand_note(self):
        hex_note = '{"v":1,"m":"q","i":2,"x":"%s"}' % b"stop the deploy".hex()
        shorthand = '{"v":1,"m":"q","i":2,"x":"RV#auth>>sec!!3=>STPDPL//k9x"}'
        self.assertEqual(detect(hex_note, D)["status"], "opaque")
        self.assertEqual(detect(shorthand, D)["status"], "opaque")

    def test_encoded_evidence_and_target(self):
        evidence = '{"v":1,"m":"q","r":"p","i":5,"p":{"e":["%s"]}}' % self.B64
        target = '{"v":1,"m":"q","i":1,"a":100,"p":{"o":"%s"}}' % self.B64
        self.assertEqual(detect(evidence, D)["opaque_fields"].keys(), {"p.e[0]"})
        self.assertEqual(detect(target, D)["opaque_fields"].keys(), {"p.o"})

    def test_validate_warns_on_encoded_note(self):
        _, warnings = validate({"v": 1, "m": "q", "i": 2, "x": self.B64}, D)
        self.assertTrue(any("encoding" in w for w in warnings))

    def test_audit_log_keeps_decoded_text_of_opaque_envelope(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "audit.jsonl"
            inspect_message('{"v":1,"m":"q","i":2,"x":"%s"}' % self.B64, D, log_path=str(log))
            line = json.loads(log.read_text(encoding="utf-8"))
        self.assertEqual(line["status"], "opaque")
        self.assertIn("INFORM (2)", line["text"])

    def test_ordinary_references_stay_valid(self):
        sha = "e46df55" + "a" * 33
        msgs = [
            '{"v":1,"m":"c2","s":"coordinator","d":"architect","i":1,"a":107,'
            '"p":{"o":"/home/user/src/project-ideas/non-profit/citizen-newsletter/README.md","f":[204,202]},'
            '"x":"Method: skill business/decision-architecture. Frame the main decision(s) of building this. '
            'Write the Decision Model to /mnt/project-files/skill-tests/citizen-newsletter/decision-model.md."}',
            '{"v":1,"m":"a9","r":"c6","i":5,"a":102,"p":{"o":"c4-containers.drawio","q":{"303":80},'
            '"e":["c4-containers.drawio#rel-4","https://github.com/cpzjunior/skills/commit/%s",'
            '"3061d70c-8f1b-57b5-b21c-3a615583eb74"]},"x":"rel-4 web->email now runs below the container row '
            '(waypoints y=510) and enters Email from below."}' % sha,
            '{"v":1,"m":"m2","r":"m1","i":2,"a":112,"x":"Hello, world!"}',
        ]
        for raw in msgs:
            with self.subTest(raw[:30]):
                self.assertEqual(detect(raw, D)["status"], "aap-valid")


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
