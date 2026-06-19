#!/usr/bin/env python3
"""Inject RTL formatting context when a Cursor agent session starts."""

from __future__ import annotations

import json
import sys


RTL_CONTEXT = """תוסף הכיווניות (RTL Text Assistant) פעיל.

לפני שליחת כל תשובה בעברית, ערבית או שפה RTL אחרת:
- יישר כל שורת פרוזה לימין, כולל שורות עברית בלבד.
- עטוף כל שורת פרוזה RTL בבידוד פסקה RTL בלתי נראה.
- בודד כל מקטע LTR מוטבע (אנגלית, פקודות, נתיבים, כתובות, גרסאות, שמות מוצרים).
- אל תכניס בקרות bidi לתוך בלוקי קוד.
- אל תשתמש ב-backticks לערכים טכניים בתוך משפט עברי.
- לפני שליחה, הרץ את כלי MCP `fix_rtl_text` או החל את אותה לוגיקה כמו `scripts/rtl_wrap.py`.

הכללים חלים על עדכוני התקדמות ועל תשובות סופיות."""


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        payload = {}

    composer_mode = payload.get("composer_mode", "agent")
    if composer_mode not in {"agent", "edit", "ask"}:
        composer_mode = "agent"

    output = {
        "additional_context": RTL_CONTEXT,
        "env": {
            "RTL_TEXT_ASSISTANT_ACTIVE": "1",
            "RTL_TEXT_ASSISTANT_MODE": composer_mode,
        },
    }
    sys.stdout.write(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
