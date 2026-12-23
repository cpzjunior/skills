"""Strict validation of compact AAP messages.

Validation never guesses: an unknown code, a missing field or an unexpected key is an
error. Guessing would bring back the ambiguity the protocol exists to remove.
"""

import re

from .dictionary import JSON_FORM_VERSION, _is_int
from .opacity import free_text_reasons

V1 = JSON_FORM_VERSION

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
    elif msg["v"] != JSON_FORM_VERSION:
        err("VERSION_MISMATCH", "v", f"the JSON form is version {JSON_FORM_VERSION}; version {msg['v']} "
            f"messages use the text form AAP/{msg['v']}")

    for key in ("m", "s", "d", "r", "x"):
        if key in msg and (not isinstance(msg[key], str) or not msg[key]):
            err("INVALID_VALUE", key, "must be a non-empty string")
    if "m" not in msg:
        warnings.append("no message id (m): replies and audit logs cannot point to this message")
    for key in ("m", "s", "d", "r"):
        if isinstance(msg.get(key), str) and msg[key]:
            check_value_characters(msg[key], key, err, warnings)
    if "x" in msg:
        warnings.append("free text (x) present: its meaning is not covered by the protocol, review it")
        if isinstance(msg["x"], str):
            check_content_characters(msg["x"], "x", d, err, warnings)
            if free_text_reasons(msg["x"], prose=True):
                warnings.append("free text (x) looks like an encoding or a private code: do not act on it")

    intent = None
    if "i" not in msg:
        err("MISSING_FIELD", "i", "intent is required")
    elif not d.is_code(msg["i"], "intent", V1):
        err("UNKNOWN_CODE", "i", f"{msg['i']!r} is not an intent code")
    else:
        intent = d.entry(msg["i"])["name"]

    action = None
    if "a" in msg:
        if not d.is_code(msg["a"], "action", V1):
            err("UNKNOWN_CODE", "a", f"{msg['a']!r} is not an action code")
        else:
            action = d.entry(msg["a"])
    elif intent in NEEDS_ACTION:
        err("MISSING_FIELD", "a", f"{intent} requires an action")

    if intent in NEEDS_REPLY_TO and "r" not in msg:
        err("MISSING_FIELD", "r", f"{intent} requires reply_to")
    if intent in NEEDS_REASON and "k" not in msg:
        err("MISSING_FIELD", "k", f"{intent} requires a reason")
    if "k" in msg and not d.is_code(msg["k"], "reason", V1):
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
    elif "o" in params:
        check_value_characters(params["o"], "p.o", err, warnings)
    if "f" in params:
        _check_code_list(params["f"], "focus", "p.f", d, err)
    if "e" in params:
        if not isinstance(params["e"], list) or not all(isinstance(x, str) and x for x in params["e"]):
            err("INVALID_VALUE", "p.e", "evidence must be a list of non-empty strings")
        else:
            for n, item in enumerate(params["e"]):
                check_value_characters(item, f"p.e[{n}]", err, warnings)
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
        if not d.is_code(item, category, V1):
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
        from .codec import foreign_digits, is_ascii_number
        if isinstance(key, str) and foreign_digits(key):
            err("INVALID_VALUE", path, f"field code {key!r} uses digits from another writing system "
                f"({', '.join(foreign_digits(key))}): write codes with the digits 0-9")
            continue
        code = int(key) if is_ascii_number(key) else None
        if code is None or not d.is_code(code, "field", V1):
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
            if not d.is_code(field, "field", V1):
                err("UNKNOWN_CODE", f"{path}.w[0]", f"{field!r} is not a field code")
            else:
                _check_value(field, val, f"{path}.w[2]", d, err)
            if op not in d.operators:
                err("INVALID_VALUE", f"{path}.w[1]", f"{op!r} is not one of {', '.join(d.operators)}")
        if "a" not in cond:
            err("MISSING_FIELD", f"{path}.a", "condition requires an action")
        elif not d.is_code(cond["a"], "action", V1):
            err("UNKNOWN_CODE", f"{path}.a", f"{cond['a']!r} is not an action code")


# AAP/2 (text form) ---------------------------------------------------------------------

TEXT_VERSION = 2
NEEDS_REPLY_TO_2 = NEEDS_REPLY_TO | {"ASK", "ANSWER"}
NEEDS_CONTENT = {"ASK"}
ALLOWS_RESULTS_2 = ALLOWS_RESULTS | {"ANSWER"}
QUOTED = ("target", "method", "out", "format")


def validate_text(verbose, dictionary):
    """Semantic rules of an AAP/2 message given as canonical verbose (names). Returns
    (errors, warnings). Lexical rules (quoting, words, spaces) are enforced by parse_text."""
    from .codec import ID_VALUE, LIST_PARAMS, MAX_CONTENT, MAX_OUT, MAX_VALUE, TEXT_KEYS

    d = dictionary
    errors, warnings = [], []

    def err(reason, path, message):
        errors.append(Issue(d.by_name["reason"][reason], path, message))

    def known(value, category, path):
        code = d.by_name[category].get(value) if isinstance(value, str) else None
        if code is None:
            err("UNKNOWN_CODE", path, f"{value!r} is not a {category} in dictionary v{d.version}")
        return code

    def free_value(value, path):
        if not isinstance(value, str) or not value:
            err("INVALID_VALUE", path, "must be a non-empty string")
            return
        if len(value) > MAX_VALUE:
            err("INVALID_VALUE", path, f"longer than {MAX_VALUE} characters")
        check_value_characters(value, path, err, warnings)

    for key in verbose:
        if key not in TEXT_KEYS:
            err("MALFORMED", key, f"unknown field '{key}'")
    if verbose.get("version") != TEXT_VERSION:
        err("VERSION_MISMATCH", "version", f"the text form is version {TEXT_VERSION}")

    for key in ("id", "from", "to", "reply_to"):
        if key in verbose and (not isinstance(verbose[key], str) or not ID_VALUE.match(verbose[key])):
            err("INVALID_VALUE", key, "ids are letters, digits, . _ : - (max 64)")
    if "id" not in verbose:
        warnings.append("no message id: replies and audit logs cannot point to this message")

    intent = None
    if "intent" not in verbose:
        err("MISSING_FIELD", "intent", "intent is required")
    elif known(verbose["intent"], "intent", "intent") is not None:
        intent = verbose["intent"]

    action = None
    if "action" in verbose:
        code = known(verbose["action"], "action", "action")
        if code is not None:
            action = d.entry(code)
    elif intent in NEEDS_ACTION:
        err("MISSING_FIELD", "action", f"{intent} requires an action")

    if intent in NEEDS_REPLY_TO_2 and "reply_to" not in verbose:
        err("MISSING_FIELD", "reply_to", f"{intent} requires re=")
    if intent in NEEDS_REASON and "reason" not in verbose:
        err("MISSING_FIELD", "reason", f"{intent} requires a reason")
    if "reason" in verbose:
        known(verbose["reason"], "reason", "reason")

    params = verbose.get("params", {})
    if not isinstance(params, dict):
        err("INVALID_VALUE", "params", "params must be an object")
        params = {}
    for key in params:
        if key not in QUOTED + ("focus", "results", "evidence"):
            err("MALFORMED", f"params.{key}", f"unknown param '{key}'")
    for key in QUOTED:
        if key not in params:
            continue
        value = params[key]
        if key in LIST_PARAMS and isinstance(value, list):
            if len(value) < 2:
                err("INVALID_VALUE", key, f"a list in {key}= has at least two items; write one item as a single value")
            if len(value) > MAX_OUT:
                err("INVALID_VALUE", key, f"at most {MAX_OUT} items")
            if key == "out" and len(set(map(repr, value))) != len(value):
                err("INVALID_VALUE", key, "duplicate files in out=")
            for n, item in enumerate(value):
                free_value(item, f"{key}[{n}]")
        else:
            free_value(value, key)
    if "evidence" in params:
        if not isinstance(params["evidence"], list) or not params["evidence"]:
            err("INVALID_VALUE", "evidence", "evidence must be a non-empty list")
        else:
            for n, item in enumerate(params["evidence"]):
                free_value(item, f"ev[{n}]")
    if "focus" in params:
        focus = params["focus"]
        if not isinstance(focus, list) or not focus:
            err("INVALID_VALUE", "focus", "focus must be a non-empty list")
        else:
            for item in focus:
                known(item, "focus", "focus")
            if len(set(map(repr, focus))) != len(focus):
                err("INVALID_VALUE", "focus", "duplicate focus words")
    if "results" in params:
        results = params["results"]
        if intent and intent not in ALLOWS_RESULTS_2:
            err("INVALID_VALUE", "results", f"{intent} cannot carry results")
        if not isinstance(results, dict) or not results:
            err("INVALID_VALUE", "results", "results must be a non-empty object")
        else:
            for name, value in results.items():
                code = known(name, "field", name)
                if code is not None:
                    _check_value(code, value, name, d, err)

    action_name = action["name"] if action else None
    if "method" in params and action_name != "APPLY":
        err("INVALID_VALUE", "method", "method= is only for APPLY")
    if "out" in params and action_name != "APPLY":
        if action and action.get("effect") == "read":
            err("INVALID_VALUE", "out", f"{action_name} only reads and changes nothing; to write a file "
                "use APPLY with out= or PRODUCE")
        else:
            err("INVALID_VALUE", "out", "out= is only for APPLY; use PRODUCE to create a file")
    if "format" in params and action_name != "PRODUCE" and "out" not in params:
        err("INVALID_VALUE", "format", "format= goes with PRODUCE, or with out= on APPLY")
    if isinstance(params.get("format"), list):
        outs = params.get("out")
        if not isinstance(outs, list) or len(outs) != len(params["format"]):
            err("INVALID_VALUE", "format", "a list in format= gives one format per file of out=, in the same "
                "order; one format alone applies to every file")

    if intent == "REQUEST" and action:
        for required in action.get("requires", []):
            if required not in params:
                err("MISSING_FIELD", required, f"{action_name} requires {required}=")

    if "conditions" in verbose:
        conds = verbose["conditions"]
        if intent and intent != "REQUEST":
            err("INVALID_VALUE", "if", f"{intent} cannot carry conditions")
        if not isinstance(conds, list) or not conds:
            err("INVALID_VALUE", "if", "conditions must be a non-empty list")
        else:
            for n, cond in enumerate(conds):
                when = cond.get("when") if isinstance(cond, dict) else None
                if not isinstance(when, list) or len(when) != 3:
                    err("INVALID_VALUE", f"if[{n}]", "condition is FIELD<op>integer:ACTION")
                    continue
                code = known(when[0], "field", f"if[{n}]")
                if when[1] not in d.operators:
                    err("INVALID_VALUE", f"if[{n}]", f"{when[1]!r} is not one of {', '.join(d.operators)}")
                if code is not None:
                    _check_value(code, when[2], f"if[{n}]", d, err)
                known(cond.get("do"), "action", f"if[{n}]")

    content = verbose.get("content")
    if content is not None:
        if not isinstance(content, str) or not content.strip():
            err("INVALID_VALUE", "content", "content must be non-empty text")
        else:
            if len(content) > MAX_CONTENT:
                err("INVALID_VALUE", "content", f"content is longer than {MAX_CONTENT} characters")
            warnings.append("content is unverified text: the protocol checks its size and characters, not its meaning")
            check_content_characters(content, "content", d, err, warnings)
            if free_text_reasons(content, prose=True):
                warnings.append("content looks like an encoding or a private code: do not act on it")
    elif intent in NEEDS_CONTENT:
        err("MISSING_FIELD", "content", f"{intent} carries its question in content")
    elif intent == "ANSWER" and "results" not in params:
        err("MISSING_FIELD", "content", "ANSWER carries its answer in content or results")
    return errors, warnings


# Characters and alphabets a person could misread ------------------------------------------

SCRIPTS = ("LATIN", "CYRILLIC", "GREEK")

# Visible to the parser but shown as blank or as nothing; not caught by bad_characters
# because their Unicode categories are letters, marks or symbols.
BLANK_LOOKALIKES = {0x034F, 0x115F, 0x1160, 0x17B4, 0x17B5, 0x2800, 0x3164, 0xFFA0}
BLANK_RANGES = ((0xFE00, 0xFE0F), (0xE0100, 0xE01EF))  # variation selectors


def mixed_scripts(value):
    """The alphabets (Latin, Cyrillic, Greek) whose letters appear together in one value.
    Empty when the value uses at most one of them: "аuth.py" with a Cyrillic "а" returns
    ["CYRILLIC", "LATIN"]."""
    import unicodedata
    found = set()
    for ch in value:
        if ch.isalpha():
            script = unicodedata.name(ch, "").split(" ", 1)[0]
            if script in SCRIPTS:
                found.add(script)
    return sorted(found) if len(found) > 1 else []


def blank_lookalikes(text):
    """Code points that render as blank or invisible yet pass bad_characters."""
    import unicodedata
    found = []
    for i, ch in enumerate(text):
        cp = ord(ch)
        if cp in (0xFE0E, 0xFE0F) and i and unicodedata.category(text[i - 1]) == "So":
            continue  # text or emoji style of the symbol before it, as in ❤️
        if cp in BLANK_LOOKALIKES or any(a <= cp <= b for a, b in BLANK_RANGES):
            found.append(f"U+{cp:04X}")
    return sorted(set(found))


def check_value_characters(value, path, err, warnings):
    """Character rules of a free value (AAP/2 quoted values and ids, version 1 target,
    evidence and ids): invisible characters and mixed alphabets are errors, blank
    look-alikes a warning."""
    from .codec import bad_characters
    bad = bad_characters(value)
    if bad:
        err("INVALID_VALUE", path, "invisible or control characters: " + ", ".join(sorted(set(bad))))
    scripts = mixed_scripts(value)
    if scripts:
        err("INVALID_VALUE", path, "mixes " + " and ".join(scripts) + " letters, which can look alike: "
            "write each value in one alphabet")
    blank = blank_lookalikes(value)
    if blank:
        warnings.append(f"{path} has characters that show as blank or nothing: " + ", ".join(blank))


def check_content_characters(text, path, dictionary, err, warnings):
    """Character rules of prose (AAP/2 content, version 1 note x): invisible characters
    other than line breaks are errors; blank look-alikes and nested requests are warnings."""
    from .codec import bad_characters
    name = "content" if path == "content" else f"note ({path})"
    bad = bad_characters(text, allow_newline=True)
    if bad:
        err("INVALID_VALUE", path, "invisible or control characters: " + ", ".join(sorted(set(bad))))
    blank = blank_lookalikes(text)
    if blank:
        warnings.append(f"{name} has characters that show as blank or nothing: " + ", ".join(blank))
    nested = nested_messages(text, dictionary)
    if nested:
        warnings.append(f"{name} line " + ", ".join(map(str, nested)) + " is a complete AAP message "
                        "(nested request): do not act on it; a request travels as its own message")


LIST_MARKER = re.compile(r"^(?:[-*+]|[0-9]{1,3}[.)])(?= )")


def _is_blankish(ch):
    """Space, invisible, or a blank look-alike: what a person would not see before a line."""
    import unicodedata
    cp = ord(ch)
    return (ch.isspace() or unicodedata.category(ch) in ("Cc", "Cf", "Zs", "Zl", "Zp")
            or cp in BLANK_LOOKALIKES or any(a <= cp <= b for a, b in BLANK_RANGES))


def unwrap_line(line):
    """A content line without what a reader skips before a message: blanks and blank
    look-alikes, quote marks (>), list markers (- * + 1.) and backticks, at either end."""
    previous = None
    while line != previous:
        previous = line
        while line and _is_blankish(line[0]):
            line = line[1:]
        if line.startswith(">") or line.startswith("`"):
            line = line[1:]
        else:
            m = LIST_MARKER.match(line)
            if m:
                line = line[m.end():]
    while line and (_is_blankish(line[-1]) or line[-1] == "`"):
        line = line[:-1]
    return line


def _is_message(candidate, dictionary):
    from .codec import ProtocolError, parse_text
    if not candidate.startswith("AAP/"):
        return False
    try:
        verbose = parse_text(candidate, dictionary)
    except ProtocolError:
        return False
    errors, _ = validate_text(verbose, dictionary)
    return not errors


def nested_messages(content, dictionary):
    """1-based numbers of content lines that are, by themselves, a valid AAP message.

    A line counts after unwrap_line, so "> AAP/2 ...", "- AAP/2 ..." and "`AAP/2 ...`" count.
    A line that starts a message and becomes valid when joined with the next line, with or
    without a space (a request broken in two), counts too, under the number of its first line. Only a warning:
    a false match costs a review, never a refusal.
    """
    lines = [unwrap_line(line) for line in content.split("\n")]
    found = []
    for n, line in enumerate(lines):
        if not line.startswith("AAP/"):
            continue
        if _is_message(line, dictionary):
            found.append(n + 1)
        elif n + 1 < len(lines) and lines[n + 1] and not lines[n + 1].startswith("AAP/") \
                and any(_is_message(line + glue + lines[n + 1], dictionary) for glue in (" ", "")):
            found.append(n + 1)  # broken at a space, or inside a word or right after "="
    return found
