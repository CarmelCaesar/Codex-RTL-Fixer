# RTL Text Assistant

Open-source Codex plugin for writing readable Hebrew and other RTL prose with
embedded English, commands, paths, URLs, and product names.

The plugin adds a Codex skill and a local MCP tool named `fix_rtl_text`. It keeps
RTL chat output readable by giving prose lines an RTL base direction, preserving
Markdown list and heading markers, and isolating inline LTR fragments with
Unicode bidi controls.

## Repository Layout

- `plugins/rtl-text-assistant/` contains the Codex plugin.
- `plugins/rtl-text-assistant/scripts/rtl_wrap.py` is the deterministic text
  formatter.
- `plugins/rtl-text-assistant/mcp/server.py` exposes the formatter as an MCP
  tool.
- `plugins/rtl-text-assistant/tests/` contains the regression tests.

## Quick Test

```bash
python3 -m unittest discover -s plugins/rtl-text-assistant/tests
```

## License

MIT License. See `LICENSE`.
