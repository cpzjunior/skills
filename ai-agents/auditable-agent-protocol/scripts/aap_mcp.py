"""Entry point for MCP clients: python path/to/scripts/aap_mcp.py (stdio)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aap.mcp_server import main  # noqa: E402

main()
