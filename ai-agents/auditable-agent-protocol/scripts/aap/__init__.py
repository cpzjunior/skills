"""AAP (Auditable Agent Protocol): unambiguous, compact messages between agents, with exact
decoding for people and for agents that only read the dictionary."""

import json

from . import audit
from .codec import ProtocolError, canonical, decode, dumps, encode, loads
from .detector import detect
from .dictionary import Dictionary
from .render import render
from .validator import validate

__all__ = [
    "Dictionary", "ProtocolError", "canonical", "decode", "detect", "dumps", "encode", "loads",
    "render", "validate", "encode_message", "decode_message", "inspect_message", "explain",
]


def encode_message(verbose, dictionary=None):
    """Verbose dict or JSON text -> compact wire text."""
    d = dictionary or Dictionary.load()
    if isinstance(verbose, str):
        verbose = loads(verbose)
    return dumps(encode(verbose, d))


def decode_message(wire, dictionary=None, lang="en"):
    """Compact wire text or dict -> {"verbose", "text", "warnings"}."""
    d = dictionary or Dictionary.load()
    compact = loads(wire) if isinstance(wire, str) else wire
    verbose = decode(compact, d)
    _, warnings = validate(compact, d)
    return {"verbose": verbose, "text": render(compact, d, lang), "warnings": warnings}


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
    """Dictionary entries matching a code or a name (in any category)."""
    d = dictionary or Dictionary.load()
    value = str(code_or_name).strip()
    if value.isdigit():
        entry = d.entry(int(value))
        return [entry] if entry else []
    return [d.entry(d.by_name[c][value.upper()]) for c in d.by_name if value.upper() in d.by_name[c]]
