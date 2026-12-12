"""Module entry point: `python -m feed_engine <command>`."""

from __future__ import annotations

import sys

from feed_engine.cli import main

sys.exit(main())
