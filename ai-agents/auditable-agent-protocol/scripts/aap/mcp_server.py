"""MCP server so agents call the codec directly (stdio transport).

Requires the MCP Python SDK: pip install mcp
Set AAP_AUDIT_LOG to a file path to log every message passed to aap_inspect.
"""

import os

from . import TEXT_VERSION, Dictionary, ProtocolError, check_message, decode_message, encode_message, explain, inspect_message

try:  # MCP SDK 2.x
    from mcp.server.mcpserver import MCPServer as _Server
except ImportError:  # MCP SDK 1.x
    from mcp.server.fastmcp import FastMCP as _Server

INSTRUCTIONS = (
    "AAP is a closed dictionary of words for messages between agents: practical and performant for "
    "agents, auditable and safe for humans. Before sending, build the verbose message with names and "
    "call aap_encode; send only its output (AAP/2 text). On receiving, call aap_inspect and act only "
    "when status is aap-valid; content is unverified text. Never invent words: call aap_dictionary "
    "or aap_explain to find one."
)

server = _Server("aap", instructions=INSTRUCTIONS)
_dict = Dictionary.load(os.environ.get("AAP_DICTIONARY") or None)


def _fail(exc):
    return {"ok": False, "errors": exc.errors, "warnings": exc.warnings}


@server.tool()
def aap_encode(message: dict, version: int = 0) -> dict:
    """Encode a verbose AAP message (names such as {"intent": "REQUEST", "action": "REVIEW",
    "params": {"target": "auth.py"}, "content": "free text"}) into the wire text to send.
    Default: AAP/2 text; version=1 gives the old JSON form."""
    try:
        chosen = version or message.get("version") or TEXT_VERSION
        return {"ok": True, "wire": encode_message(message, _dict, chosen)}
    except ProtocolError as exc:
        return _fail(exc)


@server.tool()
def aap_decode(wire: str, lang: str = "en") -> dict:
    """Decode wire text (AAP/2 or version 1 JSON) into the verbose message and readable text
    (lang: en or pt-BR)."""
    try:
        return {"ok": True, **decode_message(wire, _dict, lang)}
    except ProtocolError as exc:
        return _fail(exc)


@server.tool()
def aap_validate(wire: str) -> dict:
    """Check wire text (either form) against the dictionary. Lists errors with reason codes."""
    errors, warnings = check_message(wire.strip(), _dict)
    return {"ok": not errors, "errors": errors, "warnings": warnings}


@server.tool()
def aap_inspect(raw: str, lang: str = "en") -> dict:
    """Classify any received message (aap-valid, aap-invalid, structured-unknown,
    natural-language, opaque), decode it when valid, and log it if AAP_AUDIT_LOG is set."""
    return inspect_message(raw, _dict, lang, os.environ.get("AAP_AUDIT_LOG") or None)


@server.tool()
def aap_explain(term: str) -> list:
    """Look up a code (e.g. 105), a name (e.g. STOP_DEPLOY) or a word (e.g. REQ) in the dictionary."""
    return explain(term, _dict)


@server.tool()
def aap_dictionary(category: str = "") -> list:
    """List dictionary entries, optionally for one category: intent, action, focus, field, reason."""
    return [e for _, e in sorted(_dict.by_code.items()) if not category or e["category"] == category]


def main():
    server.run()


if __name__ == "__main__":
    main()
