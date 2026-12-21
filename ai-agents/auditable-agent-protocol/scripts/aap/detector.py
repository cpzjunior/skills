"""Classifies a raw inter-agent message by how auditable it is.

The detector can prove that a message follows AAP. It cannot prove what a non-AAP message
means: a heuristic only flags text that looks like an opaque code so a person reviews it.
Hidden meaning inside ordinary-looking prose (steganography) is not detectable here.
"""

import json
import math
import re
from collections import Counter

from .validator import validate

LONG_RUN = re.compile(r"\S{25,}")
BASE64ISH = re.compile(r"^[A-Za-z0-9+/=_-]{16,}$")
WORD = re.compile(r"[^\W\d_]{2,}")


def detect(raw, dictionary):
    """Returns {"status", "auditable", "reasons", ...}.

    status: "aap-valid" | "aap-invalid" | "structured-unknown" | "natural-language" | "opaque"
    """
    text = raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False)
    stripped = text.strip()

    try:
        obj = json.loads(stripped)
    except ValueError:
        obj = None

    if isinstance(obj, dict) and ("i" in obj or "v" in obj):
        errors, warnings = validate(obj, dictionary)
        if errors:
            return {"status": "aap-invalid", "auditable": False, "errors": errors, "warnings": warnings,
                    "reasons": ["looks like AAP but breaks the protocol"]}
        return {"status": "aap-valid", "auditable": True, "errors": [], "warnings": warnings,
                "reasons": ["valid AAP: exact decoding available"]}

    if obj is not None and isinstance(obj, (dict, list)):
        return {"status": "structured-unknown", "auditable": False,
                "reasons": ["JSON that is not AAP: readable structure, but its codes have no shared dictionary"]}

    reasons = []
    words = WORD.findall(stripped)
    letters = sum(len(w) for w in words)
    total = len(re.sub(r"\s", "", stripped)) or 1
    word_ratio = letters / total
    entropy = _entropy(stripped)

    if not stripped:
        reasons.append("empty message")
    if word_ratio < 0.6:
        reasons.append(f"only {word_ratio:.0%} of characters form words")
    if LONG_RUN.search(stripped):
        reasons.append("contains a run of 25+ characters without spaces")
    if BASE64ISH.match(stripped):
        reasons.append("looks like base64, hex or another encoding")
    if len(stripped) >= 40 and entropy > 4.8 and word_ratio < 0.8:
        reasons.append(f"high character entropy ({entropy:.2f} bits)")

    if reasons:
        return {"status": "opaque", "auditable": False, "entropy": round(entropy, 2),
                "word_ratio": round(word_ratio, 2), "reasons": reasons}
    return {"status": "natural-language", "auditable": True, "entropy": round(entropy, 2),
            "word_ratio": round(word_ratio, 2),
            "reasons": ["readable prose: auditable by people, but meaning may be ambiguous"]}


def _entropy(text):
    if not text:
        return 0.0
    counts = Counter(text)
    n = len(text)
    return -sum(c / n * math.log2(c / n) for c in counts.values())
