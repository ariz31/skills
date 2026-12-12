#!/usr/bin/env python3
"""Deterministic psychometric and format auditor for MCQ deliverables.

Supports JSON manifests (.json), Text Mode (.txt), and HTML Mode (.html/.htm)
using only the Python 3 standard library.
"""

from __future__ import annotations

import argparse
from collections import Counter
from html import unescape
import json
import math
from pathlib import Path
import re
import sys
from typing import Any

RATIONALE_MARKERS: tuple[str, ...] = (
    " because ",
    " since ",
    " therefore ",
    " which means ",
    " which ensures ",
)

BANNED_PHRASE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("all of the above", re.compile(r"\ball\s+of\s+the\s+above\b", re.IGNORECASE)),
    ("none of the above", re.compile(r"\bnone\s+of\s+the\s+above\b", re.IGNORECASE)),
    ("both a and b", re.compile(r"\bboth\s+[a-e]\s+and\s+[a-e]\b", re.IGNORECASE)),
)

STRAY_MARKDOWN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("bold markers (**)", re.compile(r"\*\*")),
    ("fenced code block (```)", re.compile(r"```")),
    ("markdown heading (#)", re.compile(r"^#{1,6}\s", re.MULTILINE)),
)

STRAY_HTML_PATTERN = re.compile(r"<\s*(?:div|p|span|script)\b", re.IGNORECASE)
EXTERNAL_SCRIPT_PATTERN = re.compile(
    r"<script\b[^>]*\bsrc\s*=\s*[\"']https?://[^\"']+[\"']", re.IGNORECASE
)
EXTERNAL_LINK_PATTERN = re.compile(
    r"<link\b[^>]*\bhref\s*=\s*[\"']https?://[^\"']+[\"']", re.IGNORECASE
)
STUDENT_HTML_LEAK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "embedded answer key property",
        re.compile(
            r"""["'](?:key|answer_key|answerKey|correctAnswer|correct_answer)["']\s*:\s*["'][A-E]["']""",
            re.IGNORECASE,
        ),
    ),
    (
        "data-answer or data-key attribute",
        re.compile(r"""\bdata-(?:answer|key)\s*=\s*["'][A-E]["']""", re.IGNORECASE),
    ),
    (
        "embedded instructor_notes payload",
        re.compile(r"""["']instructor_notes["']\s*:\s*(?:\{|"[^"]+")""", re.IGNORECASE),
    ),
    (
        "instructor-notes or answer-key DOM element",
        re.compile(
            r"""\b(?:id|class)\s*=\s*["'][^"']*(?:instructor[-_]?notes|answer[-_]?key)[^"']*["']""",
            re.IGNORECASE,
        ),
    ),
    (
        "answer key or instructor notes heading",
        re.compile(r"\b(?:ANSWER\s+KEY\s+SUMMARY|INSTRUCTOR\s+NOTES)\b", re.IGNORECASE),
    ),
)


_GREEK_NAMES = r"(?:alpha|beta|gamma|delta|epsilon|varepsilon|zeta|eta|theta|iota|kappa|lambda|mu|nu|xi|omicron|pi|rho|sigma|tau|upsilon|phi|varphi|chi|psi|omega)"
_MATH_OPERAND = r"(?:[A-Za-zα-ωΑ-Ω](?:_[A-Za-z0-9]{1,4})?|(?:phi|eps|sig|sigma|tau)(?:_[A-Za-z0-9]{1,4})?|\d+(?:\.\d+)?)"
MATH_NOTATION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("spelled_greek", re.compile(
        rf"\b{_GREEK_NAMES}(?:_[A-Za-z0-9]+\b|\b(?=\s*(?:[=<>≤≥±×·/*^]|\b(?:equals|factor|strain|stress|ratio|limit|value|angle|coefficient)\b)))",
        re.IGNORECASE,
    )),
    ("ascii_sub_sup", re.compile(r"(?<!\w)(?:[A-Za-zα-ωΑ-Ω]|eps|phi|sig|tau)_[A-Za-z0-9]{1,4}(?!\w)", re.IGNORECASE)),
    ("ascii_sub_sup", re.compile(r"(?:\b[A-Za-z0-9]+|[)\]])\^[+-]?\d+\b")),
    ("ascii_operator", re.compile(r">=|<=|!=|\+/-")),
    ("ascii_operator", re.compile(rf"(?<!\w){_MATH_OPERAND}\s*\*\s*{_MATH_OPERAND}(?!\w)")),
    ("raw_latex", re.compile(r"\\(?:\(|\)|\[|\])")),
    ("raw_latex", re.compile(
        rf"\\(?:{_GREEK_NAMES}|frac|dfrac|tfrac|sqrt|times|cdot|ge|geq|le|leq|ne|neq|pm|mathrm|text|left|right|begin|end)(?![A-Za-z])",
        re.IGNORECASE,
    )),
)
# A MathML annotation is non-rendered source metadata, not an exposed formula.
_MATHML_BLOCK = re.compile(r"<math\b[^>]*>[\s\S]*?</math\s*>", re.IGNORECASE)
_MATHML_ANNOTATION = re.compile(
    r"<annotation\b[^>]*>[\s\S]*?</annotation\s*>", re.IGNORECASE
)
_CODE_SPANS = re.compile(r"<code\b[^>]*>[\s\S]*?</code\s*>", re.IGNORECASE)
_BACKTICK_SPANS = re.compile(r"(?<!\x60)(\x60+)(?!\x60)[\s\S]*?(?<!\x60)\1(?!\x60)")
_URL_SPANS = re.compile(r"\b(?:https?://|ftp://|www\.)[^\s<>\"']+", re.IGNORECASE)
# Strip only recognized formatting tags, not arbitrary angle-bracket expressions.
_FORMATTING_TAGS = re.compile(
    r"</?(?:sub|sup|i|em|b|strong|math|mrow|mi|mn|mo|msub|msup|msubsup|mfrac|msqrt|mroot|mtext|mtable|mtr|mtd|munder|mover|munderover|semantics|annotation|span|p|div|br)\b(?:\s+[^<>]*?)?\s*/?>",
    re.IGNORECASE,
)
_CURRENCY = re.compile(r"\$\d+(?:,\d{3})*(?:\.\d+)?(?![\w$^_*/=<>+\-]|[.,]\d)")
_DOLLAR_MATH = re.compile(r"(?<!\\)\$\$([^$\n]+)\$\$|(?<![\\$])\$([^$\n]+)\$(?!\$)")


def _strip_exempt_spans(text: str) -> str:
    """Mask explicit code, URL and currency spans; retain mathematical text."""
    text = _MATHML_BLOCK.sub(
        lambda match: _MATHML_ANNOTATION.sub("", match.group()), text
    )
    text = _CODE_SPANS.sub(" ", text)
    text = _BACKTICK_SPANS.sub(" ", text)
    text = _FORMATTING_TAGS.sub("", text)
    text = unescape(text)
    text = _URL_SPANS.sub(" ", text)
    return _CURRENCY.sub(" ", text)


def check_math_notation(text: str) -> list[dict[str, str]]:
    """Return deterministic category/match evidence; overlapping categories may occur."""
    candidate = _strip_exempt_spans(text)
    hits = [
        (match.start(), category, match.group())
        for category, pattern in MATH_NOTATION_PATTERNS
        for match in pattern.finditer(candidate)
    ]
    for match in _DOLLAR_MATH.finditer(candidate):
        inner = (match.group(1) or match.group(2)).strip()
        # Pure numbers/currency are not evidence of leaked TeX.
        if re.search(r"[\\^_=<>+*/−±×÷≤≥]|(?<=\w)\s*-\s*(?=\w)", inner) or re.fullmatch(
            rf"(?:[A-Za-zα-ωΑ-Ω]|{_GREEK_NAMES})", inner, re.IGNORECASE
        ):
            hits.append((match.start(), "raw_latex", match.group()))
    return [
        {"category": category, "match": value}
        for _, category, value in sorted(set(hits))
    ]


def _note_text_fields(notes: Any, field: str = "instructor_notes"):
    """Yield strings from nested note values, never from metadata keys."""
    if isinstance(notes, str):
        yield field, notes
    elif isinstance(notes, dict):
        for key, value in notes.items():
            yield from _note_text_fields(value, f"{field}.{key}")
    elif isinstance(notes, list):
        for index, value in enumerate(notes):
            yield from _note_text_fields(value, f"{field}[{index}]")


def _item_math_fields(item: dict[str, Any]):
    yield "stem", item["stem"]
    for letter, value in sorted(item["options"].items()):
        yield f"options.{letter}", value
    # TXT preserves the whole note body; avoid counting parsed excerpts twice.
    if "text_notes_body" in item:
        yield "instructor_notes.raw", item["text_notes_body"]
    else:
        yield from _note_text_fields(item.get("instructor_notes"))


def _norm_ws(text: str) -> str:
    return " ".join(text.casefold().split())


def _extract_explanation_text(notes: Any) -> str:
    if notes is None:
        return ""
    if isinstance(notes, str):
        return notes.strip()
    if isinstance(notes, dict):
        for field in ("explanation", "detailed_explanation", "rationale"):
            val = notes.get(field)
            if isinstance(val, str) and val.strip():
                return val.strip()
        return ""
    return ""


def normalize_json_payload(payload: Any) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Normalize a JSON manifest (list or {'items': [...]}) into canonical items."""
    defects: list[dict[str, Any]] = []
    if isinstance(payload, dict):
        raw_items = payload.get("items")
    elif isinstance(payload, list):
        raw_items = payload
    else:
        return [], [{"code": "invalid_json_structure", "message": "JSON payload must be a list or an object with 'items'."}]

    if not isinstance(raw_items, list):
        return [], [{"code": "invalid_items_field", "message": "'items' must be a list."}]

    items: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for idx, raw in enumerate(raw_items, start=1):
        if not isinstance(raw, dict):
            defects.append({"code": "invalid_item", "message": f"Item #{idx} is not an object."})
            continue
        raw_id = raw.get("id", idx)
        item_id = str(raw_id).strip() if raw_id is not None and str(raw_id).strip() else str(idx)
        if item_id in seen_ids:
            defects.append({"code": "duplicate_item_id", "item_id": item_id, "message": f"Duplicate item ID '{item_id}'."})
        seen_ids.add(item_id)

        stem = raw.get("stem", "")
        if not isinstance(stem, str):
            defects.append({"code": "invalid_stem", "item_id": item_id, "message": f"Item {item_id} stem must be a string."})
            stem = ""

        raw_opts = raw.get("options")
        options: dict[str, str] = {}
        if isinstance(raw_opts, dict):
            for k, v in raw_opts.items():
                letter = str(k).strip().upper()
                options[letter] = v.strip() if isinstance(v, str) else ""
        else:
            defects.append(
                {
                    "code": "invalid_options",
                    "item_id": item_id,
                    "message": f"Item {item_id} 'options' must be a dict mapping letters to strings.",
                }
            )

        raw_key = raw.get("key")
        key = raw_key.strip().upper() if isinstance(raw_key, str) and raw_key.strip() else None

        has_notes_field = "instructor_notes" in raw
        notes = raw.get("instructor_notes")

        items.append(
            {
                "id": item_id,
                "stem": stem.strip(),
                "options": options,
                "key": key,
                "has_notes_field": has_notes_field,
                "instructor_notes": notes,
            }
        )
    return items, defects


def parse_text_mode(text: str, *, student_only: bool = False) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Parse Text Mode (.txt) MCQ file and run Text Mode format checks."""
    critical: list[dict[str, Any]] = []
    minor: list[dict[str, Any]] = []
    format_checks: dict[str, Any] = {
        "stray_markdown": [],
        "stray_html": [],
        "has_answer_key_summary": False,
        "has_instructor_notes": False,
        "inline_key_count": 0,
        "student_only_leaks": [],
    }

    for label, pattern in STRAY_MARKDOWN_PATTERNS:
        if pattern.search(text):
            format_checks["stray_markdown"].append(label)
            critical.append(
                {
                    "code": "stray_markdown",
                    "message": f"Text Mode file contains stray Markdown: {label}.",
                }
            )

    html_hits = STRAY_HTML_PATTERN.findall(text)
    if html_hits:
        format_checks["stray_html"] = sorted({h.lower() for h in html_hits})
        critical.append(
            {
                "code": "stray_html",
                "message": f"Text Mode file contains stray HTML tags: {', '.join(format_checks['stray_html'])}.",
            }
        )

    # Locate optional ANSWER KEY SUMMARY and INSTRUCTOR NOTES section headers
    key_hdr = re.search(r"(?im)^[ \t]*ANSWER\s+KEY(?:\s+SUMMARY)?[ \t]*$", text)
    notes_hdr = re.search(r"(?im)^[ \t]*INSTRUCTOR\s+NOTES(?:[^\n]*)$", text)

    section_starts = [m.start() for m in (key_hdr, notes_hdr) if m is not None]
    q_end = min(section_starts) if section_starts else len(text)
    questions_text = text[:q_end]

    answer_key_text = ""
    if key_hdr is not None:
        format_checks["has_answer_key_summary"] = True
        ak_end = notes_hdr.start() if (notes_hdr is not None and notes_hdr.start() > key_hdr.end()) else len(text)
        answer_key_text = text[key_hdr.end():ak_end]

    instructor_notes_text = ""
    if notes_hdr is not None:
        format_checks["has_instructor_notes"] = True
        in_end = key_hdr.start() if (key_hdr is not None and key_hdr.start() > notes_hdr.end()) else len(text)
        instructor_notes_text = text[notes_hdr.end():in_end]

    # Parse items from questions_text
    lines = questions_text.splitlines()
    items: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    last_opt: str | None = None
    inline_keys_found = 0
    auto_id = 0

    meta_prefix = re.compile(
        r"^(?:TITLE|COURSE|LEVEL|COURSE\s*/\s*LEVEL|ITEMS|OPTIONS|SUGGESTED\s+TIME|INSTRUCTIONS|PART\s+[IVX0-9]+|SECTION\s+[IVX0-9]+)\s*:",
        re.IGNORECASE,
    )
    divider_re = re.compile(r"^[=\-_]{4,}\s*$")
    item_re = re.compile(r"^\s*(\d+)\.\s+(.+)$")
    opt_re = re.compile(r"^\s*([A-E])[\.\)]\s+(.+)$")
    aiken_ans_re = re.compile(r"^\s*ANSWER\s*:\s*([A-E])\s*$", re.IGNORECASE)

    def _flush() -> None:
        nonlocal current, last_opt
        if current is not None and (current["stem"] or current["options"]):
            items.append(current)
        current = None
        last_opt = None

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped or divider_re.match(stripped):
            # Blank line ends an Aiken item if it already has options
            if current is not None and current["options"]:
                _flush()
            i += 1
            continue

        if meta_prefix.match(stripped):
            i += 1
            continue

        m_ans = aiken_ans_re.match(stripped)
        if m_ans and current is not None:
            current["key"] = m_ans.group(1).upper()
            inline_keys_found += 1
            last_opt = None
            i += 1
            continue

        m_opt = opt_re.match(line)
        if m_opt and current is not None:
            letter = m_opt.group(1).upper()
            current["options"][letter] = m_opt.group(2).strip()
            last_opt = letter
            i += 1
            continue

        m_item = item_re.match(line)
        if m_item:
            _flush()
            current = {
                "id": m_item.group(1),
                "stem": m_item.group(2).strip(),
                "options": {},
                "key": None,
                "has_notes_field": False,
                "instructor_notes": None,
            }
            last_opt = None
            i += 1
            continue

        # Support unnumbered Aiken format: a plain text line followed by A. ...
        if current is None and i + 1 < len(lines) and opt_re.match(lines[i + 1]):
            auto_id += 1
            current = {
                "id": str(auto_id),
                "stem": stripped,
                "options": {},
                "key": None,
                "has_notes_field": False,
                "instructor_notes": None,
            }
            last_opt = None
            i += 1
            continue

        # Continuation line for stem or last option
        if current is not None:
            if last_opt is not None:
                current["options"][last_opt] = f"{current['options'][last_opt]} {stripped}".strip()
            else:
                current["stem"] = f"{current['stem']} {stripped}".strip()
        i += 1

    _flush()
    format_checks["inline_key_count"] = inline_keys_found

    # Map keys from ANSWER KEY SUMMARY
    item_by_id = {it["id"]: it for it in items}
    if answer_key_text:
        for num, letter in re.findall(r"(\d+)\.\s*([A-E])\b", answer_key_text):
            if num in item_by_id:
                if item_by_id[num]["key"] is None:
                    item_by_id[num]["key"] = letter.upper()
                elif item_by_id[num]["key"] != letter.upper():
                    critical.append(
                        {
                            "code": "conflicting_keys",
                            "item_id": num,
                            "message": f"Item {num} has conflicting inline key '{item_by_id[num]['key']}' and summary key '{letter.upper()}'.",
                        }
                    )

    # Parse INSTRUCTOR NOTES section if present
    if instructor_notes_text:
        note_blocks = list(re.finditer(r"(?im)^[ \t]*ITEM\s+(\d+)\b([^\n]*)$", instructor_notes_text))
        for idx, match in enumerate(note_blocks):
            num = match.group(1)
            header_rest = match.group(2)
            body_start = match.end()
            body_end = note_blocks[idx + 1].start() if idx + 1 < len(note_blocks) else len(instructor_notes_text)
            body = instructor_notes_text[body_start:body_end].strip()

            m_key = re.search(r"(?i)\bKey\s*:\s*([A-E])\b", header_rest)
            if m_key and num in item_by_id and item_by_id[num]["key"] is None:
                item_by_id[num]["key"] = m_key.group(1).upper()

            m_exp = re.search(
                r"(?is)Explanation\s*:\s*(.+?)(?=\n\s*(?:Complete\s+Solution|Solution|Distractor\s+Diagnostics|Teaching\s+Note)\s*:|$)",
                body,
            )
            explanation = m_exp.group(1).strip() if m_exp else body
            m_diag = re.search(
                r"(?is)Distractor\s+Diagnostics\s*:\s*(.+?)(?=\n\s*(?:Teaching\s+Note|Complete\s+Solution|Solution)\s*:|$)",
                body,
            )
            diag_text = m_diag.group(1).strip() if m_diag else ""
            if num in item_by_id:
                item_by_id[num]["has_notes_field"] = True
                item_by_id[num]["instructor_notes"] = {
                    "explanation": explanation,
                    "distractor_diagnostics": diag_text,
                    "raw": body,
                }
                item_by_id[num]["text_notes_body"] = body

        # Mark all items as expecting notes when INSTRUCTOR NOTES section exists
        for it in items:
            it["has_notes_field"] = True

    # Student-only leakage checks for Text Mode
    if student_only:
        if format_checks["has_answer_key_summary"]:
            format_checks["student_only_leaks"].append("ANSWER KEY SUMMARY section")
        if format_checks["has_instructor_notes"]:
            format_checks["student_only_leaks"].append("INSTRUCTOR NOTES section")
        if inline_keys_found > 0:
            format_checks["student_only_leaks"].append(f"{inline_keys_found} inline ANSWER: key(s)")
        if re.search(r"(?im)^\s*Key\s*:\s*[A-E]\b", text):
            format_checks["student_only_leaks"].append("inline Key: marker")
        if format_checks["student_only_leaks"]:
            critical.append(
                {
                    "code": "student_only_leakage",
                    "message": "Student-only TXT file leaks answer keys or Instructor Notes: "
                    + ", ".join(format_checks["student_only_leaks"])
                    + ".",
                }
            )
    elif format_checks["has_answer_key_summary"] and inline_keys_found > 0:
        critical.append(
            {
                "code": "leaked_inline_key",
                "message": "Text Mode file has ANSWER KEY SUMMARY but also leaks inline ANSWER: keys inside question blocks.",
            }
        )

    return items, format_checks, critical, minor


def extract_embedded_html_json(html_text: str) -> tuple[Any | None, str | None, str | None]:
    """Extract embedded JSON item payload from HTML if present.

    Returns (parsed_payload, source_kind, error_message).
    """
    # 1. Prefer <script ... id="mcq-data" ... type="application/json"> (any attribute order)
    json_script_re = re.compile(
        r"<script\b([^>]*)>(.*?)</script>", re.IGNORECASE | re.DOTALL
    )
    fallback_json_content: str | None = None
    for match in json_script_re.finditer(html_text):
        attrs = match.group(1)
        body = match.group(2).strip()
        is_app_json = bool(re.search(r"""type\s*=\s*["']application/json["']""", attrs, re.IGNORECASE))
        is_mcq_id = bool(re.search(r"""id\s*=\s*["']mcq-data["']""", attrs, re.IGNORECASE))
        if is_app_json and is_mcq_id:
            try:
                return json.loads(body), "script#mcq-data", None
            except json.JSONDecodeError as exc:
                return None, "script#mcq-data", f"Invalid JSON in <script id='mcq-data'>: {exc}"
        if is_app_json and fallback_json_content is None:
            fallback_json_content = body

    if fallback_json_content is not None:
        try:
            return json.loads(fallback_json_content), "script[type=application/json]", None
        except json.JSONDecodeError as exc:
            return None, "script[type=application/json]", f"Invalid JSON in <script type='application/json'>: {exc}"

    # 2. Check JS variable assignment: const/let/var/window. MCQ_DATA = ...
    js_var_re = re.compile(r"(?:const|let|var|window\.)\s*MCQ_DATA\s*=\s*")
    m_js = js_var_re.search(html_text)
    if m_js is not None:
        decoder = json.JSONDecoder()
        pos = m_js.end()
        while pos < len(html_text) and html_text[pos].isspace():
            pos += 1
        if pos < len(html_text) and html_text[pos] in "[{":
            try:
                parsed, _ = decoder.raw_decode(html_text, pos)
                return parsed, "const MCQ_DATA", None
            except json.JSONDecodeError as exc:
                return None, "const MCQ_DATA", f"Invalid JSON in MCQ_DATA assignment: {exc}"

    return None, None, None


def parse_html_mode(html_text: str, *, student_only: bool = False) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Inspect HTML Mode (.html/.htm) file and extract embedded JSON items if present."""
    critical: list[dict[str, Any]] = []
    minor: list[dict[str, Any]] = []

    has_nowrap = bool(re.search(r"flex-wrap\s*:\s*nowrap", html_text, re.IGNORECASE))
    has_media_print = bool(re.search(r"@media\s+print\b", html_text, re.IGNORECASE))
    has_break_avoid = bool(re.search(r"break-inside\s*:\s*avoid", html_text, re.IGNORECASE))
    ext_scripts = EXTERNAL_SCRIPT_PATTERN.findall(html_text)
    ext_links = EXTERNAL_LINK_PATTERN.findall(html_text)

    format_checks: dict[str, Any] = {
        "has_single_row_nowrap": has_nowrap,
        "has_media_print": has_media_print,
        "has_break_inside_avoid": has_break_avoid,
        "external_cdn_refs": ext_scripts + ext_links,
        "embedded_payload_source": None,
        "student_only_leaks": [],
    }

    if not has_nowrap:
        critical.append(
            {
                "code": "missing_single_row_toolbar_css",
                "message": "HTML Mode requires single-row toolbar CSS ('flex-wrap: nowrap').",
            }
        )
    if not has_media_print:
        critical.append(
            {
                "code": "missing_print_media_query",
                "message": "HTML Mode requires '@media print' rules for clean printing.",
            }
        )
    if not has_break_avoid:
        critical.append(
            {
                "code": "missing_print_break_inside_avoid",
                "message": "HTML Mode requires 'break-inside: avoid' to prevent split question blocks in print.",
            }
        )
    if format_checks["external_cdn_refs"]:
        critical.append(
            {
                "code": "external_cdn_dependency",
                "message": f"HTML Mode must be offline-safe with zero external CDN references (found {len(format_checks['external_cdn_refs'])}).",
            }
        )

    payload, source_kind, parse_err = extract_embedded_html_json(html_text)
    format_checks["embedded_payload_source"] = source_kind
    items: list[dict[str, Any]] = []
    if parse_err:
        critical.append({"code": "invalid_embedded_json", "message": parse_err})
    elif payload is not None:
        items, norm_defects = normalize_json_payload(payload)
        critical.extend(norm_defects)

    if student_only:
        leaks: list[str] = []
        for label, pattern in STUDENT_HTML_LEAK_PATTERNS:
            if pattern.search(html_text):
                leaks.append(label)
        if any(it.get("key") for it in items):
            leaks.append("embedded JSON item keys")
        if any(it.get("instructor_notes") for it in items):
            leaks.append("embedded JSON instructor_notes")
        format_checks["student_only_leaks"] = sorted(set(leaks))
        if format_checks["student_only_leaks"]:
            critical.append(
                {
                    "code": "student_only_leakage",
                    "message": "Student-only HTML leaks answer keys or Instructor Notes: "
                    + ", ".join(format_checks["student_only_leaks"])
                    + ".",
                }
            )

    return items, format_checks, critical, minor


def run_psychometric_checks(
    items: list[dict[str, Any]],
    *,
    expected_count: int | None = None,
    student_only: bool = False,
    is_pure_aiken: bool = False,
    allow_ascii_math: bool = False,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """Run all deterministic psychometric and content-quality checks on parsed items."""
    critical: list[dict[str, Any]] = []
    minor: list[dict[str, Any]] = []

    n = len(items)
    metrics: dict[str, Any] = {
        "n": n,
        "k": None,
        "key_counts": {},
        "h_norm": None,
        "max_run": None,
        "longest_choice_rate": None,
        "flagged_length_ratio": [],
        "flagged_verbose_options": [],
        "banned_options": [],
        "duplicate_stems": [],
        "duplicate_options": [],
        "incomplete_instructor_notes": [],
        "math_notation_violations": [],
        "math_notation_check_bypassed": allow_ascii_math,
    }

    if expected_count is not None and n != expected_count:
        critical.append(
            {
                "code": "item_count_mismatch",
                "message": f"Expected {expected_count} items, found {n}.",
            }
        )

    if not allow_ascii_math:
        for it in items:
            for field, value in _item_math_fields(it):
                metrics["math_notation_violations"].extend(
                    {"item_id": it["id"], "field": field, **hit}
                    for hit in check_math_notation(value)
                )
        violations = metrics["math_notation_violations"]
        if violations:
            critical.append({
                "code": "raw_ascii_math_notation",
                "message": f"Found {len(violations)} raw ASCII math or spelled-out Greek notation violation(s); use UTF-8 Unicode, HTML sub/sup, or MathML.",
                "items": violations,
            })

    if n == 0:
        critical.append({
            "code": "no_auditable_items",
            "message": "No MCQ items were parsed; provide a nonempty item bank (HTML requires embedded item JSON).",
        })
        return metrics, critical, minor

    # Track stems, options, banned phrases, verbosity, and instructor notes
    seen_stems: dict[str, str] = {}
    any_notes_present = any(it.get("has_notes_field") or it.get("instructor_notes") is not None for it in items)

    for it in items:
        item_id = it["id"]
        stem = it["stem"]
        opts: dict[str, str] = it["options"]

        norm_stem = _norm_ws(stem)
        if not norm_stem:
            critical.append({"code": "empty_stem", "item_id": item_id, "message": f"Item {item_id} has an empty stem."})
        elif norm_stem in seen_stems:
            metrics["duplicate_stems"].append({"item_id": item_id, "duplicate_of": seen_stems[norm_stem]})
            critical.append(
                {
                    "code": "duplicate_stem",
                    "item_id": item_id,
                    "message": f"Item {item_id} duplicates stem of item {seen_stems[norm_stem]}.",
                }
            )
        else:
            seen_stems[norm_stem] = item_id

        if len(opts) < 2:
            critical.append(
                {
                    "code": "insufficient_options",
                    "item_id": item_id,
                    "message": f"Item {item_id} has fewer than 2 options ({len(opts)}).",
                }
            )
            continue

        seen_opt_texts: dict[str, str] = {}
        for letter, opt_text in sorted(opts.items()):
            norm_opt = _norm_ws(opt_text)
            if not norm_opt:
                critical.append(
                    {
                        "code": "empty_option",
                        "item_id": item_id,
                        "option": letter,
                        "message": f"Item {item_id} option {letter} is empty.",
                    }
                )
            elif norm_opt in seen_opt_texts:
                metrics["duplicate_options"].append(
                    {"item_id": item_id, "option": letter, "duplicate_of": seen_opt_texts[norm_opt]}
                )
                critical.append(
                    {
                        "code": "duplicate_option",
                        "item_id": item_id,
                        "option": letter,
                        "message": f"Item {item_id} option {letter} duplicates option {seen_opt_texts[norm_opt]}.",
                    }
                )
            else:
                seen_opt_texts[norm_opt] = letter

            # Check 5: Banned option phrases
            for phrase_label, pattern in BANNED_PHRASE_PATTERNS:
                if pattern.search(opt_text):
                    metrics["banned_options"].append(
                        {"item_id": item_id, "option": letter, "phrase": phrase_label}
                    )
                    critical.append(
                        {
                            "code": "banned_option_phrase",
                            "item_id": item_id,
                            "option": letter,
                            "message": f"Item {item_id} option {letter} uses banned phrase '{phrase_label}'.",
                        }
                    )

            # Check 4: Verbose / rationale-stuffed options
            words = len(opt_text.split())
            padded_lower = f" {opt_text.lower()} "
            matched_markers = [m.strip() for m in RATIONALE_MARKERS if m in padded_lower]
            if words > 24 or matched_markers:
                metrics["flagged_verbose_options"].append(
                    {
                        "item_id": item_id,
                        "option": letter,
                        "word_count": words,
                        "markers": matched_markers,
                    }
                )

        # Check 7: Instructor Notes completeness (when present)
        if any_notes_present and not student_only:
            notes_obj = it.get("instructor_notes")
            explanation = _extract_explanation_text(notes_obj)
            if len(explanation) < 30:
                metrics["incomplete_instructor_notes"].append(
                    {"item_id": item_id, "explanation_length": len(explanation)}
                )
                critical.append(
                    {
                        "code": "incomplete_instructor_notes",
                        "item_id": item_id,
                        "message": f"Item {item_id} has missing or skeletal Instructor Notes explanation ({len(explanation)} chars < 30).",
                    }
                )
            if isinstance(notes_obj, dict):
                diag = notes_obj.get("distractor_diagnostics")
                has_diag = (isinstance(diag, dict) and any(str(v).strip() for v in diag.values())) or (
                    isinstance(diag, str) and bool(diag.strip())
                )
                if not has_diag:
                    minor.append(
                        {
                            "code": "missing_distractor_diagnostics",
                            "item_id": item_id,
                            "message": f"Item {item_id} Instructor Notes is missing or has empty distractor_diagnostics.",
                        }
                    )

    # Check 7b: Instructor copy with zero Instructor Notes (except pure Aiken)
    if not student_only and not is_pure_aiken and not any_notes_present:
        minor.append(
            {
                "code": "missing_instructor_notes",
                "message": "Non-student-only file omits Instructor Notes on all items (pass --student-only for answer-free student copies).",
            }
        )

    # Apply severity for Check 4: critical if >= 2 options, minor if 1 option (fails in --strict)
    verbose_count = len(metrics["flagged_verbose_options"])
    if verbose_count >= 2:
        critical.append(
            {
                "code": "verbose_or_rationale_options",
                "message": f"Found {verbose_count} verbose or rationale-stuffed options (>24 words or rationale markers).",
                "items": metrics["flagged_verbose_options"],
            }
        )
    elif verbose_count == 1:
        minor.append(
            {
                "code": "verbose_or_rationale_options",
                "message": "Found 1 verbose or rationale-stuffed option (>24 words or rationale markers).",
                "items": metrics["flagged_verbose_options"],
            }
        )

    # Key-dependent checks (Checks 1, 2, 3)
    keyed_items = [it for it in items if it.get("key") is not None]
    if not keyed_items:
        return metrics, critical, minor

    if len(keyed_items) != n:
        missing_ids = [it["id"] for it in items if it.get("key") is None]
        critical.append(
            {
                "code": "missing_answer_keys",
                "message": f"Missing answer keys for item(s): {', '.join(missing_ids)}.",
            }
        )
        return metrics, critical, minor

    # Validate keys exist in each item's options
    invalid_keys = [it["id"] for it in items if it["key"] not in it["options"]]
    if invalid_keys:
        critical.append(
            {
                "code": "invalid_answer_key",
                "message": f"Answer key not found in options for item(s): {', '.join(invalid_keys)}.",
            }
        )
        return metrics, critical, minor

    all_letters = sorted({letter for it in items for letter in it["options"].keys()})
    k = len(all_letters)
    metrics["k"] = k

    keys = [it["key"] for it in items]
    counts = Counter(keys)
    full_counts = {letter: counts.get(letter, 0) for letter in all_letters}
    metrics["key_counts"] = full_counts

    # Check 1: Normalized Shannon entropy H_norm
    h = -sum((c / n) * math.log2(c / n) for c in full_counts.values() if c > 0)
    h_norm = h / math.log2(k) if k > 1 else 1.0
    metrics["h_norm"] = round(h_norm, 4)

    if n >= 8:
        if h_norm < 0.95:
            critical.append(
                {
                    "code": "low_key_entropy",
                    "message": f"Normalized Shannon entropy H_norm={h_norm:.4f} is below critical threshold 0.95 (counts={full_counts}).",
                }
            )
        elif h_norm < 0.98:
            minor.append(
                {
                    "code": "suboptimal_key_entropy",
                    "message": f"Normalized Shannon entropy H_norm={h_norm:.4f} is below target 0.98 (counts={full_counts}).",
                }
            )
    else:
        spread = max(full_counts.values()) - min(full_counts.values())
        if spread > 1:
            critical.append(
                {
                    "code": "unbalanced_small_set_keys",
                    "message": f"For N={n} (<8), max-min key count diff is {spread} (> 1; counts={full_counts}).",
                }
            )

    # Check 2: Max consecutive identical key run length
    max_run = 1
    cur_run = 1
    for idx in range(1, n):
        if keys[idx] == keys[idx - 1]:
            cur_run += 1
            if cur_run > max_run:
                max_run = cur_run
        else:
            cur_run = 1
    metrics["max_run"] = max_run
    if max_run >= 3:
        critical.append(
            {
                "code": "consecutive_key_run",
                "message": f"Max consecutive identical key run is {max_run} (must be <= 2).",
            }
        )

    # Check 3: Option length parity & longest-choice rate
    longest_hits = 0
    for it in items:
        opts = it["options"]
        item_k = len(opts)
        if item_k < 2:
            continue
        lens = {letter: len(txt.strip()) for letter, txt in opts.items()}
        key_len = lens[it["key"]]
        dist_mean = sum(v for letter, v in lens.items() if letter != it["key"]) / (item_k - 1)
        ratio = key_len / dist_mean if dist_mean > 0 else 1.0

        max_len = max(lens.values())
        if key_len == max_len and list(lens.values()).count(key_len) == 1:
            longest_hits += 1

        if abs(ratio - 1.0) > 0.15 and abs(key_len - dist_mean) > 12:
            metrics["flagged_length_ratio"].append(
                {
                    "item_id": it["id"],
                    "key_len": key_len,
                    "dist_mean": round(dist_mean, 1),
                    "ratio": round(ratio, 2),
                }
            )

    if metrics["flagged_length_ratio"]:
        minor.append(
            {
                "code": "option_length_parity",
                "message": f"{len(metrics['flagged_length_ratio'])} item(s) exceed option length parity bounds (>15% and >12 chars).",
                "items": metrics["flagged_length_ratio"],
            }
        )

    longest_rate = longest_hits / n
    metrics["longest_choice_rate"] = round(longest_rate, 4)
    crit_longest = (1.0 / k) + 0.10
    minor_longest = (1.0 / k) + 0.08
    if longest_rate > crit_longest:
        critical.append(
            {
                "code": "longest_choice_bias",
                "message": f"Longest-choice rate {longest_rate:.3f} exceeds critical threshold {crit_longest:.3f} (1/{k} + 0.10).",
            }
        )
    elif longest_rate > minor_longest:
        minor.append(
            {
                "code": "longest_choice_bias_minor",
                "message": f"Longest-choice rate {longest_rate:.3f} exceeds target threshold {minor_longest:.3f} (1/{k} + 0.08).",
            }
        )

    return metrics, critical, minor


def audit_file(
    input_path: Path,
    *,
    expected_count: int | None = None,
    student_only: bool = False,
    strict: bool = False,
    allow_ascii_math: bool = False,
) -> dict[str, Any]:
    """Audit an MCQ file (.json, .txt, .html, or .htm) and return a structured report."""
    ext = input_path.suffix.lower()
    critical: list[dict[str, Any]] = []
    minor: list[dict[str, Any]] = []
    format_checks: dict[str, Any] = {}
    items: list[dict[str, Any]] = []

    if ext == ".json":
        fmt = "json"
        raw_text = input_path.read_text(encoding="utf-8")
        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            critical.append({"code": "json_parse_error", "message": f"Failed to parse JSON: {exc}"})
            payload = None
        if payload is not None:
            items, norm_defects = normalize_json_payload(payload)
            critical.extend(norm_defects)
            if student_only:
                leaks: list[str] = []
                if any(it.get("key") for it in items):
                    leaks.append("item keys")
                if any(it.get("instructor_notes") for it in items):
                    leaks.append("instructor_notes")
                format_checks["student_only_leaks"] = leaks
                if leaks:
                    critical.append(
                        {
                            "code": "student_only_leakage",
                            "message": f"Student-only JSON leaks: {', '.join(leaks)}.",
                        }
                    )
    elif ext == ".txt":
        fmt = "txt"
        raw_text = input_path.read_text(encoding="utf-8")
        items, format_checks, fmt_crit, fmt_minor = parse_text_mode(raw_text, student_only=student_only)
        critical.extend(fmt_crit)
        minor.extend(fmt_minor)
    elif ext in (".html", ".htm"):
        fmt = "html"
        raw_text = input_path.read_text(encoding="utf-8")
        items, format_checks, fmt_crit, fmt_minor = parse_html_mode(raw_text, student_only=student_only)
        critical.extend(fmt_crit)
        minor.extend(fmt_minor)
    else:
        fmt = ext.lstrip(".") or "unknown"
        critical.append(
            {
                "code": "unsupported_extension",
                "message": f"Unsupported file extension '{ext}'. Expected .json, .txt, .html, or .htm.",
            }
        )

    is_pure_aiken = (
        fmt == "txt"
        and format_checks.get("inline_key_count", 0) > 0
        and not format_checks.get("has_answer_key_summary", False)
        and not format_checks.get("has_instructor_notes", False)
    )
    metrics, psych_crit, psych_minor = run_psychometric_checks(
        items, expected_count=expected_count, student_only=student_only, is_pure_aiken=is_pure_aiken,
        allow_ascii_math=allow_ascii_math
    )
    critical.extend(psych_crit)
    minor.extend(psych_minor)

    passed = (len(critical) == 0) and (not strict or len(minor) == 0)
    return {
        "input_file": str(input_path),
        "format": fmt,
        "student_only": student_only,
        "strict": strict,
        "status": "PASS" if passed else "FAIL",
        "item_count": len(items),
        "expected_count": expected_count,
        "metrics": metrics,
        "format_checks": format_checks,
        "critical_defects": critical,
        "minor_defects": minor,
    }


def format_console_summary(report: dict[str, Any]) -> str:
    """Render a concise human-readable audit summary for stdout."""
    m = report["metrics"]
    lines = [
        f"MCQ Audit: {report['status']} | File: {report['input_file']} | Format: {report['format'].upper()}",
        f"Items: {report['item_count']}"
        + (f" (expected {report['expected_count']})" if report["expected_count"] is not None else "")
        + f" | Student-only: {report['student_only']} | Strict: {report['strict']}",
    ]
    if m.get("h_norm") is not None:
        lines.append(
            f"Psychometrics: H_norm={m['h_norm']} | MaxRun={m['max_run']} | "
            f"LongestRate={m['longest_choice_rate']} | Keys={m['key_counts']}"
        )
    lines.append(
        f"MathViolations={len(m['math_notation_violations'])} | "
        f"MathCheckBypassed={str(m['math_notation_check_bypassed']).lower()}"
    )
    lines.append(
        f"Defects: {len(report['critical_defects'])} critical, {len(report['minor_defects'])} minor"
    )
    for d in report["critical_defects"]:
        lines.append(f"  [CRITICAL] {d['code']}: {d['message']}")
    for d in report["minor_defects"]:
        lines.append(f"  [MINOR]    {d['code']}: {d['message']}")
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Audit MCQ JSON, Text Mode (.txt), or HTML Mode (.html/.htm) deliverables."
    )
    parser.add_argument("input_file", type=Path, help="Path to .json, .txt, .html, or .htm MCQ file")
    parser.add_argument(
        "--expected-count",
        type=int,
        default=None,
        help="Expected number of MCQ items",
    )
    parser.add_argument(
        "--student-only",
        action="store_true",
        help="Enforce strict answer-free student copy checks (no keys or Instructor Notes)",
    )
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write full JSON audit report",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail (exit 1) on minor defects as well as critical defects",
    )
    parser.add_argument(
        "--allow-ascii-math", action="store_true",
        help="Bypass math notation checks for explicitly authorized legacy ASCII-only LMS exports",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if not args.input_file.is_file():
        print(f"ERROR: Input file not found: {args.input_file}", file=sys.stderr)
        return 1

    # Reports may be written, but the audited input must never be overwritten,
    # including through a symlink or an existing hard link.
    if args.json_out is not None and (
        args.json_out.resolve() == args.input_file.resolve()
        or (args.json_out.exists() and args.json_out.samefile(args.input_file))
    ):
        print("ERROR: --json-out must not refer to the audited input file", file=sys.stderr)
        return 1

    try:
        report = audit_file(
            args.input_file,
            expected_count=args.expected_count,
            student_only=args.student_only,
            strict=args.strict,
            allow_ascii_math=args.allow_ascii_math,
        )
    except OSError as exc:
        print(f"ERROR: Failed to read {args.input_file}: {exc}", file=sys.stderr)
        return 1

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2, sort_keys=False) + "\n", encoding="utf-8")

    print(format_console_summary(report))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
