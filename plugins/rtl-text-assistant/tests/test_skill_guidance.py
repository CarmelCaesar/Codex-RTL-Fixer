from __future__ import annotations

import unittest
from pathlib import Path
import re


SKILL_PATH = Path(__file__).resolve().parents[1] / "skills" / "rtl-bidi-text" / "SKILL.md"


class SkillGuidanceTests(unittest.TestCase):
    def test_codex_chat_guidance_blocks_inline_code_chips_in_hebrew(self) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")

        self.assertIn("Never put Markdown inline code chips inside Hebrew prose sentences", skill)
        self.assertIn("בדיקות workspace", skill)
        self.assertIn("בדיקות בסביבת העבודה", skill)
        self.assertIn("Plain English phrases in prose do not need this separation", skill)
        self.assertIn("הוראות ה-skill החדשות נטענו", skill)
        self.assertIn("הוראות התוסף החדשות נטענו", skill)
        self.assertIn("כדי לפתוח thread חדש", skill)
        self.assertIn("כדי לפתוח שיחה חדשה", skill)
        self.assertIn("יצרתי קובץ ZIP חדש", skill)
        self.assertIn("חדש ZIP קובץ", skill)
        self.assertIn("קובץ ZIP חדש", skill)
        self.assertIn("Preserve natural Hebrew word order around Latin acronyms", skill)
        self.assertIn("Never translate English away as a workaround for bidi rendering", skill)
        self.assertIn("In Hebrew commentary", skill)
        self.assertIn("תוסף הכיווניות", skill)
        self.assertIn("These rules apply to commentary updates and final answers", skill)
        self.assertIn("not the ASCII skill name", skill)
        self.assertIn("mixed Hebrew/LTR labels are allowed and often necessary", skill)
        self.assertIn("Before sending a Hebrew Codex chat answer", skill)
        self.assertIn("Do this in the actual final text, not only in explanation", skill)
        self.assertIn("send-time checklist for every Hebrew answer", skill)
        self.assertIn("Apply this checklist to progress updates, not only final answers", skill)
        self.assertIn("right-aligned RTL prose", skill)
        self.assertIn("Apply the same RTL base direction to Hebrew-only lines", skill)
        self.assertIn("Markdown lists and headings", skill)
        self.assertIn("bullets appear on the right", skill)
        self.assertIn("Right-align every Hebrew/RTL prose line", skill)
        self.assertIn("Hebrew bullets should visually sit on the right", skill)
        self.assertIn("Hebrew-only lines are right-aligned too", skill)
        self.assertIn("Before sending any Hebrew assistant-authored line with Latin text", skill)
        self.assertIn("If a sentence would contain three or more LTR fragments", skill)
        self.assertIn("Do not mention raw shell invocations", skill)
        self.assertIn("Do not rely on plugin installation status alone", skill)
        self.assertIn("the assistant must actually shape the response safely", skill)
        self.assertIn("Installation-status answers should use separated fields", skill)
        self.assertIn("מציג את rtl-text-assistant@personal כ-installed, enabled", skill)
        self.assertIn("הגרסה היא 0.1.0+codex", skill)
        self.assertIn("תוסף פעיל", skill)
        self.assertIn("rtl-text-assistant@personal", skill)
        self.assertIn("גרסה פעילה", skill)
        self.assertIn("installed, enabled", skill)
        self.assertIn("Do not show bidi control names", skill)
        self.assertIn("Mention them only when the user explicitly asks to debug Unicode internals", skill)
        self.assertIn("The user-facing text should still look like the natural phrase", skill)
        self.assertIn("הטקסט נשמר עם תווי בידוד בלתי נראים", skill)
        self.assertIn("קובץ ZIP מתוקן", skill)
        self.assertIn("פלט שמציג שמות של תווי bidi במקום את הטקסט הסופי", skill)
        self.assertIn("הגרסה הפעילה היא `0.1.0+codex.20260614201002`, אז הכל תקין", skill)
        self.assertIn("כדי לבדוק תפתח `thread` חדש ותכתוב `Codex` בעברית", skill)
        self.assertNotIn("RLI קובץ LRI ZIP PDI חדש: PDI", skill)
        self.assertNotIn("קובץ ארכיון חדש", skill)

    def test_codex_desktop_response_shape_covers_screenshot_regressions(self) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")

        self.assertIn("Codex Desktop Response Shape", skill)
        self.assertIn("Apply these rules in order", skill)
        self.assertIn("Do not put Hebrew prose inside fenced code blocks", skill)
        self.assertIn("Do not put Markdown inline code chips inside Hebrew sentences", skill)
        self.assertIn("separate the Hebrew label from the LTR value", skill)
        self.assertIn("Keep Hebrew/RTL text right-aligned across the whole answer", skill)
        self.assertIn("For Markdown bullets, preserve the list marker", skill)
        self.assertIn("For progress and status updates, keep each sentence short", skill)
        self.assertIn("prefer ordinary Hebrew prose with natural word order", skill)
        self.assertIn("Codex Desktop UI cards are outside the assistant text stream", skill)
        self.assertIn("File cards, change summaries, buttons, review panels", skill)
        self.assertIn("requires a Codex Desktop renderer fix", skill)
        self.assertIn("גםMCP", skill)
        self.assertIn("cacheמתוך", skill)
        self.assertIn("התוסף ב-", skill)
        self.assertIn("חלוןCodex Desktop", skill)
        self.assertIn("חלון ההקלדה של Codex Desktop", skill)
        self.assertIn("תיקון מקומי לא רשמי", skill)
        self.assertIn("Generic English words such as", skill)
        self.assertIn("רכיבי ממשק כמו כרטיסי קבצים", skill)
        self.assertIn("For screenshot-style regressions", skill)
        self.assertIn("XcodeTest", skill)
        self.assertIn("SwiftPM", skill)
        self.assertIn("sandbox-exec", skill)
        self.assertIn("DFACE/SOLID", skill)
        self.assertIn("screenshot-style progress updates", skill)
        self.assertIn("macOS", skill)
        self.assertIn("iPad/iPhone", skill)
        self.assertIn("README.md", skill)
        self.assertIn("Applications", skill)
        self.assertIn("Beez", skill)
        self.assertIn("Do not write one long Hebrew sentence", skill)
        self.assertIn("For app/package progress notes", skill)
        self.assertIn("market, crypto, FX, and trend output", skill)
        self.assertIn("pipe separators", skill)
        self.assertIn("BTC/USD: 64,242.50 | שינוי 24ש", skill)
        self.assertIn("צמד:", skill)
        self.assertIn("חישוב:", skill)
        self.assertIn("מקור מגמה:", skill)
        self.assertIn("Google Trends", skill)

    def test_skill_description_triggers_for_assistant_authored_status_answers(self) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")
        header = skill.split("---", 2)[1]

        self.assertIn("Mandatory when the assistant is about to write", header)
        self.assertIn("right-aligned layout", header)
        self.assertIn("right-side bullets", header)
        self.assertIn("plugin names", header)
        self.assertIn("version strings", header)
        self.assertIn("status labels", header)
        self.assertIn("any Hebrew or RTL Cursor chat answer with mixed LTR content must pass these rules", skill)
        self.assertIn("RTL-only prose lines should still receive an RTL base direction", skill)

    def test_skill_guidance_does_not_put_hebrew_in_fenced_code_blocks(self) -> None:
        skill = SKILL_PATH.read_text(encoding="utf-8")
        fenced_blocks = re.findall(r"```[a-zA-Z0-9_-]*\n(.*?)```", skill, flags=re.DOTALL)

        for block in fenced_blocks:
            self.assertNotRegex(block, r"[\u0590-\u05FF]", block)


if __name__ == "__main__":
    unittest.main()
