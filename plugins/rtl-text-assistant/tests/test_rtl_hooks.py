from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
STOP_VALIDATE_PATH = PLUGIN_ROOT / "hooks" / "stop_validate_rtl.py"
FORMAT_CHAT_PATH = PLUGIN_ROOT / "scripts" / "format_chat.py"


class RtlHookValidationTests(unittest.TestCase):
    def test_stop_hook_requests_followup_when_hebrew_lacks_bidi_controls(self) -> None:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write(
                json.dumps(
                    {
                        "role": "assistant",
                        "content": "התשובה נשלחה בלי יישור לימין.",
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
            transcript_path = handle.name

        env = os.environ.copy()
        env["CURSOR_TRANSCRIPT_PATH"] = transcript_path
        result = subprocess.run(
            [sys.executable, str(STOP_VALIDATE_PATH)],
            input=json.dumps({"status": "completed"}),
            text=True,
            capture_output=True,
            check=True,
            env=env,
        )
        payload = json.loads(result.stdout)
        self.assertIn("followup_message", payload)
        self.assertIn("rtl_wrap.py", payload["followup_message"])

    def test_stop_hook_is_silent_when_bidi_controls_are_present(self) -> None:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            handle.write(
                json.dumps(
                    {
                        "role": "assistant",
                        "content": "\u200f\u202bהטקסט כבר מיושר.\u202c",
                    },
                    ensure_ascii=False,
                )
                + "\n"
            )
            transcript_path = handle.name

        env = os.environ.copy()
        env["CURSOR_TRANSCRIPT_PATH"] = transcript_path
        result = subprocess.run(
            [sys.executable, str(STOP_VALIDATE_PATH)],
            input=json.dumps({"status": "completed"}),
            text=True,
            capture_output=True,
            check=True,
            env=env,
        )
        payload = json.loads(result.stdout)
        self.assertNotIn("followup_message", payload)

    def test_format_chat_script_formats_stdin(self) -> None:
        result = subprocess.run(
            [sys.executable, str(FORMAT_CHAT_PATH)],
            input="שורה עברית בלבד",
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertIn("\u200f\u202b", result.stdout)
        self.assertTrue(result.stdout.endswith("\u202c"))


if __name__ == "__main__":
    unittest.main()
