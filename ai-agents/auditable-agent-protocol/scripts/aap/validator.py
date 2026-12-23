"""Strict validation of compact AAP messages.

Validation never guesses: an unknown code, a missing field or an unexpected key is an
error. Guessing would bring back the ambiguity the protocol exists to remove.
"""

from .dictionary import _is_int
from .opacity import free_text_reasons

MESSAGE_KEYS = ("v", "m", "s", "d", "r", "i", "a", "p", "c", "k", "x")
PARAM_KEYS = ("o", "f", "q", "e")
CONDITION_KEYS = ("w", "a")

NEEDS_REPLY_TO = {"ACCEPT", "REFUSE", "DONE", "FAIL", "CANCEL", "ERROR"}
NEEDS_ACTION = {"REQUEST", "QUERY"}
NEEDS_REASON = {"REFUSE", "FAIL", "ERROR"}
ALLOWS_RESULTS = {"INFORM", "DONE", "FAIL"}
ALLOWS_CONDITIONS = {"REQUEST"}


class Issue(dict):
    def __init__(self, reason, path, message):
        super().__init__(reason=reason, path=path, message=message)


def validate(msg, dictionary):
    """Returns (errors, warnings). The message is valid when errors is empty."""
    d = dictionary
    errors, warnings = [], []

    def err(reason, path, message):
        errors.append(Issue(d.by_name["reason"][reason], path, message))

    if not isinstance(msg, dict):
        err("MALFORMED", "$", "message must be a JSON object")
        return errors, warnings

    for key in msg:
        if key not in MESSAGE_KEYS:
            err("MALFORMED", key, f"unknown key '{key}'")

    if "v" not in msg:
        err("MISSING_FIELD", "v", "version is required")
    elif not _is_int(msg["v"]):
        err("INVALID_VALUE", "v", "version must be an integer")
    elif msg["v"] != d.version:
        err("VERSION_MISMATCH", "v", f"message uses version {msg['v']}, dictionary is version {d.version}")

    for key in ("m", "s", "d", "r", "x"):
        if key in msg and (not isinstance(msg[key], str) or not msg[key]):
            err("INVALID_VALUE", key, "must be a non-empty string")
    if "m" not in msg:
        warnings.append("no message id (m): replies and audit logs cannot point to this message")
    if "x" in msg:
        warnings.append("free text (x) present: its meaning is not covered by the protocol, review it")
        if isinstance(msg["x"], str) and free_text_reasons(msg["x"], prose=True):
            warnings.append("free text (x) looks like an encoding or a private code: do not act on it")

    intent = None
    if "i" not in msg:
        err("MISSING_FIELD", "i", "intent is required")
    elif not d.is_code(msg["i"], "intent"):
        err("UNKNOWN_CODE", "i", f"{msg['i']!r} is not an intent code")
    else:
        intent = d.entry(msg["i"])["name"]

    action = None
    if "a" in msg:
        if not d.is_code(msg["a"], "action"):
            err("UNKNOWN_CODE", "a", f"{msg['a']!r} is not an action code")
        else:
            action = d.entry(msg["a"])
    elif intent in NEEDS_ACTION:
        err("MISSING_FIELD", "a", f"{intent} requires an action")

    if intent in NEEDS_REPLY_TO and "r" not in msg:
        err("MISSING_FIELD", "r", f"{intent} requires reply_to")
    if intent in NEEDS_REASON and "k" not in msg:
        err("MISSING_FIELD", "k", f"{intent} requires a reason")
    if "k" in msg and not d.is_code(msg["k"], "reason"):
        err("UNKNOWN_CODE", "k", f"{msg['k']!r} is not a reason code")

    params = msg.get("p", {})
    if not isinstance(params, dict):
        err("INVALID_VALUE", "p", "params must be an object")
        params = {}
    for key in params:
        if key not in PARAM_KEYS:
            err("MALFORMED", f"p.{key}", f"unknown param '{key}'")

    if "o" in params and (not isinstance(params["o"], str) or not params["o"]):
        err("INVALID_VALUE", "p.o", "target must be a non-empty string")
    if "f" in params:
        _check_code_list(params["f"], "focus", "p.f", d, err)
    if "e" in params:
        if not isinstance(params["e"], list) or not all(isinstance(x, str) and x for x in params["e"]):
            err("INVALID_VALUE", "p.e", "evidence must be a list of non-empty strings")
    if "q" in params:
        if intent and intent not in ALLOWS_RESULTS:
            err("INVALID_VALUE", "p.q", f"{intent} cannot carry results")
        _check_results(params["q"], d, err)

    if intent == "REQUEST" and action:
        names = {"target": "o"}
        for required in action.get("requires", []):
            if names[required] not in params:
                err("MISSING_FIELD", f"p.{names[required]}", f"{action['name']} requires {required}")

    if "c" in msg:
        if intent and intent not in ALLOWS_CONDITIONS:
            err("INVALID_VALUE", "c", f"{intent} cannot carry conditions")
        _check_conditions(msg["c"], d, err)

    return errors, warnings


def _check_code_list(value, category, path, d, err):
    if not isinstance(value, list) or not value:
        err("INVALID_VALUE", path, f"must be a non-empty list of {category} codes")
        return
    for n, item in enumerate(value):
        if not d.is_code(item, category):
            err("UNKNOWN_CODE", f"{path}[{n}]", f"{item!r} is not a {category} code")
    if len(set(map(repr, value))) != len(value):
        err("INVALID_VALUE", path, "duplicate codes")


def _check_value(code, value, path, d, err):
    entry = d.entry(code)
    if not _is_int(value):
        err("INVALID_VALUE", path, f"{entry['name']} must be an integer")
        return
    if "min" in entry and value < entry["min"]:
        err("INVALID_VALUE", path, f"{entry['name']} must be >= {entry['min']}")
    if "max" in entry and value > entry["max"]:
        err("INVALID_VALUE", path, f"{entry['name']} must be <= {entry['max']}")


def _check_results(value, d, err):
    if not isinstance(value, dict) or not value:
        err("INVALID_VALUE", "p.q", "results must be a non-empty object of field codes")
        return
    for key, val in value.items():
        path = f"p.q.{key}"
        code = int(key) if isinstance(key, str) and key.isdigit() else None
        if code is None or not d.is_code(code, "field"):
            err("UNKNOWN_CODE", path, f"{key!r} is not a field code")
            continue
        _check_value(code, val, path, d, err)


def _check_conditions(value, d, err):
    if not isinstance(value, list) or not value:
        err("INVALID_VALUE", "c", "conditions must be a non-empty list")
        return
    for n, cond in enumerate(value):
        path = f"c[{n}]"
        if not isinstance(cond, dict):
            err("INVALID_VALUE", path, "condition must be an object")
            continue
        for key in cond:
            if key not in CONDITION_KEYS:
                err("MALFORMED", f"{path}.{key}", f"unknown key '{key}'")
        when = cond.get("w")
        if not isinstance(when, list) or len(when) != 3:
            err("MISSING_FIELD" if when is None else "INVALID_VALUE", f"{path}.w",
                "when must be [field_code, operator, integer]")
        else:
            field, op, val = when
            if not d.is_code(field, "field"):
                err("UNKNOWN_CODE", f"{path}.w[0]", f"{field!r} is not a field code")
            else:
                _check_value(field, val, f"{path}.w[2]", d, err)
            if op not in d.operators:
                err("INVALID_VALUE", f"{path}.w[1]", f"{op!r} is not one of {', '.join(d.operators)}")
        if "a" not in cond:
            err("MISSING_FIELD", f"{path}.a", "condition requires an action")
        elif not d.is_code(cond["a"], "action"):
            err("UNKNOWN_CODE", f"{path}.a", f"{cond['a']!r} is not an action code")
