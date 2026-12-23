"""Loads the AAP dictionary and answers lookups by code, by name or by word."""

import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "references" / "dictionary.json"

CATEGORIES = ("intent", "action", "focus", "field", "reason")
JSON_FORM_VERSION = 1  # the numeric JSON form; later versions use the AAP/<n> text form


class Dictionary:
    def __init__(self, data):
        self.protocol = data["protocol"]
        self.version = data["version"]
        self.operators = tuple(data["operators"])
        self.ranges = {k: tuple(v) for k, v in data["ranges"].items()}
        self.effects = data.get("effects", {})
        self.by_code = {}
        self.by_name = {c: {} for c in CATEGORIES}
        self.by_word = {}
        for key, entry in data["codes"].items():
            code = int(key)
            category = entry["category"]
            low, high = self.ranges[category]
            if not low <= code <= high:
                raise ValueError(f"code {code} is outside the {category} range {low}-{high}")
            if entry["name"] in self.by_name[category]:
                raise ValueError(f"duplicate {category} name {entry['name']}")
            word = entry.get("word", entry["name"])
            if word in self.by_word:
                raise ValueError(f"word {word} is used twice: one word has one meaning")
            self.by_code[code] = dict(entry, code=code, word=word, since=entry.get("since", 1))
            self.by_name[category][entry["name"]] = code
            self.by_word[word] = code

    @classmethod
    def load(cls, path=None):
        with open(path or DEFAULT_PATH, encoding="utf-8") as fh:
            return cls(json.load(fh))

    def entry(self, code):
        return self.by_code.get(code)

    def category_of(self, code):
        entry = self.by_code.get(code)
        return entry["category"] if entry else None

    def is_code(self, value, category, version=None):
        """True when value is a code of this category, known in that protocol version."""
        if not (_is_int(value) and self.category_of(value) == category):
            return False
        return version is None or self.by_code[value]["since"] <= version

    def to_code(self, value, category):
        """Accepts a code, a name or a word and returns the code, or None if unknown."""
        if _is_int(value):
            return value if self.category_of(value) == category else None
        if isinstance(value, str):
            text = value.strip().upper()
            code = self.by_name[category].get(text)
            if code is None and self.category_of(self.by_word.get(text)) == category:
                code = self.by_word[text]
            return code
        return None

    def from_word(self, word, category):
        """The code of an AAP/2 word in this category, or None."""
        code = self.by_word.get(word)
        return code if code is not None and self.category_of(code) == category else None

    def name(self, code, lang="en"):
        entry = self.by_code[code]
        return entry.get(lang, entry["name"]) if lang != "en" else entry["name"]

    def word(self, code):
        return self.by_code[code]["word"]


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)
