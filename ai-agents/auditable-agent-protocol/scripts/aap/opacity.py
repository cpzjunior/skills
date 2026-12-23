"""Heuristics that flag text which looks like an encoding or an invented code.

They catch the common cases (base64, long hex, symbol-heavy shorthand). They cannot see
meaning hidden inside ordinary prose, and a determined sender can split an encoding into
word-sized pieces. Treat a clean result as "nothing obvious", never as proof.
"""

import math
import re
from collections import Counter

WORD = re.compile(r"[^\W\d_]{2,}")
LONG_RUN = re.compile(r"\S{25,}")
BASE64ISH = re.compile(r"^[A-Za-z0-9+/=_-]{16,}$")
B64_TOKEN = re.compile(r"^[A-Za-z0-9+/]{16,}={0,2}$")
HEX = re.compile(r"^[0-9a-fA-F]{16,}$")
SEPARATORS = re.compile(r"[/\\.:#?&=,;()\[\]{}'\"<>|@_+-]+")
EDGE_PUNCT = "()[]{}<>'\",;:.!?"
HASH_LENGTHS = (40, 64)  # git SHA-1 and SHA-256 digests are legitimate references


def entropy(text):
    if not text:
        return 0.0
    counts = Counter(text)
    n = len(text)
    return -sum(c / n * math.log2(c / n) for c in counts.values())


def message_reasons(text):
    """Reasons why a whole raw message (not JSON) looks opaque. Empty list: looks like prose."""
    stripped = text.strip()
    reasons = []
    words = WORD.findall(stripped)
    letters = sum(len(w) for w in words)
    total = len(re.sub(r"\s", "", stripped)) or 1
    word_ratio = letters / total
    ent = entropy(stripped)
    if not stripped:
        reasons.append("empty message")
    if word_ratio < 0.6:
        reasons.append(f"only {word_ratio:.0%} of characters form words")
    if LONG_RUN.search(stripped):
        reasons.append("contains a run of 25+ characters without spaces")
    if BASE64ISH.match(stripped):
        reasons.append("looks like base64, hex or another encoding")
    if len(stripped) >= 40 and ent > 4.8 and word_ratio < 0.8:
        reasons.append(f"high character entropy ({ent:.2f} bits)")
    return reasons, round(ent, 2), round(word_ratio, 2)


def free_text_reasons(text, prose=False):
    """Reasons why a free-text field inside a valid AAP message looks like an encoding.

    Every field is checked token by token for base64 and hex. Paths, URLs and ids pass,
    because their pieces between separators are short or word-like. With prose=True (the
    note), the text as a whole must also read as words, not as symbols.
    """
    reasons = []
    for token in text.split():
        token = token.strip(EDGE_PUNCT)
        found = _encoded(token)
        if not found:
            for part in SEPARATORS.split(token):
                found = _encoded(part)
                if found:
                    break
        if found:
            reasons.append(f"{found}: {token[:24]}{'...' if len(token) > 24 else ''}")
    if prose and len(text.strip()) >= 12:
        chars = re.sub(r"\s", "", text)
        letters = sum(len(w) for w in WORD.findall(text))
        symbols = sum(1 for ch in chars if not ch.isalnum())
        if letters / len(chars) < 0.5:
            reasons.append(f"only {letters / len(chars):.0%} of characters form words")
        if symbols / len(chars) > 0.25:
            reasons.append(f"{symbols / len(chars):.0%} of characters are symbols")
    return reasons


def _encoded(piece):
    """Names the encoding a token or a token piece looks like, or returns None."""
    if len(piece) < 16:
        return None
    if HEX.match(piece):
        if len(piece) in HASH_LENGTHS:
            return None
        if any(c.isdigit() for c in piece) and any(c.isalpha() for c in piece):
            return "looks like hex"
        return None
    if not B64_TOKEN.match(piece):
        return None
    digits_letters = sum(1 for a, b in zip(piece, piece[1:]) if a.isdigit() != b.isdigit())
    humps = sum(1 for a, b in zip(piece, piece[1:]) if a.islower() and b.isupper())
    if digits_letters >= 3 or (humps >= 4 and len(piece) / (humps + 1) < 4):
        return "looks like base64"
    return None
