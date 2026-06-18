# RTL Text Assistant

Local Codex plugin for writing readable Hebrew/RTL prose with embedded English, commands, paths, URLs, and product names.

## What It Does

- Adds a Codex skill for mixed Hebrew-English writing.
- Allows implicit skill invocation for assistant-authored Hebrew/RTL output.
- Treats every Hebrew Codex chat answer with English technical values, plugin names, versions, paths, commands, or install states as needing a send-time bidi check.
- Treats Hebrew progress/status updates the same way as final answers, because short build notes often mix Hebrew with tool names and file formats.
- Exposes an MCP tool named `fix_rtl_text` for deterministic formatting.
- Keeps English inline in Hebrew prose instead of forcing separated layout.
- Wraps mixed prose lines with explicit RTL paragraph embedding so the paragraph base direction stays Hebrew in Codex Desktop.
- Right-aligns every Hebrew/RTL prose line by giving Hebrew-only lines the same RTL paragraph base direction.
- Uses Unicode bidi isolates around inline LTR fragments when needed.
- Preserves Markdown list and heading markers while applying RTL direction to the item or heading text, so bullets can appear on the right with text to their left.
- Keeps multi-word LTR phrases together with non-breaking spaces in prose.
- Prevents awkward URL query breaks with Unicode word joiners while still allowing long URLs/paths to wrap.
- Leaves spaces inside paths as normal spaces and adds zero-width break hints so long local paths can wrap cleanly.
- Guides Codex chat answers to keep ordinary English inline while moving only long technical values, commands, paths, and links to safer layouts when needed.
- Tells Codex not to place inline code chips inside Hebrew sentences, because UI chips can merge visually with nearby Hebrew text.
- Tells Codex Desktop answers to separate Hebrew labels from technical values, instead of mixing chips and Hebrew in one line.
- Tells Codex Desktop answers to report plugin selectors, install states, and versions as separated fields instead of inline code chips inside Hebrew sentences.
- Tells Codex Desktop progress updates to split long Hebrew sentences when they contain several technical LTR fragments such as Xcode, SwiftPM, sandbox-exec, DXF, DFACE/SOLID, Labels, or long environment commands.
- Documents that Codex Desktop UI cards, file cards, review controls, and change summaries are outside the plugin text stream.
- Prefers Hebrew words for generic UI terms such as plugin, skill, thread, cache, and workspace when the English term is not an exact identifier.
- Preserves natural Hebrew word order around Latin acronyms, such as `קובץ ZIP חדש` instead of `חדש ZIP קובץ`.
- Keeps mixed Hebrew/English labels when English is the right term, using Unicode isolates instead of translating English away.
- Avoids exposing bidi control names such as RLI, LRI, or PDI in normal user-facing chat output.
- Adds a leading RTL mark for every mixed Hebrew/LTR prose line.
- Keeps fenced code blocks and copyable command contents unchanged.
- Includes a helper script for fixing existing text.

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

After installing the plugin in Codex, the plugin exposes this tool:

```text
fix_rtl_text
```

Input:

```json
{
  "text": "צריך להריץ npm run dev ואז לפתוח http://localhost:3000"
}
```
