#!/usr/bin/env python3
"""MCP server exposing RTL text formatting tools."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

SERVER_NAME = "RTL Text Assistant MCP"
TOOL_NAME = "fix_rtl_text"
JSONRPC = "2.0"

METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
RTL_WRAP_PATH = PLUGIN_ROOT / "scripts" / "rtl_wrap.py"
SPEC = importlib.util.spec_from_file_location("rtl_wrap", RTL_WRAP_PATH)
rtl_wrap = importlib.util.module_from_spec(SPEC)
assert SPEC is not None and SPEC.loader is not None
SPEC.loader.exec_module(rtl_wrap)


def send(message: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def send_result(request_id: Any, result: dict[str, Any]) -> None:
    send({"jsonrpc": JSONRPC, "id": request_id, "result": result})


def send_error(request_id: Any, code: int, message: str) -> None:
    send({"jsonrpc": JSONRPC, "id": request_id, "error": {"code": code, "message": message}})


def require_bool(value: Any, name: str, default: bool) -> bool:
    if value is None:
        return default
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be a boolean.")
    return value


def handle_initialize(request_id: Any, params: dict[str, Any] | None) -> None:
    protocol_version = (params or {}).get("protocolVersion", "2025-11-25")
    send_result(
        request_id,
        {
            "protocolVersion": protocol_version,
            "capabilities": {"tools": {}},
            "serverInfo": {
                "name": SERVER_NAME,
                "version": "0.1.0",
            },
            "instructions": (
                "Use fix_rtl_text before every Hebrew/RTL assistant-authored chat message "
                "that contains English, code, URLs, paths, version strings, status labels, "
                "build tools, file types, or command output. This applies to progress "
                "updates and final answers, not only explicit user requests. For progress "
                "updates with several app, platform, file, folder, or version names, split "
                "the Hebrew text into shorter lines or separated labels before sending. "
                "The formatter also gives every Hebrew/RTL prose line an RTL base direction "
                "for right-aligned text and keeps Markdown list item text under that direction "
                "so bullets can render on the right in surfaces that honor text direction. "
                "For market, crypto, FX, and trend bullets, avoid pipe-separated mixed "
                "Hebrew/LTR lines and use separate Hebrew labels for tickers, prices, "
                "percentages, timestamps, and sources."
            ),
        },
    )


def handle_tools_list(request_id: Any) -> None:
    send_result(
        request_id,
        {
            "tools": [
                {
                    "name": TOOL_NAME,
                    "title": "Fix RTL Text",
                    "description": (
                        "Return Hebrew/RTL prose with invisible Unicode bidi isolation around "
                        "English, code identifiers, URLs, paths, versions, and other LTR fragments. "
                        "Right-aligns Hebrew/RTL prose lines by default and preserves Markdown "
                        "list markers while applying RTL direction to the item text. "
                        "Use this before sending Hebrew progress updates or final answers that "
                        "mention tools such as Xcode, SwiftPM, sandbox-exec, DXF, DFACE/SOLID, "
                        "macOS, iPad/iPhone, README.md, Applications, Beez, or other technical values. "
                        "For market and trend output, keep tickers such as BTC/USD and source names "
                        "such as Google Trends in separate labeled lines when the surrounding prose is Hebrew. "
                        "Preserves fenced code blocks and copyable code contents."
                    ),
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The human-readable text to format for RTL display.",
                            },
                            "keepSpaces": {
                                "type": "boolean",
                                "description": (
                                    "Keep ordinary spaces inside isolated LTR phrases instead of "
                                    "using non-breaking spaces."
                                ),
                                "default": False,
                            },
                            "addRtlMark": {
                                "type": "boolean",
                                "description": "Add a leading RTL mark to mixed RTL/LTR prose lines.",
                                "default": True,
                            },
                            "isolateRtlParagraphs": {
                                "type": "boolean",
                                "description": "Wrap mixed RTL/LTR prose lines with RTL embedding controls.",
                                "default": True,
                            },
                            "rightAlignRtlText": {
                                "type": "boolean",
                                "description": (
                                    "Force Hebrew/RTL prose lines, including Markdown list item text, "
                                    "to use an RTL base direction for right alignment."
                                ),
                                "default": True,
                            },
                        },
                        "required": ["text"],
                    },
                    "annotations": {
                        "readOnlyHint": True,
                        "destructiveHint": False,
                        "idempotentHint": True,
                        "openWorldHint": False,
                    },
                }
            ],
        },
    )


def handle_tool_call(request_id: Any, params: dict[str, Any] | None) -> None:
    if not isinstance(params, dict) or params.get("name") != TOOL_NAME:
        send_error(request_id, INVALID_PARAMS, f"Unknown tool: {(params or {}).get('name', '')}")
        return

    arguments = params.get("arguments") or {}
    if not isinstance(arguments, dict):
        send_error(request_id, INVALID_PARAMS, "arguments must be an object.")
        return

    text = arguments.get("text")
    if not isinstance(text, str):
        send_error(request_id, INVALID_PARAMS, "text must be a string.")
        return

    try:
        wrapped = rtl_wrap.wrap_document(
            text,
            keep_ltr_spaces=require_bool(arguments.get("keepSpaces"), "keepSpaces", False),
            add_rtl_mark=require_bool(arguments.get("addRtlMark"), "addRtlMark", True),
            isolate_rtl_paragraphs=require_bool(
                arguments.get("isolateRtlParagraphs"),
                "isolateRtlParagraphs",
                True,
            ),
            right_align_rtl_text=require_bool(
                arguments.get("rightAlignRtlText"),
                "rightAlignRtlText",
                True,
            ),
        )
    except ValueError as error:
        send_error(request_id, INVALID_PARAMS, str(error))
        return

    send_result(
        request_id,
        {
            "content": [
                {
                    "type": "text",
                    "text": wrapped,
                }
            ],
            "structuredContent": {
                "text": wrapped,
                "changed": wrapped != text,
            },
        },
    )


def handle_request(message: dict[str, Any]) -> None:
    method = message.get("method")
    request_id = message.get("id")
    params = message.get("params")

    if method == "initialize":
        handle_initialize(request_id, params if isinstance(params, dict) else None)
        return
    if method == "ping":
        send_result(request_id, {})
        return
    if method == "tools/list":
        handle_tools_list(request_id)
        return
    if method == "tools/call":
        handle_tool_call(request_id, params if isinstance(params, dict) else None)
        return

    if request_id is not None:
        send_error(request_id, METHOD_NOT_FOUND, f"Method not found: {method}")


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(message, dict):
            handle_request(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
