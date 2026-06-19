from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SESSION_START_PATH = PLUGIN_ROOT / "hooks" / "session_start.py"


class CursorPluginStructureTests(unittest.TestCase):
    def test_cursor_manifest_exists_with_required_components(self) -> None:
        manifest_path = PLUGIN_ROOT / ".cursor-plugin" / "plugin.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertEqual(manifest["name"], "rtl-text-assistant")
        self.assertIn("rules", manifest)
        self.assertIn("skills", manifest)
        self.assertIn("hooks", manifest)
        self.assertIn("mcpServers", manifest)

    def test_marketplace_lists_plugin(self) -> None:
        marketplace_path = Path(__file__).resolve().parents[3] / ".cursor-plugin" / "marketplace.json"
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))

        names = [entry["name"] for entry in marketplace["plugins"]]
        self.assertIn("rtl-text-assistant", names)

    def test_always_apply_rule_exists(self) -> None:
        rule_path = PLUGIN_ROOT / "rules" / "rtl-text-always.mdc"
        rule = rule_path.read_text(encoding="utf-8")

        self.assertIn("alwaysApply: true", rule)
        self.assertIn("Right-align every RTL prose line", rule)
        self.assertIn("fix_rtl_text", rule)

    def test_hooks_config_points_to_session_start_script(self) -> None:
        hooks_path = PLUGIN_ROOT / "hooks" / "hooks.json"
        hooks = json.loads(hooks_path.read_text(encoding="utf-8"))

        commands = [entry["command"] for entry in hooks["hooks"]["sessionStart"]]
        self.assertIn("python3 ./hooks/session_start.py", commands)

    def test_session_start_hook_injects_rtl_context(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SESSION_START_PATH)],
            input=json.dumps({"composer_mode": "agent"}),
            text=True,
            capture_output=True,
            check=True,
        )
        payload = json.loads(result.stdout)

        self.assertIn("additional_context", payload)
        self.assertIn("תוסף הכיווניות", payload["additional_context"])
        self.assertIn("fix_rtl_text", payload["additional_context"])
        self.assertEqual(payload["env"]["RTL_TEXT_ASSISTANT_ACTIVE"], "1")
        self.assertEqual(payload["env"]["RTL_TEXT_ASSISTANT_MODE"], "agent")

    def test_mcp_json_exists_for_cursor_discovery(self) -> None:
        mcp_path = PLUGIN_ROOT / "mcp.json"
        mcp = json.loads(mcp_path.read_text(encoding="utf-8"))

        self.assertIn("rtl-text-tools", mcp["mcpServers"])
        self.assertEqual(mcp["mcpServers"]["rtl-text-tools"]["command"], "python3")


if __name__ == "__main__":
    unittest.main()
