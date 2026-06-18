from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


SERVER_PATH = Path(__file__).resolve().parents[1] / "mcp" / "server.py"


def run_server(messages: list[dict]) -> list[dict]:
    payload = "\n".join(json.dumps(message, ensure_ascii=False) for message in messages) + "\n"
    result = subprocess.run(
        [sys.executable, str(SERVER_PATH)],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
    )
    return [json.loads(line) for line in result.stdout.splitlines()]


class McpServerTests(unittest.TestCase):
    def test_lists_fix_rtl_text_tool(self) -> None:
        responses = run_server(
            [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            ]
        )

        self.assertEqual(responses[0]["result"]["capabilities"], {"tools": {}})
        self.assertIn("progress updates and final answers", responses[0]["result"]["instructions"])
        tools = responses[1]["result"]["tools"]
        self.assertEqual(tools[0]["name"], "fix_rtl_text")
        self.assertIn("progress updates", tools[0]["description"])
        self.assertIn("Right-aligns Hebrew/RTL prose lines", tools[0]["description"])
        self.assertIn("Xcode", tools[0]["description"])
        self.assertIn("DFACE/SOLID", tools[0]["description"])
        self.assertIn("text", tools[0]["inputSchema"]["required"])
        self.assertIn("rightAlignRtlText", tools[0]["inputSchema"]["properties"])

    def test_tool_call_formats_mixed_hebrew_english_text(self) -> None:
        responses = run_server(
            [
                {
                    "jsonrpc": "2.0",
                    "id": "call-1",
                    "method": "tools/call",
                    "params": {
                        "name": "fix_rtl_text",
                        "arguments": {
                            "text": "צריך להריץ npm run dev ואז לפתוח http://localhost:3000",
                        },
                    },
                }
            ]
        )

        text = responses[0]["result"]["structuredContent"]["text"]
        self.assertTrue(responses[0]["result"]["structuredContent"]["changed"])
        self.assertIn("\u200f\u202b", text)
        self.assertIn("\u2066npm\u00a0run\u00a0dev\u2069", text)
        self.assertIn("\u2066http://localhost:3000\u2069", text)

    def test_tool_call_right_aligns_hebrew_list_item_text(self) -> None:
        responses = run_server(
            [
                {
                    "jsonrpc": "2.0",
                    "id": "call-list",
                    "method": "tools/call",
                    "params": {
                        "name": "fix_rtl_text",
                        "arguments": {
                            "text": "- פריט עברי",
                        },
                    },
                }
            ]
        )

        text = responses[0]["result"]["structuredContent"]["text"]
        self.assertEqual(text, "- \u200f\u202bפריט עברי\u202c")

    def test_tool_call_rejects_non_string_text(self) -> None:
        responses = run_server(
            [
                {
                    "jsonrpc": "2.0",
                    "id": "bad",
                    "method": "tools/call",
                    "params": {
                        "name": "fix_rtl_text",
                        "arguments": {"text": 12},
                    },
                }
            ]
        )

        self.assertEqual(responses[0]["error"]["code"], -32602)
        self.assertIn("text must be a string", responses[0]["error"]["message"])


if __name__ == "__main__":
    unittest.main()
