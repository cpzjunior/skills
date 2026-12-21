"""Entry point that works from any folder: python path/to/scripts/aap_cli.py <command>."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aap.cli import main  # noqa: E402

sys.exit(main())
