#!/usr/bin/env python3
"""Right-align RTL prose and wrap LTR fragments with Unicode bidi isolates.

The script preserves fenced code blocks and inline code contents. It is meant for
human-readable prose, not source files or structured data.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

LRI = "\u2066"
RLI = "\u2067"
FSI = "\u2068"
PDI = "\u2069"
RLM = "\u200f"
RLE = "\u202b"
PDF = "\u202c"
NBSP = "\u00a0"
WJ = "\u2060"
ZWSP = "\u200b"

URL = r"https?://[^\s<>()\[\]{}\"']+"
EMAIL = r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"
PATH = r"(?:~|/)[A-Za-z0-9._:+@%=\-]+(?:/[A-Za-z0-9._:+@%=\-]+)*"
FLAG = r"(?<![\u0590-\u05FF])-{1,2}[A-Za-z0-9][A-Za-z0-9._:+/#@%&=?~,$'()\\-]*"
ISSUE = r"#[0-9]+"
NUMBER = r"[0-9]+[A-Za-z0-9._:\-]*,?"
WORD = r"[A-Za-z][A-Za-z0-9._:+#@%&=?~$'()\\-]*"
TOKEN = rf"(?:{URL}|{EMAIL}|{PATH}|{FLAG}|{ISSUE}|{NUMBER}|{WORD})"
RUN_SEPARATOR = r"(?:[ \t]+|[ \t]*[+&/][ \t]*)"
TRAILING_PUNCTUATION = r"(?:[,;:!?]+)?"
LTR_RUN_RE = re.compile(
    rf"(?<![{LRI}{RLI}{FSI}])({TOKEN}(?:{RUN_SEPARATOR}{TOKEN})*{TRAILING_PUNCTUATION})"
)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
MARKDOWN_PREFIX_RES = (
    re.compile(r"^([ \t]{0,3}>[ \t]?)(.*)$"),
    re.compile(r"^([ \t]{0,3}#{1,6}[ \t]+)(.+)$"),
    re.compile(r"^([ \t]{0,3}(?:[-+*]|\d{1,9}[.)])[ \t]+\[[ xX]\][ \t]+)(.*)$"),
    re.compile(r"^([ \t]{0,3}(?:[-+*]|\d{1,9}[.)])[ \t]+)(.+)$"),
)
SPECIAL_SPAN_RE = re.compile(
    rf"[{LRI}{RLI}{FSI}][^{PDI}]*{PDI}|`+.*?`+|!?\[[^\]\n]*\]\([^\)\n]+\)"
)
RTL_SCRIPT_RE = re.compile(
    r"[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]"
)
HEBREW_RE = RTL_SCRIPT_RE


def wrap_ltr_runs(text: str, *, keep_ltr_spaces: bool = False) -> str:
    parts: list[str] = []
    last = 0

    for match in SPECIAL_SPAN_RE.finditer(text):
        parts.append(_wrap_plain_segment(text[last : match.start()], keep_ltr_spaces=keep_ltr_spaces))
        special_span = match.group(0)
        if special_span[0] in {LRI, RLI, FSI}:
            parts.append(special_span)
        elif _contains_ltr(special_span):
            parts.append(f"{LRI}{special_span}{PDI}")
        else:
            parts.append(special_span)
        last = match.end()

    parts.append(_wrap_plain_segment(text[last:], keep_ltr_spaces=keep_ltr_spaces))
    return "".join(parts)


def wrap_document(
    text: str,
    *,
    keep_ltr_spaces: bool = False,
    add_rtl_mark: bool = True,
    isolate_rtl_paragraphs: bool = True,
    right_align_rtl_text: bool = True,
) -> str:
    lines = text.splitlines(keepends=True)
    in_fence = False
    output: list[str] = []

    for line in lines:
        if FENCE_RE.match(line):
            output.append(line)
            in_fence = not in_fence
            continue
        if in_fence:
            output.append(line)
            continue

        body, newline = _split_newline(line)
        if _is_wrapped_isolate(body):
            output.append(line)
            continue

        wrapped = _wrap_line_body(
            body,
            keep_ltr_spaces=keep_ltr_spaces,
            add_rtl_mark=add_rtl_mark,
            isolate_rtl_paragraphs=isolate_rtl_paragraphs,
            right_align_rtl_text=right_align_rtl_text,
        )
        output.append(f"{wrapped}{newline}")

    return "".join(output)


def _wrap_line_body(
    body: str,
    *,
    keep_ltr_spaces: bool,
    add_rtl_mark: bool,
    isolate_rtl_paragraphs: bool,
    right_align_rtl_text: bool,
) -> str:
    prefix, content = _split_markdown_prefix(body)
    if _is_wrapped_isolate(content):
        return body

    wrapped = wrap_ltr_runs(content, keep_ltr_spaces=keep_ltr_spaces)
    if isolate_rtl_paragraphs and _needs_rtl_paragraph_isolate(
        wrapped,
        right_align_rtl_text=right_align_rtl_text,
    ):
        wrapped = f"{RLE}{wrapped}{PDF}"
    if add_rtl_mark and _needs_leading_rtl_mark(
        wrapped,
        right_align_rtl_text=right_align_rtl_text,
    ):
        wrapped = f"{RLM}{wrapped}"
    return f"{prefix}{wrapped}"


def _wrap_plain_segment(segment: str, *, keep_ltr_spaces: bool) -> str:
    return LTR_RUN_RE.sub(lambda match: _wrap_match(match, keep_ltr_spaces=keep_ltr_spaces), segment)


def _wrap_match(match: re.Match[str], *, keep_ltr_spaces: bool) -> str:
    value = match.group(1)
    if value.endswith(PDI):
        return value
    if not keep_ltr_spaces:
        value = _make_ltr_run_unbreakable(value)
    return f"{LRI}{value}{PDI}"


def _contains_ltr(value: str) -> bool:
    return any(("A" <= char <= "Z") or ("a" <= char <= "z") for char in value)


def _make_ltr_run_unbreakable(value: str) -> str:
    if "/" in value:
        value = re.sub(r"[ \t]+", lambda match: f"{match.group(0)}{ZWSP}", value)
    else:
        value = re.sub(r"[ \t]+", NBSP, value)
    return re.sub(r"([?=&#])", rf"\1{WJ}", value)


def _split_newline(line: str) -> tuple[str, str]:
    body = line.rstrip("\r\n")
    return body, line[len(body) :]


def _split_markdown_prefix(value: str) -> tuple[str, str]:
    prefix_parts: list[str] = []
    rest = value

    while rest:
        for pattern in MARKDOWN_PREFIX_RES:
            match = pattern.match(rest)
            if match:
                prefix_parts.append(match.group(1))
                rest = match.group(2)
                break
        else:
            break

    return "".join(prefix_parts), rest


def _needs_leading_rtl_mark(line: str, *, right_align_rtl_text: bool) -> bool:
    return HEBREW_RE.search(line) is not None and (right_align_rtl_text or _contains_ltr(line))


def _needs_rtl_paragraph_isolate(line: str, *, right_align_rtl_text: bool) -> bool:
    return HEBREW_RE.search(line) is not None and (right_align_rtl_text or _contains_ltr(line))


def _is_wrapped_isolate(value: str) -> bool:
    stripped = value.strip()
    if stripped.startswith(RLM):
        stripped = stripped[len(RLM) :].lstrip()
    if len(stripped) >= 2 and stripped[0] == RLE and stripped[-1] == PDF:
        return True
    return len(stripped) >= 2 and stripped[0] in {LRI, RLI, FSI} and stripped[-1] == PDI


def _looks_like_file_path(value: str) -> bool:
    if "\n" in value or "\r" in value:
        return False
    if len(value) > 240:
        return False
    if RTL_SCRIPT_RE.search(value) and "/" not in value:
        return False
    return True


def _first_strong_direction(value: str) -> str | None:
    for char in value:
        if RTL_SCRIPT_RE.search(char):
            return "rtl"
        if ("A" <= char <= "Z") or ("a" <= char <= "z"):
            return "ltr"
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="Text or path to a UTF-8 text file. Reads stdin when omitted.")
    parser.add_argument("-i", "--in-place", action="store_true", help="Rewrite the input file in place.")
    parser.add_argument(
        "--keep-spaces",
        action="store_true",
        help="Keep ordinary spaces inside wrapped LTR runs instead of using non-breaking spaces.",
    )
    parser.add_argument(
        "--no-rtl-mark",
        action="store_true",
        help="Do not add a leading RTL mark to mixed lines that start with LTR text.",
    )
    parser.add_argument(
        "--no-paragraph-isolate",
        action="store_true",
        help="Do not wrap mixed RTL/LTR prose lines with an RTL paragraph isolate.",
    )
    parser.add_argument(
        "--no-right-align",
        action="store_true",
        help="Do not force an RTL base direction for Hebrew-only prose lines.",
    )
    args = parser.parse_args()

    source_path: Path | None = None
    if args.input is None:
        original = sys.stdin.read()
    else:
        candidate = Path(args.input)
        if _looks_like_file_path(args.input) and candidate.exists():
            source_path = candidate
            original = candidate.read_text(encoding="utf-8")
        else:
            original = args.input

    wrapped = wrap_document(
        original,
        keep_ltr_spaces=args.keep_spaces,
        add_rtl_mark=not args.no_rtl_mark,
        isolate_rtl_paragraphs=not args.no_paragraph_isolate,
        right_align_rtl_text=not args.no_right_align,
    )

    if args.in_place:
        if source_path is None:
            parser.error("--in-place requires a file path input")
        source_path.write_text(wrapped, encoding="utf-8")
    else:
        sys.stdout.write(wrapped)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
