# RTL Text Assistant

Cursor plugin for writing readable Hebrew, Arabic, and other RTL prose with embedded English, commands, paths, URLs, and product names.

## What It Does

- Adds an always-on Cursor rule so every Hebrew/RTL assistant line is right-aligned before it is sent.
- Injects RTL formatting context at the start of each agent session through a `sessionStart` hook.
- Adds a Cursor skill for mixed Hebrew-English writing.
- Exposes an MCP tool named `fix_rtl_text` for deterministic formatting.
- Keeps English inline in Hebrew prose instead of forcing separated layout.
- Wraps mixed prose lines with explicit RTL paragraph embedding so the paragraph base direction stays RTL in Cursor chat.
- Right-aligns every Hebrew/RTL prose line by giving RTL-only lines the same RTL paragraph base direction.
- Uses Unicode bidi isolates around inline LTR fragments when needed.
- Preserves Markdown list and heading markers while applying RTL direction to the item or heading text.
- Keeps multi-word LTR phrases together with non-breaking spaces in prose.
- Leaves fenced code blocks and copyable command contents unchanged.
- Includes a helper script for fixing existing text.

## Install In Cursor

1. Clone this repository or install the plugin from the Cursor Marketplace.
2. In Cursor, open **Settings → Plugins** and install `rtl-text-assistant`.
3. Confirm the plugin is enabled. Cursor loads:
   - `rules/rtl-text-always.mdc` as an always-on rule
   - `skills/rtl-bidi-text` for detailed RTL guidance
   - `hooks/session_start.py` to remind the agent at session start
   - `mcp.json` with the `fix_rtl_text` tool

For local development from this repository, point Cursor at:

```text
plugins/rtl-text-assistant
```

## How Automatic Right Alignment Works

Cursor cannot rewrite assistant text after it is displayed, so the plugin enforces RTL layout at generation time:

1. **Always-on rule** — tells the agent to right-align every RTL prose line before sending.
2. **Session hook** — injects RTL instructions when a new agent chat session starts.
3. **Skill** — provides detailed mixed-language layout guidance.
4. **MCP tool** — applies the same deterministic formatting as the helper script.

## Helper Script

```bash
python3 plugins/rtl-text-assistant/scripts/rtl_wrap.py "צריך להריץ npm run dev ואז לפתוח http://localhost:3000"
```

To update a file in place:

```bash
python3 plugins/rtl-text-assistant/scripts/rtl_wrap.py path/to/file.md --in-place
```

Use `--keep-spaces` when you want ordinary spaces inside wrapped LTR phrases,
`--no-rtl-mark` when you do not want the helper to add a leading RTL mark, and
`--no-paragraph-isolate` when you only want LTR fragments isolated without
wrapping the full mixed prose line. Use `--no-right-align` to keep Hebrew-only
lines unchanged while still fixing mixed Hebrew/LTR lines.

The output may contain invisible `U+2066`, `U+2069`, `U+200F`, `U+202B`,
`U+202C`, `U+2060`, and `U+200B` characters, plus `U+00A0` non-breaking spaces
inside protected LTR phrases.

## MCP Tool

After installing the plugin in Cursor, the plugin exposes this tool:

```text
fix_rtl_text
```

Input:

```json
{
  "text": "צריך להריץ npm run dev ואז לפתוח http://localhost:3000"
}
```

## Slash Command

The plugin also includes a `fix-rtl-text` command for manual RTL cleanup requests.

## Codex Compatibility

The same plugin directory still includes `.codex-plugin/plugin.json` for Codex Desktop compatibility.

## Tests

```bash
python3 -m unittest discover -s plugins/rtl-text-assistant/tests
```
