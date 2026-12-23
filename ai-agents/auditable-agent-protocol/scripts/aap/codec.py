"""Converts between the verbose form (names, for people and older agents) and the compact
wire form (codes, for transmission). Both directions are exact: decode(encode(x)) == x.
"""

import json

from .dictionary import Dictionary
from .validator import CONDITION_KEYS, MESSAGE_KEYS, PARAM_KEYS, validate

MESSAGE_NAMES = {
    "v": "version", "m": "id", "s": "from", "d": "to", "r": "reply_to", "i": "intent",
    "a": "action", "p": "params", "c": "conditions", "k": "reason", "x": "note",
}
PARAM_NAMES = {"o": "target", "f": "focus", "q": "results", "e": "evidence"}
CONDITION_NAMES = {"w": "when", "a": "do"}

_MESSAGE_KEYS = {v: k for k, v in MESSAGE_NAMES.items()}
_PARAM_KEYS = {v: k for k, v in PARAM_NAMES.items()}
_CONDITION_KEYS = {v: k for k, v in CONDITION_NAMES.items()}


class ProtocolError(ValueError):
    def __init__(self, errors, warnings=()):
        self.errors = list(errors)
        self.warnings = list(warnings)
        super().__init__("; ".join(f"{e['path']}: {e['message']}" for e in self.errors))


def encode(verbose, dictionary=None):
    """Verbose dict (names or codes) -> validated compact dict."""
    d = dictionary or Dictionary.load()
    if not isinstance(verbose, dict):
        raise ProtocolError([_malformed(d, "$", "message must be a JSON object")])
    errors = []
    compact = {}
    for name, value in verbose.items():
        key = _MESSAGE_KEYS.get(name)
        if key is None:
            errors.append(_malformed(d, name, f"unknown field '{name}'"))
            continue
        if key == "i":
            value = _code(value, "intent", d, name, errors)
        elif key == "a":
            value = _code(value, "action", d, name, errors)
        elif key == "k":
            value = _code(value, "reason", d, name, errors)
        elif key == "p":
            value = _encode_params(value, d, errors)
        elif key == "c":
            value = _encode_conditions(value, d, errors)
        compact[key] = value
    compact.setdefault("v", d.version)
    if errors:
        raise ProtocolError(errors)
    compact = canonical(compact)
    errs, warns = validate(compact, d)
    if errs:
        raise ProtocolError(errs, warns)
    return compact


def decode(compact, dictionary=None):
    """Compact dict -> verbose dict with names. Raises ProtocolError if invalid."""
    d = dictionary or Dictionary.load()
    errs, warns = validate(compact, d)
    if errs:
        raise ProtocolError(errs, warns)
    verbose = {}
    for key in MESSAGE_KEYS:
        if key not in compact:
            continue
        value = compact[key]
        if key in ("i", "a", "k"):
            value = d.name(value)
        elif key == "p":
            value = _decode_params(value, d)
        elif key == "c":
            value = [{"when": [d.name(c["w"][0]), c["w"][1], c["w"][2]], "do": d.name(c["a"])} for c in value]
        verbose[MESSAGE_NAMES[key]] = value
    return verbose


def canonical(compact):
    """Fixed key order so the same message always serializes to the same bytes."""
    out = {k: compact[k] for k in MESSAGE_KEYS if k in compact}
    out.update({k: v for k, v in compact.items() if k not in out})
    if isinstance(out.get("p"), dict):
        p = out["p"]
        params = {k: p[k] for k in PARAM_KEYS if k in p}
        params.update({k: v for k, v in p.items() if k not in params})
        if isinstance(params.get("q"), dict):
            params["q"] = dict(sorted(params["q"].items(), key=lambda kv: (len(str(kv[0])), str(kv[0]))))
        out["p"] = params
    if isinstance(out.get("c"), list):
        out["c"] = [{k: c[k] for k in CONDITION_KEYS if k in c} if isinstance(c, dict) else c for c in out["c"]]
    return out


def dumps(compact):
    return json.dumps(canonical(compact), ensure_ascii=False, separators=(",", ":"))


class DuplicateKeyError(ValueError):
    """A JSON object repeats a key. Parsers keep only one of the values, so the raw text and
    the parsed message would say different things."""


def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise DuplicateKeyError(f"duplicate key '{key}'")
        seen[key] = value
    return seen


def strict_json(text):
    """json.loads that rejects duplicate keys at any depth (raises DuplicateKeyError)."""
    return json.loads(text, object_pairs_hook=_no_duplicates)


def loads(text):
    """Parses wire text. Raises ProtocolError with MALFORMED if it is not JSON or repeats a key."""
    try:
        return strict_json(text)
    except DuplicateKeyError as exc:
        d = Dictionary.load()
        raise ProtocolError([_malformed(d, "$", str(exc))]) from None
    except (TypeError, ValueError) as exc:
        d = Dictionary.load()
        raise ProtocolError([_malformed(d, "$", f"not valid JSON: {exc}")]) from None


def _code(value, category, d, path, errors):
    code = d.to_code(value, category)
    if code is None:
        errors.append({"reason": d.by_name["reason"]["UNKNOWN_CODE"], "path": path,
                       "message": f"{value!r} is not a known {category}"})
    return code


def _encode_params(params, d, errors):
    if not isinstance(params, dict):
        return params
    out = {}
    for name, value in params.items():
        key = _PARAM_KEYS.get(name)
        if key is None:
            errors.append(_malformed(d, f"params.{name}", f"unknown param '{name}'"))
            continue
        if key == "f" and isinstance(value, list):
            value = [_code(v, "focus", d, f"params.focus[{n}]", errors) for n, v in enumerate(value)]
        elif key == "q" and isinstance(value, dict):
            value = {str(_code(k, "field", d, f"params.results.{k}", errors)): v for k, v in value.items()}
        out[key] = value
    return out


def _encode_conditions(conditions, d, errors):
    if not isinstance(conditions, list):
        return conditions
    out = []
    for n, cond in enumerate(conditions):
        if not isinstance(cond, dict):
            out.append(cond)
            continue
        item = {}
        for name, value in cond.items():
            key = _CONDITION_KEYS.get(name)
            if key is None:
                errors.append(_malformed(d, f"conditions[{n}].{name}", f"unknown key '{name}'"))
                continue
            if key == "w" and isinstance(value, list) and len(value) == 3:
                value = [_code(value[0], "field", d, f"conditions[{n}].when[0]", errors), value[1], value[2]]
            elif key == "a":
                value = _code(value, "action", d, f"conditions[{n}].do", errors)
            item[key] = value
        out.append(item)
    return out


def _decode_params(params, d):
    out = {}
    for key in PARAM_KEYS:
        if key not in params:
            continue
        value = params[key]
        if key == "f":
            value = [d.name(v) for v in value]
        elif key == "q":
            value = {d.name(int(k)): v for k, v in value.items()}
        out[PARAM_NAMES[key]] = value
    return out


def _malformed(d, path, message):
    return {"reason": d.by_name["reason"]["MALFORMED"], "path": path, "message": message}
