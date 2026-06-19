#!/usr/bin/env python3
"""Read chat text from stdin and print RTL-formatted output."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
RTL_WRAP_PATH = PLUGIN_ROOT / "scripts" / "rtl_wrap.py"
SPEC = importlib.util.spec_from_file_location("rtl_wrap", RTL_WRAP_PATH)
rtl_wrap = importlib.util.module_from_spec(SPEC)
assert SPEC is not None and SPEC.loader is not None
SPEC.loader.exec_module(rtl_wrap)


def main() -> int:
    text = sys.stdin.read()
    sys.stdout.write(rtl_wrap.wrap_document(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
