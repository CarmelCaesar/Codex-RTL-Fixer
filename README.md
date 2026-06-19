# RTL Text Assistant

Open-source Cursor plugin for writing readable Hebrew, Arabic, and other RTL prose with
embedded English, commands, paths, URLs, and product names.

The plugin adds an always-on rule, a session-start hook, a Cursor skill, and a local MCP
tool named `fix_rtl_text`. It keeps RTL chat output readable by giving prose lines an RTL
base direction, preserving Markdown list and heading markers, and isolating inline LTR
fragments with Unicode bidi controls.

## Repository Layout

- `plugins/rtl-text-assistant/` contains the Cursor plugin.
- `plugins/rtl-text-assistant/.cursor-plugin/plugin.json` is the Cursor manifest.
- `.cursor-plugin/marketplace.json` lists the plugin for multi-plugin discovery.
- `plugins/rtl-text-assistant/rules/rtl-text-always.mdc` is the always-on RTL rule.
- `plugins/rtl-text-assistant/hooks/` contains the session-start hook.
- `plugins/rtl-text-assistant/scripts/rtl_wrap.py` is the deterministic text formatter.
- `plugins/rtl-text-assistant/mcp/server.py` exposes the formatter as an MCP tool.
- `plugins/rtl-text-assistant/tests/` contains the regression tests.

## Quick Test

```bash
python3 -m unittest discover -s plugins/rtl-text-assistant/tests
```

## Install

Install `rtl-text-assistant` from the Cursor Marketplace, or load the plugin directory
`plugins/rtl-text-assistant` locally in Cursor Settings → Plugins.

## License

MIT License. See `LICENSE`.
