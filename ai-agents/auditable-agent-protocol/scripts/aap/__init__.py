"""AAP (Auditable Agent Protocol): unambiguous, compact messages between agents, with exact
decoding for people and for agents that only read the dictionary.

Two forms share one dictionary:
- AAP/2, the current form: one header line of dictionary words, then optional content.
- Version 1, the earlier JSON form with numeric codes, still decoded and validated.
"""

import json

from . import audit
from .codec import (
    TEXT_PREFIX, TEXT_VERSION, ProtocolError, canonical, decode, dumps, encode, encode_text, format_text,
    is_ascii_number, loads, parse_text,
)
from .detector import detect
from .dictionary import JSON_FORM_VERSION, Dictionary
from .render import render, render_text
from .validator import validate, validate_text

__all__ = [
    "Dictionary", "ProtocolError", "canonical", "decode", "detect", "dumps", "encode", "loads",
    "render", "validate", "encode_message", "decode_message", "inspect_message", "explain",
    "check_message", "parse_text", "format_text", "encode_text", "validate_text", "render_text",
    "is_text_form", "TEXT_VERSION", "JSON_FORM_VERSION",
]


def is_text_form(raw):
    return isinstance(raw, str) and raw.lstrip().startswith("AAP/")


def encode_message(verbose, dictionary=None, version=None):
    """Verbose dict or JSON text -> wire text.

    The version comes from `version`, else from the verbose "version" field, else 1, so
    code written for version 1 keeps its output. Pass version=2 for the AAP/2 text form.
    """
    d = dictionary or Dictionary.load()
    if isinstance(verbose, str):
        verbose = loads(verbose)
    if version is None:
        version = verbose.get("version", JSON_FORM_VERSION) if isinstance(verbose, dict) else JSON_FORM_VERSION
    if version == TEXT_VERSION:
        return encode_text(verbose, d)
    return dumps(encode(verbose, d))


def check_message(raw, dictionary=None):
    """(errors, warnings) for wire text in either form. Raises nothing."""
    d = dictionary or Dictionary.load()
    try:
        if is_text_form(raw):
            return validate_text(parse_text(raw.strip(), d), d)
        return validate(loads(raw) if isinstance(raw, str) else raw, d)
    except ProtocolError as exc:
        return exc.errors, exc.warnings


def decode_message(wire, dictionary=None, lang="en"):
    """Wire text (either form) or a version 1 dict -> {"verbose", "text", "warnings", "version"}."""
    d = dictionary or Dictionary.load()
    if is_text_form(wire):
        verbose = parse_text(wire.strip(), d)
        errors, warnings = validate_text(verbose, d)
        if errors:
            raise ProtocolError(errors, warnings)
        return {"verbose": verbose, "text": render_text(verbose, d, lang), "warnings": warnings,
                "version": TEXT_VERSION}
    compact = loads(wire) if isinstance(wire, str) else wire
    verbose = decode(compact, d)
    _, warnings = validate(compact, d)
    return {"verbose": verbose, "text": render(compact, d, lang), "warnings": warnings,
            "version": JSON_FORM_VERSION}


def inspect_message(raw, dictionary=None, lang="en", log_path=None):
    """Detects, decodes when possible and optionally appends to an audit log."""
    d = dictionary or Dictionary.load()
    text_raw = raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False)
    result = detect(text_raw, d)
    verbose = text = None
    if result["status"] == "aap-valid" or result.get("envelope_valid"):
        decoded = decode_message(text_raw, d, lang)
        verbose, text = decoded["verbose"], decoded["text"]
    result.update(verbose=verbose, text=text)
    if log_path:
        audit.append(log_path, text_raw, result, verbose, text)
    return result


def explain(code_or_name, dictionary=None):
    """Dictionary entries matching a code, a name or an AAP/2 word (in any category)."""
    d = dictionary or Dictionary.load()
    value = str(code_or_name).strip()
    if is_ascii_number(value):
        entry = d.entry(int(value))
        return [entry] if entry else []
    found = [d.entry(d.by_name[c][value.upper()]) for c in d.by_name if value.upper() in d.by_name[c]]
    word = d.by_word.get(value.upper())
    if word is not None and d.entry(word) not in found:
        found.append(d.entry(word))
    return found
