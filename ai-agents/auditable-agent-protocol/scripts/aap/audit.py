"""Append-only audit log: one JSON line per message, wire form and translation side by side."""

import json
from datetime import datetime, timezone


def append(path, raw, detection, verbose=None, text=None):
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": detection["status"],
        "auditable": detection["auditable"],
        "raw": raw,
        "verbose": verbose,
        "text": text,
        "reasons": detection.get("reasons", []),
        "errors": detection.get("errors", []),
        "warnings": detection.get("warnings", []),
    }
    if detection.get("version"):
        entry["version"] = detection["version"]
    if detection.get("unverified_content") is not None:
        entry["unverified_content"] = detection["unverified_content"]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry
