"""Converts between the verbose form (names, for people and older agents) and the compact
wire form (codes, for transmission). Both directions are exact: decode(encode(x)) == x.
"""

import json
import re
import unicodedata

from .dictionary import JSON_FORM_VERSION, Dictionary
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
    compact.setdefault("v", JSON_FORM_VERSION)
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


# --------------------------------------------------------------------------------------
# AAP/2: the text form. One header line of dictionary words and key=value pairs, then an
# optional blank line and a content block of prose.
#
#   AAP/2 REQ REVIEW id=m1 target="auth.py" focus=SECURITY if=SEVERITY>=3:STOP_DEPLOY
#
# Upper-case words must be in the dictionary. Lower-case keys are the grammar below. Free
# values (paths, methods, formats, evidence) are always quoted; ids are bare.
# --------------------------------------------------------------------------------------

TEXT_VERSION = 2
TEXT_PREFIX = f"AAP/{TEXT_VERSION}"
ID_VALUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,63}$")
INT_VALUE = re.compile(r"^-?[0-9]{1,12}$")
UPPER_WORD = re.compile(r"^[A-Z][A-Z0-9_]*$")
CONDITION = re.compile(r"^([A-Z][A-Z0-9_]*)(>=|<=|==|!=|>|<)(-?[0-9]{1,12}):([A-Z][A-Z0-9_]*)$")
# The same shapes with any Unicode digit: they only tell a number written in another
# writing system ("৪০" reads 80 to a person and is 40) from a value that is not a number.
ANY_DIGITS_INT = re.compile(r"^-?\d{1,12}$")
ANY_DIGITS_CONDITION = re.compile(r"^([A-Z][A-Z0-9_]*)(>=|<=|==|!=|>|<)(-?\d{1,12}):([A-Z][A-Z0-9_]*)$")
MAX_VALUE = 512
MAX_CONTENT = 2000

ID_KEYS = {"id": "id", "from": "from", "to": "to", "re": "reply_to"}
QUOTED_PARAMS = {"target": "target", "method": "method", "out": "out", "format": "format"}
REPEATABLE = {"ev", "if"}
LIST_PARAMS = ("out", "format")  # a list of quoted values: out="a.md","b.drawio"
MAX_OUT = 16
PARAM_ORDER = ("target", "method", "out", "format", "focus", "results", "evidence")
TEXT_KEYS = ("version", "id", "from", "to", "reply_to", "intent", "action", "params",
             "conditions", "reason", "content")


def bad_characters(text, allow_newline=False):
    """Characters a person could not see or would misread: control, format (zero-width,
    bidi overrides), private-use, surrogate, and separators other than the plain space."""
    found = []
    for ch in text:
        if ch == " " or (allow_newline and ch == "\n"):
            continue
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Cf", "Co", "Cs", "Cn", "Zl", "Zp", "Zs"):
            found.append(f"U+{ord(ch):04X}")
    return found


def foreign_digits(text):
    """Code points of digits other than 0-9 in text, such as Bengali "৪" (U+09EA)."""
    return sorted({f"U+{ord(ch):04X}" for ch in text if ch.isdigit() and not "0" <= ch <= "9"})


def is_ascii_number(text):
    """True when text is a non-negative integer written only with the digits 0-9."""
    return isinstance(text, str) and bool(text) and all("0" <= ch <= "9" for ch in text)


def _foreign_digits_message(key, value):
    return (f"{key} uses digits from another writing system ({', '.join(foreign_digits(value))}): "
            "a person can read them as another number; write numbers with the digits 0-9")


def _issue(d, reason, path, message):
    return {"reason": d.by_name["reason"][reason], "path": path, "message": message}


def _read_quoted(line, i, key, d, errors):
    """Reads a quoted value whose opening quote is just before i -> (value, next i, closed)."""
    buf, n = [], len(line)
    while i < n:
        ch = line[i]
        if ch == "\\":
            if i + 1 < n and line[i + 1] in '"\\':
                buf.append(line[i + 1])
                i += 2
                continue
            errors.append(_issue(d, "MALFORMED", key, 'only \\" and \\\\ are escapes'))
            i += 1
            continue
        if ch == '"':
            return "".join(buf), i + 1, True
        buf.append(ch)
        i += 1
    errors.append(_issue(d, "MALFORMED", key, "quoted value is not closed"))
    return "".join(buf), i, False


def _split_header(line, d, errors):
    """Header line -> list of (key or None, value, quoted). Lexical errors go to errors."""
    tokens, i, n = [], 0, len(line)
    while i < n:
        if line[i] == " ":
            errors.append(_issue(d, "MALFORMED", f"col {i}", "words are separated by exactly one space"))
            i += 1
            continue
        start = i
        while i < n and line[i] not in " =":
            i += 1
        if i < n and line[i] == "=":
            key = line[start:i]
            i += 1
            if i < n and line[i] == '"':
                i += 1
                buf, closed = [], False
                while i < n:
                    ch = line[i]
                    if ch == "\\":
                        if i + 1 < n and line[i + 1] in '"\\':
                            buf.append(line[i + 1])
                            i += 2
                            continue
                        errors.append(_issue(d, "MALFORMED", key, 'only \\" and \\\\ are escapes'))
                        i += 1
                        continue
                    if ch == '"':
                        closed = True
                        i += 1
                        break
                    buf.append(ch)
                    i += 1
                if not closed:
                    errors.append(_issue(d, "MALFORMED", key, "quoted value is not closed"))
                values = ["".join(buf)]
                while closed and i + 1 < n and line[i] == "," and line[i + 1] == '"':
                    value, i, closed = _read_quoted(line, i + 2, key, d, errors)
                    values.append(value)
                tokens.append((key, values[0] if len(values) == 1 else values, True))
            else:
                vstart = i
                while i < n and line[i] != " ":
                    i += 1
                tokens.append((key, line[vstart:i], False))
        else:
            tokens.append((None, line[start:i], False))
        if i < n:
            if line[i] != " ":
                errors.append(_issue(d, "MALFORMED", f"col {i}", "expected a space after a value"))
                while i < n and line[i] != " ":
                    i += 1
            if i < n:
                i += 1
                if i == n:
                    errors.append(_issue(d, "MALFORMED", f"col {i}", "trailing space"))
    return tokens


def parse_text(text, dictionary=None):
    """AAP/2 text -> verbose dict with dictionary names. Raises ProtocolError on any
    lexical error or unknown word; semantic rules are checked by validate_text."""
    d = dictionary or Dictionary.load()
    errors = []
    if not isinstance(text, str):
        raise ProtocolError([_issue(d, "MALFORMED", "$", "an AAP/2 message is text")])
    header, sep, rest = text.partition("\n")
    content = None
    if sep and rest.strip("\n"):
        if not rest.startswith("\n"):
            errors.append(_issue(d, "MALFORMED", "content", "a blank line must separate the header from content"))
        content = rest[1:].rstrip("\n")
        if content.startswith("\n"):
            errors.append(_issue(d, "MALFORMED", "content", "exactly one blank line separates header and content"))
    tokens = _split_header(header, d, errors)
    if not tokens or tokens[0] != (None, TEXT_PREFIX, False):
        found = tokens[0][1] if tokens else ""
        reason = "VERSION_MISMATCH" if found.startswith("AAP/") else "MALFORMED"
        raise ProtocolError([_issue(d, reason, "$", f"message must start with {TEXT_PREFIX}, found {found!r}")])

    verbose = {"version": TEXT_VERSION}
    words = []
    pos = 1
    while pos < len(tokens) and tokens[pos][0] is None:
        words.append(tokens[pos][1])
        pos += 1
    if not words:
        errors.append(_issue(d, "MISSING_FIELD", "intent", "the intent word follows AAP/2"))
    elif len(words) > 2:
        errors.append(_issue(d, "MALFORMED", "header", "only an intent and an action come before key=value pairs"))
    if words:
        code = d.from_word(words[0], "intent")
        if code is None:
            errors.append(_issue(d, "UNKNOWN_CODE", "intent", f"{words[0]!r} is not an intent word"))
        else:
            verbose["intent"] = d.entry(code)["name"]
    if len(words) >= 2:
        code = d.from_word(words[1], "action")
        if code is None:
            errors.append(_issue(d, "UNKNOWN_CODE", "action", f"{words[1]!r} is not an action word"))
        else:
            verbose["action"] = d.entry(code)["name"]

    params, conditions, seen = {}, [], set()
    for key, value, quoted in tokens[pos:]:
        if key is None:
            errors.append(_issue(d, "MALFORMED", value, "a bare word after key=value pairs"))
            continue
        if key in seen and key not in REPEATABLE:
            errors.append(_issue(d, "MALFORMED", key, f"duplicate key '{key}'"))
            continue
        seen.add(key)
        if key in ID_KEYS:
            if quoted or not ID_VALUE.match(value):
                errors.append(_issue(d, "INVALID_VALUE", key, "ids are bare: letters, digits, . _ : - (max 64)"))
            else:
                verbose[ID_KEYS[key]] = value
        elif isinstance(value, list) and key not in LIST_PARAMS:
            errors.append(_issue(d, "MALFORMED", key, f"{key} takes one quoted value; only "
                                 + " and ".join(f"{k}=" for k in LIST_PARAMS) + " take a list"))
        elif key in QUOTED_PARAMS or key == "ev":
            if not quoted:
                errors.append(_issue(d, "MALFORMED", key, f"{key} takes a quoted value"))
            elif key == "ev":
                params.setdefault("evidence", []).append(value)
            else:
                params[QUOTED_PARAMS[key]] = value
        elif key == "focus":
            names = []
            for word in value.split(",") if value else [""]:
                code = d.from_word(word, "focus")
                if code is None:
                    errors.append(_issue(d, "UNKNOWN_CODE", "focus", f"{word!r} is not a focus word"))
                else:
                    names.append(d.entry(code)["name"])
            params["focus"] = names
        elif key == "if":
            m = CONDITION.match(value)
            if not m:
                if ANY_DIGITS_CONDITION.match(value):
                    errors.append(_issue(d, "INVALID_VALUE", "if", _foreign_digits_message("if", value)))
                else:
                    errors.append(_issue(d, "INVALID_VALUE", "if", "condition is FIELD<op>integer:ACTION"))
                continue
            field, op, number, action = m.groups()
            fcode, acode = d.from_word(field, "field"), d.from_word(action, "action")
            if fcode is None:
                errors.append(_issue(d, "UNKNOWN_CODE", "if", f"{field!r} is not a field word"))
            if acode is None:
                errors.append(_issue(d, "UNKNOWN_CODE", "if", f"{action!r} is not an action word"))
            if fcode is not None and acode is not None:
                conditions.append({"when": [d.entry(fcode)["name"], op, int(number)], "do": d.entry(acode)["name"]})
        elif key == "reason":
            code = d.from_word(value, "reason")
            if quoted or code is None:
                errors.append(_issue(d, "UNKNOWN_CODE", "reason", f"{value!r} is not a reason word"))
            else:
                verbose["reason"] = d.entry(code)["name"]
        elif UPPER_WORD.match(key):
            code = d.from_word(key, "field")
            if code is None:
                errors.append(_issue(d, "UNKNOWN_CODE", key, f"{key!r} is not a field word"))
            elif not quoted and not INT_VALUE.match(value) and ANY_DIGITS_INT.match(value):
                errors.append(_issue(d, "INVALID_VALUE", key, _foreign_digits_message(key, value)))
            elif quoted or not INT_VALUE.match(value):
                errors.append(_issue(d, "INVALID_VALUE", key, f"{key} takes an integer"))
            else:
                params.setdefault("results", {})[d.entry(code)["name"]] = int(value)
        else:
            errors.append(_issue(d, "MALFORMED", key, f"unknown key '{key}'"))
    if params:
        verbose["params"] = params
    if conditions:
        verbose["conditions"] = conditions
    if content is not None:
        verbose["content"] = content
    if errors:
        raise ProtocolError(errors)
    return {k: verbose[k] for k in TEXT_KEYS if k in verbose}


def _quote(value):
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def format_text(verbose, dictionary=None):
    """Canonical AAP/2 text of a valid verbose message (names). One message, one text."""
    d = dictionary or Dictionary.load()
    parts = [TEXT_PREFIX, d.word(d.by_name["intent"][verbose["intent"]])]
    if "action" in verbose:
        parts.append(d.word(d.by_name["action"][verbose["action"]]))
    for key, name in ID_KEYS.items():
        if name in verbose:
            parts.append(f"{key}={verbose[name]}")
    p = verbose.get("params", {})
    for key in ("target", "method", "out", "format"):
        if key in p:
            values = p[key] if isinstance(p[key], list) else [p[key]]
            parts.append(f"{key}=" + ",".join(_quote(v) for v in values))
    if "focus" in p:
        parts.append("focus=" + ",".join(d.word(d.by_name["focus"][n]) for n in p["focus"]))
    for name, value in sorted(p.get("results", {}).items(), key=lambda kv: d.by_name["field"][kv[0]]):
        parts.append(f"{d.word(d.by_name['field'][name])}={value}")
    for item in p.get("evidence", []):
        parts.append(f"ev={_quote(item)}")
    for cond in verbose.get("conditions", []):
        field, op, number = cond["when"]
        parts.append(f"if={d.word(d.by_name['field'][field])}{op}{number}:{d.word(d.by_name['action'][cond['do']])}")
    if "reason" in verbose:
        parts.append(f"reason={d.word(d.by_name['reason'][verbose['reason']])}")
    text = " ".join(parts)
    if verbose.get("content"):
        text += "\n\n" + verbose["content"]
    return text


def normalize_text_verbose(verbose, dictionary=None):
    """Verbose input (names, words or codes; `note` accepted as `content`) -> canonical
    verbose with names. Unknown entries are left as given for the validator to report."""
    d = dictionary or Dictionary.load()
    out = {}
    for key, value in verbose.items():
        if key == "note":
            key = "content"
        if key in ("intent", "action", "reason"):
            code = d.to_code(value, key)
            value = d.entry(code)["name"] if code is not None else value
        elif key == "params" and isinstance(value, dict):
            value = dict(value)
            if isinstance(value.get("focus"), list):
                value["focus"] = [d.entry(c)["name"] if (c := d.to_code(f, "focus")) is not None else f
                                  for f in value["focus"]]
            if isinstance(value.get("results"), dict):
                value["results"] = {(d.entry(c)["name"] if (c := d.to_code(k, "field")) is not None else k): v
                                    for k, v in value["results"].items()}
            for key_ in LIST_PARAMS:
                if isinstance(value.get(key_), list) and len(value[key_]) == 1:
                    value[key_] = value[key_][0]
            value = {k: value[k] for k in PARAM_ORDER if k in value} | {k: v for k, v in value.items() if k not in PARAM_ORDER}
        elif key == "conditions" and isinstance(value, list):
            conds = []
            for cond in value:
                if isinstance(cond, dict) and isinstance(cond.get("when"), list) and len(cond["when"]) == 3:
                    f = d.to_code(cond["when"][0], "field")
                    a = d.to_code(cond.get("do"), "action")
                    cond = dict(cond, when=[d.entry(f)["name"] if f is not None else cond["when"][0],
                                            cond["when"][1], cond["when"][2]],
                                do=d.entry(a)["name"] if a is not None else cond.get("do"))
                conds.append(cond)
            value = conds
        out[key] = value
    out["version"] = TEXT_VERSION
    return {k: out[k] for k in TEXT_KEYS if k in out} | {k: v for k, v in out.items() if k not in TEXT_KEYS}


def encode_text(verbose, dictionary=None):
    """Verbose dict -> validated canonical AAP/2 text. Raises ProtocolError."""
    from .validator import validate_text
    d = dictionary or Dictionary.load()
    if not isinstance(verbose, dict):
        raise ProtocolError([_malformed(d, "$", "message must be a JSON object")])
    canonical_verbose = normalize_text_verbose(verbose, d)
    errors, warnings = validate_text(canonical_verbose, d)
    if errors:
        raise ProtocolError(errors, warnings)
    text = format_text(canonical_verbose, d)
    if parse_text(text, d) != canonical_verbose:  # guard: the text must say exactly the verbose
        raise ProtocolError([_malformed(d, "$", "text form does not round-trip")])
    return text
