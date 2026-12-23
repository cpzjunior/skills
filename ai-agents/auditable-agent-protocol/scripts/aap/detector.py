"""Classifies a raw inter-agent message by how auditable it is.

The detector can prove that a message follows AAP. It cannot prove what a non-AAP message
means: a heuristic only flags text that looks like an opaque code so a person reviews it.
The same heuristic runs on the free-text fields of a valid message (note, target,
evidence, ids), because an encoding hidden there would pass the protocol unseen.
Hidden meaning inside ordinary-looking prose (steganography) is not detectable here.
"""

import json

from .codec import DuplicateKeyError, strict_json
from .opacity import free_text_reasons, message_reasons
from .validator import validate

AAP_HINT_KEYS = ("i", "v")


def detect(raw, dictionary):
    """Returns {"status", "auditable", "reasons", ...}.

    status: "aap-valid" | "aap-invalid" | "structured-unknown" | "natural-language" | "opaque"
    A valid AAP envelope whose free text looks like an encoding is "opaque", with
    "envelope_valid": True and "opaque_fields" naming the fields.
    """
    text = raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False)
    stripped = text.strip()

    duplicate = None
    try:
        obj = strict_json(stripped)
    except DuplicateKeyError as exc:
        duplicate = str(exc)
        obj = json.loads(stripped)
    except ValueError:
        obj = None

    if isinstance(obj, dict) and any(k in obj for k in AAP_HINT_KEYS):
        errors, warnings = validate(obj, dictionary)
        if duplicate:
            errors.insert(0, {"reason": dictionary.by_name["reason"]["MALFORMED"], "path": "$",
                              "message": f"{duplicate}: the raw text and the parsed message differ"})
        if errors:
            return {"status": "aap-invalid", "auditable": False, "errors": errors, "warnings": warnings,
                    "reasons": ["looks like AAP but breaks the protocol"]}
        opaque = opaque_fields(obj)
        if opaque:
            return {"status": "opaque", "auditable": False, "envelope_valid": True, "errors": [],
                    "warnings": warnings, "opaque_fields": opaque,
                    "reasons": ["valid AAP envelope, but free text looks like an encoding or a private code"]
                               + [f"{field}: {why}" for field, whys in opaque.items() for why in whys]}
        return {"status": "aap-valid", "auditable": True, "errors": [], "warnings": warnings,
                "reasons": ["valid AAP: exact decoding available"]}

    if duplicate:
        return {"status": "structured-unknown", "auditable": False,
                "reasons": [f"JSON with a {duplicate}, not AAP"]}
    if obj is not None and isinstance(obj, (dict, list)):
        return {"status": "structured-unknown", "auditable": False,
                "reasons": ["JSON that is not AAP: readable structure, but its codes have no shared dictionary"]}

    reasons, entropy, word_ratio = message_reasons(stripped)
    if reasons:
        return {"status": "opaque", "auditable": False, "entropy": entropy,
                "word_ratio": word_ratio, "reasons": reasons}
    return {"status": "natural-language", "auditable": True, "entropy": entropy,
            "word_ratio": word_ratio,
            "reasons": ["readable prose: auditable by people, but meaning may be ambiguous"]}


def opaque_fields(compact):
    """Maps each free-text field of a compact message that looks encoded to its reasons."""
    found = {}

    def check(path, value, prose=False):
        if isinstance(value, str):
            reasons = free_text_reasons(value, prose=prose)
            if reasons:
                found[path] = reasons

    for key in ("m", "s", "d", "r"):
        check(key, compact.get(key))
    check("x", compact.get("x"), prose=True)
    params = compact.get("p") if isinstance(compact.get("p"), dict) else {}
    check("p.o", params.get("o"))
    for n, item in enumerate(params.get("e") or []):
        check(f"p.e[{n}]", item)
    return found
