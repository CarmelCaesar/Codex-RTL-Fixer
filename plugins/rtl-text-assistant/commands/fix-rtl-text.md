---
name: fix-rtl-text
description: Format Hebrew/RTL chat text with right alignment and bidi isolation for embedded English, commands, paths, and URLs.
---

# Fix RTL Text

Use this command when the user wants Hebrew, Arabic, or other RTL prose to render right-aligned with readable embedded English or technical values.

## Steps

1. Preserve the user's wording unless they also asked for editing.
2. Run the `fix_rtl_text` MCP tool on the text, or apply the same logic as `scripts/rtl_wrap.py`.
3. Right-align every RTL prose line, including Hebrew-only lines.
4. Keep fenced code blocks and copyable command contents unchanged.
5. Return the formatted text without exposing raw bidi control names.
