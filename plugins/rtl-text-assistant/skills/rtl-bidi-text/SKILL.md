---
name: rtl-bidi-text
description: Mandatory when the assistant is about to write, rewrite, review, or format Hebrew, Arabic, or other RTL chat text in Cursor that needs right-aligned layout, right-side bullets, or embedded English, ASCII product names, commands, code identifiers, file paths, URLs, issue numbers, model names, plugin names, version strings, or status labels. Also use when the user asks to fix mixed Hebrew-English readability or directionality. In Hebrew commentary, mention this as "תוסף הכיווניות" and never wrap the skill name in Markdown backticks.
---

# RTL Bidi Text

Use this skill whenever the primary prose language is Hebrew, Arabic, or another RTL language and the assistant-authored text needs right-aligned layout, right-side bullets, or includes LTR fragments such as English, code identifiers, paths, URLs, package names, model names, issue IDs, command names, plugin names, version strings, or install states. This applies even when the user did not explicitly ask for bidi cleanup; any Hebrew or RTL Cursor chat answer with mixed LTR content must pass these rules before it is sent, and RTL-only prose lines should still receive an RTL base direction when they are part of formatted chat output.

The goal is readable right-aligned RTL prose without changing the user's wording or separating English unnecessarily. Keep English inline when that is the natural wording, and use Unicode bidi isolates so words, punctuation, and nearby Hebrew remain in the right visual order.

## Core Rule

For Hebrew/RTL prose, give the line an RTL base direction first, then isolate any LTR fragments:

- Wrap every Hebrew/RTL paragraph or prose line with a leading RLM `U+200F` plus RTL embedding RLE `U+202B` and PDF `U+202C` so text is right-aligned and the paragraph base direction stays RTL even in Codex Desktop surfaces that do not reliably honor paragraph isolates.
- Apply the same RTL base direction to Hebrew-only lines, not only mixed Hebrew-English lines. This keeps ordinary Hebrew status text, headings, and short bullets aligned right.
- For Markdown lists and headings, keep the Markdown marker at the start of the source line and apply the RTL controls to the item or heading text after the marker. This preserves Markdown parsing while helping bullets appear on the right, with the item text to their left, in surfaces that honor text direction.
- Use LRI `U+2066` before a clearly LTR fragment.
- Use PDI `U+2069` after it.
- Wrap the full phrase, not each word: `OpenAI API`, `npm run dev`, `Package.swift`, `GPT-5`, `https://example.com`.
- Include punctuation that belongs to the LTR fragment, such as dots, slashes, hyphens, colons, flags, versions, and URL query punctuation.
- Keep LTR fragments visually together. For prose output, use non-breaking spaces inside isolated multi-word LTR phrases, and use WJ `U+2060` around URL query punctuation such as `?`, `=`, `&`, and `#` when a line break would split query parameters awkwardly. Avoid locking every slash or dot in long URLs/paths, because that can cause horizontal overflow.
- For paths that contain spaces, keep the ordinary spaces and add ZWSP `U+200B` after those spaces so the renderer can wrap at directory or filename word boundaries instead of splitting a word in the middle.
- Add the leading RLM for every mixed Hebrew/LTR prose line, not only when the first visible word is LTR. This prevents diagnostic lines such as `לא, זה עדיין לא תקין מבחינת RTL.` from being displayed as if `RTL.` owns the beginning of the line.
- Add the leading RLM for Hebrew-only prose lines too when the goal is Codex chat output, because the user-facing layout should be right-aligned throughout the answer.

## What To Protect

Protect these when they appear inside RTL prose:

- Product and API names: `Codex`, `OpenAI API`, `GitHub Actions`, `GPT-5`.
- Commands and flags: `npm run dev`, `swift test`, `--scratch-path`.
- Filenames and paths: `README.md`, `Package.swift`, `/Users/name/project`.
- Market, finance, and trend tokens: `BTC/USD`, `ETH/ILS`, `USD/ILS`, `Apple`, `SpaceX`, `Sleep Number`, `Chapter 11`, `Google Trends`.
- URLs and emails.
- Issue, PR, and version identifiers: `#123`, `PR #45`, `v1.2.0`.
- Mixed English-number phrases: `June 14, 2026`, `Node.js 22`.

## Markdown And Code

- Do not insert bidi controls inside fenced code blocks, JSON, YAML, shell scripts, or other machine-readable blocks.
- Do not insert controls inside copyable command text.
- Do not use Markdown backticks as a visual workaround for English words in Hebrew prose. In Codex chat, backticks become inline code chips, and those chips often break Hebrew word order.
- Use inline code only when the value is semantically code and must stay inline. If punctuation still renders incorrectly, place LRI before the opening backtick and PDI after the closing backtick, leaving the code contents untouched.
- For command lines, paths, versions, plugin names, package names, and cache IDs, prefer a Hebrew label followed by a separate plain line or fenced code block.
- For several LTR fragments in one sentence, consider splitting into bullets or separate lines instead of overusing invisible controls.
- Do not replace spaces inside inline code spans, fenced code blocks, JSON, YAML, shell scripts, or copyable command blocks.

## Codex Chat Output

The Codex app renders Markdown links, inline code, and file links as separate UI chips. For normal plain-text English words inside Hebrew prose, keep them inline and protect them with bidi isolates. Do not avoid English just to dodge directionality problems; solve the directionality with Unicode isolates.

- These rules apply to commentary updates and final answers. When announcing this skill in Hebrew, say "תוסף הכיווניות" or "בדיקת הכיווניות", not the ASCII skill name, and do not wrap the skill name in Markdown backticks.
- Treat this as a send-time checklist for every Hebrew answer that contains English, digits mixed with English, plugin selectors, version strings, commands, paths, or install states. Do not rely on plugin installation status alone; the assistant must actually shape the response safely.
- Apply this checklist to progress updates, not only final answers. Short working notes often contain product names, build tools, file types, or status labels, and those are exactly where Codex Desktop can visually attach English to nearby Hebrew.
- Right-align every Hebrew/RTL prose line, including Hebrew-only lines. In Markdown list items, keep the list marker valid and place the invisible RTL direction controls at the beginning of the item text.
- Hebrew bullets should visually sit on the right, with the item text to their left. If a renderer ignores Markdown list direction, use short plain bullet lines with the bullet character inside the RTL text instead of relying on UI-generated list markers.
- Before sending any Hebrew assistant-authored line with Latin text, either run the text through the available `fix_rtl_text` tool or manually apply the same output shape: simple Hebrew prose, isolated English fragments, and separate technical values when a chip or long command would be involved.
- If a sentence would contain three or more LTR fragments, split it into shorter sentences or use separated labels. Do this especially for build/test status lines that mention values such as `Xcode`, `SwiftPM`, `sandbox-exec`, `DXF`, `DFACE/SOLID`, `Labels`, or long environment commands.
- For screenshot-style progress updates that mention several app, platform, file, folder, or version names in one thought, split the update before adding bidi controls. This includes values such as `macOS`, `iPad/iPhone`, `README.md`, `Applications`, `Beez`, `Codex Desktop`, and plugin names. Do not write one long Hebrew sentence that contains many of these tokens; use a short Hebrew sentence plus separate labels or shorter wrapped lines.
- For morning-brief, market, crypto, FX, and trend output, do not combine Hebrew labels, LTR tickers, prices, percentages, timestamps, and sources in one bullet with pipe separators. Use short Hebrew labels and put technical values on separate lines. This includes `BTC/USD`, `BTC/ILS`, `ETH/USD`, `ETH/ILS`, `USD/ILS`, `+1.0%`, `24h`, `Google Trends`, company names, and trend names such as `Chapter 11`.
- Do not mention raw shell invocations, environment-variable assignments, or command output inside a Hebrew sentence. Say what happened in Hebrew, then put the ASCII command or status on its own line or in an ASCII-only fenced block only when the user needs to copy or inspect it.
- If the answer mentions a plugin selector, package name, version, command, path, or install state, do not place it as an inline Markdown code chip inside a Hebrew sentence. Put a Hebrew label on its own line, then put the ASCII value on its own plain line or in an ASCII-only fenced block.
- Installation-status answers should use separated fields. Do not write a Hebrew sentence shaped like `מציג את rtl-text-assistant@personal כ-installed, enabled` or `הגרסה היא 0.1.0+codex...` with inline chips. Use labels such as `תוסף פעיל:`, `מצב התקנה:`, and `גרסה פעילה:` followed by separated ASCII-only values.
- When answering whether a plugin works, distinguish between "installed/enabled" and "the current answer was rendered correctly". A plugin can be installed while the assistant-authored response still fails if these output-shape rules were not applied.
- Before sending a Hebrew Codex chat answer, scan the final text for mixed Hebrew/LTR labels and sentences. If a line contains both Hebrew and Latin characters, apply the same wrapping that `scripts/rtl_wrap.py` would apply: the whole line gets invisible RTL paragraph embedding, and each Latin token gets invisible LTR isolation. Do this in the actual final text, not only in explanation.
- When testing this skill, include a multi-line Hebrew answer with English terms on several lines. Verify every Hebrew/RTL prose line starts with RTL paragraph embedding, every English term has LTR isolation, and Hebrew-only lines are right-aligned too. Do not treat a single-line sample as sufficient.
- When reviewing whether a screenshot or answer is RTL-correct, the review text itself must also pass the same RTL rules. Diagnostic lines such as `לא, זה עדיין לא תקין מבחינת RTL.` and `הקובץ DXF נטען, אבל DFACE/SOLID עדיין דורש בדיקה לפני build 3.` must be emitted with invisible bidi isolation in the final answer.
- Keep ordinary English terms inline when they belong in the sentence, such as product names, role names, or phrases like `design system`, `workflow`, and `user experience`.
- Translate generic Codex and software nouns only when Hebrew is clearly the more natural wording and the English word is not part of the user's phrase, a product term, or a file/type name. Never translate English away as a workaround for bidi rendering.
- Preserve natural Hebrew word order around Latin acronyms and product tokens. Put the Hebrew noun first, the Latin token second, and Hebrew adjectives after the phrase: `קובץ ZIP חדש`, `גרסת Codex חדשה`, `פקודת npm תקינה`. Never write machine-translated order such as `חדש ZIP קובץ`.
- In Codex chat labels, mixed Hebrew/LTR labels are allowed and often necessary. Wrap the whole label with invisible paragraph isolates and each Latin acronym or token with invisible LTR isolates. The user-facing text should still look like the natural phrase `קובץ ZIP חדש:`.
- Do not show bidi control names such as `RLI`, `LRI`, `PDI`, `RLM`, `WJ`, or `ZWSP` in normal user-facing answers. They are implementation details. Mention them only when the user explicitly asks to debug Unicode internals.
- If you need to report a bidi verification result, say in prose that invisible bidi isolation was applied and tested. Do not put pseudo-output that spells out bidi control names in a code block.
- Never put Markdown inline code chips inside Hebrew prose sentences. This includes test counts, versions, plugin names, commands, paths, filenames, package names, cache names, and CLI snippets.
- Do not put Hebrew text inside fenced code blocks in Codex chat. Fenced blocks are rendered LTR and can reverse Hebrew word order. Use fenced blocks only for ASCII-only values, commands, paths, versions, or machine-readable snippets.
- Avoid labels that combine Hebrew directly with English technical words, such as `בדיקות workspace`, `מתוך cache`, or `הוראות skill`. Prefer Hebrew labels, or put the English term on a separate line.
- Use plain text plus bidi isolates for short natural English words and phrases. Do not wrap ordinary English prose terms in backticks.
- Prefer layout for URLs, file paths, command lines, versions, plugin names, package names, cache names, or several adjacent technical values.
- Put copyable commands and long paths in fenced code blocks when the user is likely to copy them.
- Keep Markdown links on their own line with a short neutral label. Avoid Hebrew text immediately before or after the link on the same line.
- For Codex plugin handoff links, keep each link on its own line and avoid extra Hebrew punctuation next to the link.
- When reporting tests or versions, keep Hebrew labels outside fenced blocks. Put only ASCII-only values inside fenced blocks:

גרסה פעילה:

```text
0.1.0+codex.20260614005619
```

בדיקות:
15 מתוך 15 עברו

Avoid this only when the LTR value is a technical chip, command, path, or version:

The version is `0.1.0+codex...` and tests `8/8` passed.

Plain English phrases in prose do not need this separation. Keep them inline and isolate them correctly.

Avoid this in Codex chat because the chips visually merge with Hebrew words:

בדיקות workspace: `10/10` עברו.
מציג את `rtl-text-assistant@personal` כ-`installed, enabled`.
הוראות ה-skill החדשות נטענו.
כדי לפתוח thread חדש.
יצרתי ZIP חדש.
חדש ZIP קובץ:
פלט שמציג שמות של תווי bidi במקום את הטקסט הסופי.
הגרסה הפעילה היא `0.1.0+codex.20260614201002`, אז הכל תקין.
כדי לבדוק תפתח `thread` חדש ותכתוב `Codex` בעברית.

Prefer this shape:

בדיקות בסביבת העבודה:
10 מתוך 10 עברו.

תוסף פעיל:
rtl-text-assistant@personal

מצב התוסף:
```text
installed, enabled
```

גרסה פעילה:
```text
0.1.0+codex.20260614201002
```

הוראות התוסף החדשות נטענו.
כדי לפתוח שיחה חדשה.
יצרתי קובץ ZIP חדש.
קובץ ZIP חדש:
קובץ ZIP מתוקן:

rtl-text-assistant-fixed-0.1.0-codex.20260614072700.zip

בדיקת כיווניות:
הטקסט נשמר עם תווי בידוד בלתי נראים.

## Codex Desktop Response Shape

When answering in Codex Desktop, prioritize renderer-safe layout before adding Unicode controls. Apply these rules in order:

1. Do not put Hebrew prose inside fenced code blocks. Use fenced code blocks only for ASCII-only commands, versions, paths, plugin selectors, machine-readable snippets, or terminal output. If a sample includes Hebrew, keep it as normal prose and isolate only the LTR fragments.
2. Do not put Markdown inline code chips inside Hebrew sentences. Avoid chips for plugin names, versions, commands, paths, filenames, package names, cache names, test counts, or tool names when they sit beside Hebrew words. If the value is technical, put it on its own line or in an ASCII-only fenced block.
3. For technical values, separate the Hebrew label from the LTR value. Use a short Hebrew label line, then an ASCII-only line or fenced block. This applies to command names, URLs, file paths, versions, plugin selectors, MCP tool names, and install states.
4. Keep Hebrew/RTL text right-aligned across the whole answer. For Markdown bullets, preserve the list marker and apply RTL direction to the item text so the bullet can render on the right and the text sits to its left.
5. For progress and status updates, keep each sentence short. A good update has at most one or two inline LTR product/file/type names. If a line needs more, split it before sending.
6. In assistant commentary and final answers, prefer ordinary Hebrew prose with natural word order. Use English inline only when it is a product name or natural term, and isolate it. Do not write squeezed forms such as `גםMCP`, `cacheמתוך`, `Codex.`, `חלוןCodex Desktop`, or `התוסף ב-`.
   - When a Hebrew construct noun precedes an English product phrase, use a Hebrew connector and isolate the full product phrase. Prefer `חלון ההקלדה של Codex Desktop` or `אפליקציית Codex Desktop`; never allow `חלוןCodex Desktop`.
   - Generic English words such as `patch` should be translated when they are not product terms or user-required terms. Prefer `תיקון מקומי לא רשמי`; if the English word must remain, isolate it.
7. Codex Desktop UI cards are outside the assistant text stream. File cards, change summaries, buttons, review panels, and code-block chrome cannot be fixed by this plugin. When those UI elements render poorly, say that this requires a Codex Desktop renderer fix, and keep the assistant-authored text around them simple and separated.

For screenshot-style regressions where Hebrew progress text contains build tools and file formats, avoid this shape:

התחלתי עם Computer Use ואז אריץ XcodeTest כי SwiftPM דרך sandbox-exec נכשל, ובודק DXF/DFACE/SOLID לפני build 3.

Also avoid this shape:

ויש גם שם תצוגה נפרד לגרסאות, macOS, שמגיע כנראה מקובץ האריזה של אפליקציית iPad/iPhone.
לכן אוסיף מנגנון README. יש רק הוראות ידניות ב־Applications וכשמייצרים אותו Beez ברור שמייצר חבילת אפליקציה בשם.

Prefer this shape:

התחלתי בבדיקת ממשק מהירה.
בדיקת בנייה תורץ בנפרד.
כל מונח טכני נשאר מבודד בתוך המשפט, או עובר לשורה משלו כשהוא ארוך.

For app/package progress notes, prefer this shape:

בדקתי את תרחיש התצוגה.
מערכות:
macOS
iPad/iPhone
קובץ שנבדק:
README.md
תיקיית יישומים:
Applications
שם אפליקציה לדוגמה:
Beez

For market and trend briefs, avoid this shape:

BTC/USD: 64,242.50 | שינוי 24ש: +1.0% | שעת שליפה: כעת
BTC/ILS: 188,706.52 | שינוי 24ש: +1.0% | USD/ILS ו-BTC/USD שווי מחושב לפי
מאומת בחדשות. שיתוף הפעולה האפשרי בייצור שבבים בארה"ב דוחף עניין חזק גם בשווקים וגם בחיפוש: Apple-אינטל

Prefer this shape:

צמד:
BTC/USD
מחיר:
64,242.50
שינוי ב-24 שעות:
+1.0%
שעת שליפה:
כעת

צמד:
BTC/ILS
מחיר:
188,706.52
חישוב:
BTC/USD
USD/ILS

נושא:
Apple
הסבר:
שיתוף פעולה אפשרי בתחום השבבים דוחף עניין חזק בשווקים ובחיפוש.

מקור מגמה:
Google Trends

Bad Codex Desktop answer shape:

בדיקות בתוך בלוק קוד שמכיל עברית.
מקבל טקסט עברי עם `fix_rtl_text`, גםMCP מתוך cache ומחזיר `npm run dev` ו-URL.
התקנתי מחדש את התוסף ב-Codex כגרסה:
חלוןCodex Desktop וה־patch לא חלק מהתוסף.

Better Codex Desktop answer shape:

בדיקות:
20 מתוך 20 עברו.

כלי התיקון:
```text
fix_rtl_text
```

גרסה פעילה:
```text
0.1.0+codex.20260614193333
```

מצב התקנה:
```text
installed, enabled
```

הטקסט של העוזר נשמר פשוט ומופרד מערכים טכניים. רכיבי ממשק כמו כרטיסי קבצים, כפתורי פעולה ורשימות שינוי אינם עוברים דרך התוסף.
חלון ההקלדה של Codex Desktop הוא רכיב של האפליקציה עצמה.
זה תיקון מקומי לא רשמי, ולכן עדיף להשאיר את האפליקציה כפי שהיא אם הפלט כבר נראה תקין.

## Rewriting Existing Text

When the user asks to "fix", "tidy", "make readable", "סדר כיווניות", or similar:

1. Preserve the exact words unless the user also asks for editing.
2. Add isolates only around LTR fragments that need protection.
3. Avoid wrapping ordinary Hebrew punctuation.
4. Keep Markdown links, code blocks, and tables valid.
5. If invisible controls could be surprising, briefly mention that the text contains invisible bidi isolate characters.

## Visible Fallback

If a surface strips bidi controls or the text is still confusing, use layout:

- Put commands, paths, and URLs on their own line or in a fenced code block.
- Use short bullets.
- Keep one major LTR fragment per line when possible.
- Avoid long Hebrew sentences that contain several English phrases and numbers.
