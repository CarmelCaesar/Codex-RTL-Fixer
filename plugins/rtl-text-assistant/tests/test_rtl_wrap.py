from __future__ import annotations

import importlib.util
import subprocess
import sys
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "rtl_wrap.py"
SPEC = importlib.util.spec_from_file_location("rtl_wrap", SCRIPT_PATH)
rtl_wrap = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(rtl_wrap)


def readable(value: str) -> str:
    return value.replace(rtl_wrap.WJ, "").replace(rtl_wrap.ZWSP, "")


class RtlWrapTests(unittest.TestCase):
    def test_wraps_screenshot_regression_phrases_as_stable_units(self) -> None:
        text = (
            "הנה טקסט בדיקה עם עברית, English, ושמות קבצים ו-URLs: "
            "היום בדקתי את RTL Text Assistant בתוך Codex, "
            "והוא אמור לשמור על סדר תקין כשכותבים למשל npm run dev ליד עברית. "
            "אם הקובץ README.md נראה טוב, נבדוק גם את Package.swift ואת הנתיב "
            "/Users/carmelkeysari/Documents/rtl plugin codex. "
            "אפשר לפתוח את https://example.com/docs?lang=en ולוודא שהסימני פיסוק נשארים במקום הנכון."
        )

        wrapped = rtl_wrap.wrap_document(text)
        normalized = readable(wrapped)

        self.assertTrue(wrapped.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"))
        self.assertTrue(wrapped.endswith(rtl_wrap.PDF))
        self.assertIn(f"ו-{rtl_wrap.LRI}URLs:{rtl_wrap.PDI}", normalized)
        self.assertIn(f"{rtl_wrap.LRI}RTL{rtl_wrap.NBSP}Text{rtl_wrap.NBSP}Assistant{rtl_wrap.PDI}", wrapped)
        self.assertIn(f"{rtl_wrap.LRI}Codex,{rtl_wrap.PDI}", normalized)
        self.assertIn(f"{rtl_wrap.LRI}npm{rtl_wrap.NBSP}run{rtl_wrap.NBSP}dev{rtl_wrap.PDI}", wrapped)
        self.assertIn(f"{rtl_wrap.LRI}README.md{rtl_wrap.PDI}", normalized)
        self.assertIn(f"{rtl_wrap.LRI}Package.swift{rtl_wrap.PDI}", normalized)
        self.assertIn(
            f"{rtl_wrap.LRI}/Users/carmelkeysari/Documents/rtl plugin codex.{rtl_wrap.PDI}",
            normalized,
        )
        self.assertIn(f"{rtl_wrap.LRI}https://example.com/docs?lang=en{rtl_wrap.PDI}", normalized)
        self.assertIn(f"?{rtl_wrap.WJ}lang={rtl_wrap.WJ}en", wrapped)

    def test_is_idempotent_for_existing_isolates(self) -> None:
        first = rtl_wrap.wrap_document("צריך להריץ npm run dev ואז לפתוח https://example.com")
        second = rtl_wrap.wrap_document(first)

        self.assertEqual(second, first)

    def test_wraps_mixed_paragraph_as_rtl_without_separating_english(self) -> None:
        wrapped = rtl_wrap.wrap_document("היום דיברנו על design system ועל user experience בתוך המוצר")

        self.assertTrue(wrapped.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"))
        self.assertTrue(wrapped.endswith(rtl_wrap.PDF))
        self.assertIn(f"{rtl_wrap.LRI}design{rtl_wrap.NBSP}system{rtl_wrap.PDI}", wrapped)
        self.assertIn(f"{rtl_wrap.LRI}user{rtl_wrap.NBSP}experience{rtl_wrap.PDI}", wrapped)
        self.assertIn(" ועל ", wrapped)

    def test_wraps_mixed_hebrew_label_with_latin_acronym(self) -> None:
        wrapped = rtl_wrap.wrap_document("קובץ ZIP חדש:")

        self.assertEqual(wrapped, f"{rtl_wrap.RLM}{rtl_wrap.RLE}קובץ {rtl_wrap.LRI}ZIP{rtl_wrap.PDI} חדש:{rtl_wrap.PDF}")

    def test_wraps_mixed_hebrew_label_with_latin_acronym_and_other_adjective(self) -> None:
        wrapped = rtl_wrap.wrap_document("קובץ ZIP מתוקן:")

        self.assertEqual(wrapped, f"{rtl_wrap.RLM}{rtl_wrap.RLE}קובץ {rtl_wrap.LRI}ZIP{rtl_wrap.PDI} מתוקן:{rtl_wrap.PDF}")

    def test_multiline_chat_output_keeps_every_mixed_line_rtl_ordered(self) -> None:
        text = "\n".join(
            [
                "סטטוס Codex תקין לכל השורות.",
                "קובץ ZIP מתוקן נשמר כאן.",
                "בדיקת npm run dev עברה בצורה נקייה.",
                "אפשר לפתוח https://example.com/docs?lang=en מתוך עברית.",
                "שורה עברית בלבד נשארת רגילה.",
            ]
        )

        wrapped = rtl_wrap.wrap_document(text)
        lines = wrapped.splitlines()

        for line in lines[:4]:
            self.assertTrue(line.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"), line)
            self.assertTrue(line.endswith(rtl_wrap.PDF), line)
            self.assertIn(rtl_wrap.LRI, line)
            self.assertIn(rtl_wrap.PDI, line)

        self.assertIn(f"סטטוס {rtl_wrap.LRI}Codex{rtl_wrap.PDI} תקין", lines[0])
        self.assertIn(f"קובץ {rtl_wrap.LRI}ZIP{rtl_wrap.PDI} מתוקן", lines[1])
        self.assertIn(f"{rtl_wrap.LRI}npm{rtl_wrap.NBSP}run{rtl_wrap.NBSP}dev{rtl_wrap.PDI}", lines[2])
        self.assertIn(f"{rtl_wrap.LRI}https://example.com/docs?{rtl_wrap.WJ}lang={rtl_wrap.WJ}en{rtl_wrap.PDI}", lines[3])
        self.assertEqual(lines[4], f"{rtl_wrap.RLM}{rtl_wrap.RLE}שורה עברית בלבד נשארת רגילה.{rtl_wrap.PDF}")

    def test_rtl_review_output_keeps_diagnostic_lines_ordered(self) -> None:
        text = "\n".join(
            [
                "לא, זה עדיין לא תקין מבחינת RTL.",
                "הקובץ DXF נטען, אבל DFACE/SOLID עדיין דורש בדיקה לפני build 3.",
                "מונחים כמו CAD/CAM ו-ANSI/Latin-1 צריכים בידוד.",
            ]
        )

        wrapped = rtl_wrap.wrap_document(text)
        lines = wrapped.splitlines()

        for line in lines:
            self.assertTrue(line.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"), line)
            self.assertTrue(line.endswith(rtl_wrap.PDF), line)

        self.assertIn(f"מבחינת {rtl_wrap.LRI}RTL.{rtl_wrap.PDI}", lines[0])
        self.assertIn(f"הקובץ {rtl_wrap.LRI}DXF{rtl_wrap.PDI} נטען", lines[1])
        self.assertIn(f"{rtl_wrap.LRI}DFACE/SOLID{rtl_wrap.PDI}", lines[1])
        self.assertIn(f"לפני {rtl_wrap.LRI}build{rtl_wrap.NBSP}3.{rtl_wrap.PDI}", lines[1])
        self.assertIn(f"כמו {rtl_wrap.LRI}CAD/CAM{rtl_wrap.PDI}", lines[2])
        self.assertIn(f"ו-{rtl_wrap.LRI}ANSI/Latin-1{rtl_wrap.PDI}", lines[2])

    def test_right_aligns_hebrew_only_lines(self) -> None:
        wrapped = rtl_wrap.wrap_document("שורה עברית בלבד")

        self.assertEqual(wrapped, f"{rtl_wrap.RLM}{rtl_wrap.RLE}שורה עברית בלבד{rtl_wrap.PDF}")

    def test_right_aligns_arabic_only_lines(self) -> None:
        wrapped = rtl_wrap.wrap_document("هذا نص عربي")

        self.assertEqual(wrapped, f"{rtl_wrap.RLM}{rtl_wrap.RLE}هذا نص عربي{rtl_wrap.PDF}")

    def test_markdown_list_markers_stay_valid_while_item_text_is_rtl(self) -> None:
        text = "\n".join(
            [
                "- פריט עברי",
                "- פריט ZIP מתוקן",
                "1. שלב עברי",
                "- [ ] משימה פתוחה",
            ]
        )

        wrapped = rtl_wrap.wrap_document(text)
        lines = wrapped.splitlines()

        self.assertEqual(lines[0], f"- {rtl_wrap.RLM}{rtl_wrap.RLE}פריט עברי{rtl_wrap.PDF}")
        self.assertEqual(
            lines[1],
            f"- {rtl_wrap.RLM}{rtl_wrap.RLE}פריט {rtl_wrap.LRI}ZIP{rtl_wrap.PDI} מתוקן{rtl_wrap.PDF}",
        )
        self.assertEqual(lines[2], f"1. {rtl_wrap.RLM}{rtl_wrap.RLE}שלב עברי{rtl_wrap.PDF}")
        self.assertEqual(lines[3], f"- [ ] {rtl_wrap.RLM}{rtl_wrap.RLE}משימה פתוחה{rtl_wrap.PDF}")

    def test_markdown_headings_keep_marker_while_heading_text_is_rtl(self) -> None:
        wrapped = rtl_wrap.wrap_document("## כותרת ZIP")

        self.assertEqual(
            wrapped,
            f"## {rtl_wrap.RLM}{rtl_wrap.RLE}כותרת {rtl_wrap.LRI}ZIP{rtl_wrap.PDI}{rtl_wrap.PDF}",
        )

    def test_wraps_codex_progress_terms_from_screenshot_regression(self) -> None:
        text = "\n".join(
            [
                "אתחיל בבדיקת Computer Use ואז אריץ XcodeTest.",
                "בדיקת SwiftPM דרך sandbox-exec נכשלה, אז אבדוק דרך Xcode.",
                "הפענוח של קובץ DXF כולל DFACE/SOLID ושכבות Labels.",
            ]
        )

        wrapped = rtl_wrap.wrap_document(text)
        lines = wrapped.splitlines()

        for line in lines:
            self.assertTrue(line.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"), line)
            self.assertTrue(line.endswith(rtl_wrap.PDF), line)

        self.assertIn(f"בדיקת {rtl_wrap.LRI}Computer{rtl_wrap.NBSP}Use{rtl_wrap.PDI}", lines[0])
        self.assertIn(f"{rtl_wrap.LRI}XcodeTest.{rtl_wrap.PDI}", lines[0])
        self.assertIn(f"בדיקת {rtl_wrap.LRI}SwiftPM{rtl_wrap.PDI}", lines[1])
        self.assertIn(f"דרך {rtl_wrap.LRI}sandbox-exec{rtl_wrap.PDI}", lines[1])
        self.assertIn(f"דרך {rtl_wrap.LRI}Xcode.{rtl_wrap.PDI}", lines[1])
        self.assertIn(f"קובץ {rtl_wrap.LRI}DXF{rtl_wrap.PDI}", lines[2])
        self.assertIn(f"כולל {rtl_wrap.LRI}DFACE/SOLID{rtl_wrap.PDI}", lines[2])
        self.assertIn(f"שכבות {rtl_wrap.LRI}Labels.{rtl_wrap.PDI}", lines[2])

    def test_preserves_hebrew_construct_around_codex_desktop_product_phrase(self) -> None:
        wrapped = rtl_wrap.wrap_document(
            "חלון ההקלדה עדיין שייך ל־Codex Desktop עצמו, אבל patch לא רשמי לא כדאי כרגע."
        )

        self.assertTrue(wrapped.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"))
        self.assertTrue(wrapped.endswith(rtl_wrap.PDF))
        self.assertIn(f"ל־{rtl_wrap.LRI}Codex{rtl_wrap.NBSP}Desktop{rtl_wrap.PDI} עצמו", wrapped)
        self.assertIn(f"{rtl_wrap.LRI}patch{rtl_wrap.PDI} לא רשמי", wrapped)
        self.assertNotIn("חלוןCodex", readable(wrapped))

    def test_can_disable_paragraph_isolation(self) -> None:
        wrapped = rtl_wrap.wrap_document(
            "היום דיברנו על design system",
            isolate_rtl_paragraphs=False,
        )

        self.assertFalse(wrapped.startswith(rtl_wrap.RLI))
        self.assertFalse(wrapped.startswith(rtl_wrap.RLE))
        self.assertTrue(wrapped.startswith(rtl_wrap.RLM))
        self.assertIn(f"{rtl_wrap.LRI}design{rtl_wrap.NBSP}system{rtl_wrap.PDI}", wrapped)

    def test_can_disable_right_alignment_for_hebrew_only_lines(self) -> None:
        wrapped = rtl_wrap.wrap_document("שורה עברית בלבד", right_align_rtl_text=False)

        self.assertEqual(wrapped, "שורה עברית בלבד")

    def test_keeps_fenced_code_blocks_unchanged(self) -> None:
        text = "לפני\n```bash\nnpm run dev\n```\nאחרי OpenAI API\n"

        wrapped = rtl_wrap.wrap_document(text)

        self.assertIn("```bash\nnpm run dev\n```", wrapped)
        self.assertIn(f"{rtl_wrap.LRI}OpenAI{rtl_wrap.NBSP}API{rtl_wrap.PDI}", wrapped)

    def test_wraps_inline_code_without_changing_code_contents(self) -> None:
        wrapped = rtl_wrap.wrap_document("צריך להריץ `npm run dev` ואז להמשיך")

        self.assertIn(f"{rtl_wrap.LRI}`npm run dev`{rtl_wrap.PDI}", wrapped)
        self.assertIn("npm run dev", wrapped)
        self.assertNotIn(f"npm{rtl_wrap.NBSP}run{rtl_wrap.NBSP}dev", wrapped)

    def test_adds_rtl_mark_when_mixed_line_starts_with_ltr(self) -> None:
        wrapped = rtl_wrap.wrap_document("URLs: הנה טקסט עם English")
        normalized = readable(wrapped)

        self.assertTrue(wrapped.startswith(rtl_wrap.RLM))
        self.assertTrue(wrapped.startswith(f"{rtl_wrap.RLM}{rtl_wrap.RLE}"))
        self.assertTrue(wrapped.endswith(rtl_wrap.PDF))
        self.assertIn(f"{rtl_wrap.LRI}URLs:{rtl_wrap.PDI}", normalized)
        self.assertIn(f"{rtl_wrap.LRI}English{rtl_wrap.PDI}", wrapped)

    def test_keep_spaces_option_preserves_ascii_spaces_inside_ltr_runs(self) -> None:
        wrapped = rtl_wrap.wrap_document("צריך להריץ npm run dev", keep_ltr_spaces=True)

        self.assertIn(f"{rtl_wrap.LRI}npm run dev{rtl_wrap.PDI}", wrapped)

    def test_word_joiners_protect_query_without_locking_entire_url(self) -> None:
        wrapped = rtl_wrap.wrap_document("אפשר לפתוח את https://example.com/docs?lang=en")

        self.assertIn(f"?{rtl_wrap.WJ}lang={rtl_wrap.WJ}en", wrapped)
        self.assertNotIn(f"https:{rtl_wrap.WJ}/{rtl_wrap.WJ}/", wrapped)
        self.assertNotIn(f"example.{rtl_wrap.WJ}com", wrapped)

    def test_paths_with_spaces_can_wrap_at_spaces(self) -> None:
        wrapped = rtl_wrap.wrap_document("הנתיב הוא /Users/me/rtl plugin codex")
        normalized = wrapped.replace(rtl_wrap.ZWSP, "")

        self.assertIn(f"{rtl_wrap.LRI}/Users/me/rtl plugin codex{rtl_wrap.PDI}", normalized)
        self.assertIn(f"rtl {rtl_wrap.ZWSP}plugin", wrapped)
        self.assertNotIn(f"rtl{rtl_wrap.NBSP}plugin", wrapped)

    def test_cli_treats_long_multiline_argument_as_text_not_path(self) -> None:
        text = (
            "לא, זה לא תקין מבחינת RTL.\n"
            "הקובץ DXF נטען, אבל DFACE/SOLID עדיין דורש בדיקה לפני build 3.\n"
            "מונחים כמו CAD/CAM ו-ANSI/Latin-1 צריכים להישאר בתוך משפט עברי רגיל."
        )

        result = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), text],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertIn(f"{rtl_wrap.LRI}RTL.{rtl_wrap.PDI}", result.stdout)
        self.assertIn(f"{rtl_wrap.LRI}DFACE/SOLID{rtl_wrap.PDI}", result.stdout)


if __name__ == "__main__":
    unittest.main()
