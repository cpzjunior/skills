"""Loads the AAP dictionary and answers lookups by code or by name."""

import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "references" / "dictionary.json"

CATEGORIES = ("intent", "action", "focus", "field", "reason")


class Dictionary:
    def __init__(self, data):
        self.protocol = data["protocol"]
        self.version = data["version"]
        self.operators = tuple(data["operators"])
        self.ranges = {k: tuple(v) for k, v in data["ranges"].items()}
        self.by_code = {}
        self.by_name = {c: {} for c in CATEGORIES}
        for key, entry in data["codes"].items():
            code = int(key)
            category = entry["category"]
            low, high = self.ranges[category]
            if not low <= code <= high:
                raise ValueError(f"code {code} is outside the {category} range {low}-{high}")
            if entry["name"] in self.by_name[category]:
                raise ValueError(f"duplicate {category} name {entry['name']}")
            self.by_code[code] = dict(entry, code=code)
            self.by_name[category][entry["name"]] = code

    @classmethod
    def load(cls, path=None):
        with open(path or DEFAULT_PATH, encoding="utf-8") as fh:
            return cls(json.load(fh))

    def entry(self, code):
        return self.by_code.get(code)

    def category_of(self, code):
        entry = self.by_code.get(code)
        return entry["category"] if entry else None

    def is_code(self, value, category):
        return _is_int(value) and self.category_of(value) == category

    def to_code(self, value, category):
        """Accepts a code or a name and returns the code, or None if unknown."""
        if _is_int(value):
            return value if self.category_of(value) == category else None
        if isinstance(value, str):
            return self.by_name[category].get(value.strip().upper())
        return None

    def name(self, code, lang="en"):
        entry = self.by_code[code]
        return entry.get(lang, entry["name"]) if lang != "en" else entry["name"]


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)
