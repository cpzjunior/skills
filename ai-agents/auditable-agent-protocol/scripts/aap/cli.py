"""Command line for people: python -m aap <command> [input] [options].

Input is a file path, a literal message or '-' (stdin, the default).
Exit codes: 0 ok, 1 invalid or non-auditable message, 2 usage error.
"""

import argparse
import json
import os
import sys

from . import Dictionary, ProtocolError, decode_message, encode_message, explain, inspect_message, validate
from .codec import loads


def _read(source):
    if source in (None, "-"):
        return sys.stdin.read()
    if os.path.isfile(source):
        with open(source, encoding="utf-8") as fh:
            return fh.read()
    return source


def _print_errors(exc):
    for e in exc.errors:
        print(f"error [{e['reason']}] {e['path']}: {e['message']}", file=sys.stderr)
    for w in exc.warnings:
        print(f"warning: {w}", file=sys.stderr)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="aap", description="Auditable Agent Protocol tools")
    parser.add_argument("--dictionary", help="path to dictionary.json (default: the skill's own)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("encode", help="verbose JSON -> compact wire message")
    p.add_argument("input", nargs="?")

    p = sub.add_parser("decode", help="compact wire message -> readable text")
    p.add_argument("input", nargs="?")
    p.add_argument("--lang", default="en", choices=["en", "pt-BR"])
    p.add_argument("--json", action="store_true", help="print the verbose JSON instead of text")

    p = sub.add_parser("validate", help="check a compact wire message")
    p.add_argument("input", nargs="?")

    p = sub.add_parser("detect", help="classify any message and decode it when it is AAP")
    p.add_argument("input", nargs="?")
    p.add_argument("--lang", default="en", choices=["en", "pt-BR"])
    p.add_argument("--log", help="append the result to this JSONL audit log")

    p = sub.add_parser("explain", help="look up a code or a name")
    p.add_argument("term")

    p = sub.add_parser("list", help="print the dictionary")
    p.add_argument("--category", choices=["intent", "action", "focus", "field", "reason"])
    p.add_argument("--lang", default="en", choices=["en", "pt-BR"])

    args = parser.parse_args(argv)
    d = Dictionary.load(args.dictionary)

    try:
        if args.command == "encode":
            print(encode_message(_read(args.input), d))
        elif args.command == "decode":
            out = decode_message(_read(args.input), d, args.lang)
            print(json.dumps(out["verbose"], ensure_ascii=False, indent=2) if args.json else out["text"])
            for w in out["warnings"]:
                print(f"warning: {w}", file=sys.stderr)
        elif args.command == "validate":
            errors, warnings = validate(loads(_read(args.input)), d)
            if errors:
                raise ProtocolError(errors, warnings)
            for w in warnings:
                print(f"warning: {w}", file=sys.stderr)
            print("valid")
        elif args.command == "detect":
            result = inspect_message(_read(args.input).strip(), d, args.lang, args.log)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["auditable"] else 1
        elif args.command == "explain":
            entries = explain(args.term, d)
            if not entries:
                print(f"'{args.term}' is not in dictionary v{d.version}", file=sys.stderr)
                return 1
            print(json.dumps(entries, ensure_ascii=False, indent=2))
        elif args.command == "list":
            for code, entry in sorted(d.by_code.items()):
                if args.category and entry["category"] != args.category:
                    continue
                print(f"{code:>4}  {entry['category']:<7} {d.name(code, args.lang):<22} {entry['definition']}")
    except ProtocolError as exc:
        _print_errors(exc)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
