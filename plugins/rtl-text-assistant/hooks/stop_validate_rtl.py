#!/usr/bin/env python3
"""Validate that the latest assistant message uses RTL bidi controls when needed."""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


RTL_SCRIPT_RE = re.compile(
    r"[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]"
)
RTL_MARKERS = ("\u200f", "\u202b", "\u202c", "\u2066", "\u2069")
FOLLOWUP = (
    "תקן את התשובה האחרונה: הרץ את הטקסט העברי דרך "
    "plugins/rtl-text-assistant/scripts/rtl_wrap.py "
    "ושלח מחדש עם יישור לימין לכל שורת פרוזה."
)


def _extract_assistant_messages(transcript_path: Path) -> list[str]:
    messages: list[str] = []
    for raw_line in transcript_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(payload, dict):
            continue

        role = payload.get("role")
        if role == "assistant":
            content = payload.get("content")
            if isinstance(content, str):
                messages.append(content)
            elif isinstance(content, list):
                parts = [
                    part.get("text", "")
                    for part in content
                    if isinstance(part, dict) and part.get("type") == "text"
                ]
                if parts:
                    messages.append("\n".join(parts))
        elif payload.get("type") == "assistant":
            text = payload.get("message", {}).get("content")
            if isinstance(text, str):
                messages.append(text)
    return messages


def _needs_rtl_fix(text: str) -> bool:
    if not RTL_SCRIPT_RE.search(text):
        return False
    return not any(marker in text for marker in RTL_MARKERS)


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}

    status = payload.get("status", "completed")
    output: dict[str, object] = {}

    transcript_env = os.environ.get("CURSOR_TRANSCRIPT_PATH")
    if status == "completed" and transcript_env:
        transcript_path = Path(transcript_env)
        if transcript_path.exists():
            messages = _extract_assistant_messages(transcript_path)
            if messages and _needs_rtl_fix(messages[-1]):
                output["followup_message"] = FOLLOWUP

    sys.stdout.write(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
