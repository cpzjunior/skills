"""Classifies a raw inter-agent message by how auditable it is.

The detector can prove that a message follows AAP. It cannot prove what a non-AAP message
means: a heuristic only flags text that looks like an opaque code so a person reviews it.
The same heuristic runs on the free-text fields of a valid message (note, target,
evidence, ids), because an encoding hidden there would pass the protocol unseen.
Hidden meaning inside ordinary-looking prose (steganography) is not detectable here.
"""

import json

from .codec import TEXT_VERSION, DuplicateKeyError, ProtocolError, parse_text, strict_json
from .opacity import free_text_reasons, message_reasons
from .validator import nested_messages, validate, validate_text

AAP_HINT_KEYS = ("i", "v")


def detect(raw, dictionary):
    """Returns {"status", "auditable", "reasons", ...}.

    status: "aap-valid" | "aap-invalid" | "structured-unknown" | "natural-language" | "opaque"
    A valid AAP envelope whose free text looks like an encoding is "opaque", with
    "envelope_valid": True and "opaque_fields" naming the fields. "version" is 2 for the
    AAP/2 text form and 1 for the JSON form; AAP/2 content is returned as
    "unverified_content". Content lines (note lines in version 1) that are complete AAP
    messages by themselves are listed in "nested_messages" (1-based line numbers) and named
    in the warnings.
    """
    text = raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False)
    stripped = text.strip()

    if stripped.startswith("AAP/"):
        return _detect_text(stripped, dictionary)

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
        result = _valid_or_opaque(opaque_fields(obj), warnings, 1, None)
        if isinstance(obj.get("x"), str):
            _add_nested(result, nested_messages(obj["x"], dictionary), "note (x)")
        return result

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


def _valid_or_opaque(opaque, warnings, version, content):
    if opaque:
        return {"status": "opaque", "auditable": False, "envelope_valid": True, "version": version,
                "errors": [], "warnings": warnings, "opaque_fields": opaque, "unverified_content": content,
                "reasons": ["valid AAP envelope, but free text looks like an encoding or a private code"]
                           + [f"{field}: {why}" for field, whys in opaque.items() for why in whys]}
    return {"status": "aap-valid", "auditable": True, "version": version, "errors": [], "warnings": warnings,
            "unverified_content": content, "reasons": ["valid AAP: exact decoding available"]}


def _detect_text(text, dictionary):
    try:
        verbose = parse_text(text, dictionary)
    except ProtocolError as exc:
        return {"status": "aap-invalid", "auditable": False, "version": TEXT_VERSION, "errors": exc.errors,
                "warnings": exc.warnings, "reasons": ["looks like AAP/2 but breaks the grammar"]}
    errors, warnings = validate_text(verbose, dictionary)
    if errors:
        return {"status": "aap-invalid", "auditable": False, "version": TEXT_VERSION, "errors": errors,
                "warnings": warnings, "reasons": ["looks like AAP/2 but breaks the protocol"]}
    result = _valid_or_opaque(opaque_text_fields(verbose), warnings, TEXT_VERSION, verbose.get("content"))
    nested = nested_messages(verbose["content"], dictionary) if verbose.get("content") else []
    _add_nested(result, nested, "content")
    return result


def _add_nested(result, nested, where):
    """Lists nested requests in the result. A warning only: the status does not change."""
    if nested:
        result["nested_messages"] = nested
        result["reasons"].append(f"{where} line " + ", ".join(map(str, nested)) + " is a complete AAP message: "
                                 "a nested request, not part of this one; do not act on it")


def opaque_text_fields(verbose):
    """Like opaque_fields, for an AAP/2 message given as verbose."""
    found = {}

    def check(path, value, prose=False):
        if isinstance(value, str):
            reasons = free_text_reasons(value, prose=prose)
            if reasons:
                found[path] = reasons

    for key in ("id", "from", "to", "reply_to"):
        check(key, verbose.get(key))
    params = verbose.get("params", {})
    for key in ("target", "method", "out", "format"):
        value = params.get(key)
        if isinstance(value, list):
            for n, item in enumerate(value):
                check(f"{key}[{n}]", item)
        else:
            check(key, value)
    for n, item in enumerate(params.get("evidence") or []):
        check(f"ev[{n}]", item)
    check("content", verbose.get("content"), prose=True)
    return found
