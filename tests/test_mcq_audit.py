"""Comprehensive pytest suite for mcq_audit.py."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "skills" / "education" / "assessment" / "mcq" / "scripts" / "mcq_audit.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        capture_output=True,
        text=True,
        check=False,
    )


def make_balanced_items(n: int = 12, *, include_notes: bool = True, include_keys: bool = True) -> list[dict]:
    """Build n balanced, equal-length, bias-free 4-option items."""
    # Balanced sequence with zero runs >= 3 and exact 3/3/3/3 distribution for n=12
    key_cycle = ["A", "B", "C", "D", "B", "D", "A", "C", "D", "A", "C", "B"]
    items = []
    for i in range(n):
        idx = i + 1
        key = key_cycle[i % len(key_cycle)]
        # Keep all four option lengths tightly matched (~24-26 chars) so no length or longest-choice bias occurs
        opts = {
            "A": f"Alpha parameter value {idx:02d}A",
            "B": f"Bravo parameter value {idx:02d}B",
            "C": f"Delta parameter value {idx:02d}C",
            "D": f"Gamma parameter value {idx:02d}D",
        }
        item: dict = {
            "id": idx,
            "stem": f"Which structural design parameter correctly governs load case {idx} in this beam check?",
            "options": opts,
        }
        if include_keys:
            item["key"] = key
        if include_notes:
            item["instructor_notes"] = {
                "explanation": (
                    f"Option {key} is correct for load case {idx} per governing equilibrium and code checks."
                ),
                "solution": f"Step 1: Identify load case {idx}. Step 2: Apply governing limit state to confirm {key}.",
                "distractor_diagnostics": {
                    letter: f"Distractor {letter} reflects a common factor-of-safety or sign-convention error."
                    for letter in opts
                    if letter != key
                },
                "teaching_note": f"Highlight the boundary condition for case {idx} during post-quiz debrief.",
            }
        items.append(item)
    return items


def render_clean_txt(items: list[dict], *, student_only: bool = False) -> str:
    lines = [
        "TITLE: Structural Analysis Diagnostic Quiz",
        "COURSE / LEVEL: CE 301 - Undergraduate",
        f"ITEMS: {len(items)} | OPTIONS: A-D | SUGGESTED TIME: 20 Minutes",
        "INSTRUCTIONS: Choose the single best answer for each item.",
        "",
        "========================================================================",
        "PART I: CORE CONCEPTS",
        "========================================================================",
        "",
    ]
    for it in items:
        lines.append(f"{it['id']}. {it['stem']}")
        for letter in ("A", "B", "C", "D"):
            lines.append(f"{letter}. {it['options'][letter]}")
        lines.append("")

    if not student_only:
        lines.extend(
            [
                "========================================================================",
                "ANSWER KEY SUMMARY",
                "========================================================================",
                "   ".join(f"{it['id']}. {it['key']}" for it in items),
                "",
                "========================================================================",
                "INSTRUCTOR NOTES & COMPLETE SOLUTIONS",
                "========================================================================",
                "",
            ]
        )
        for it in items:
            notes = it["instructor_notes"]
            lines.extend(
                [
                    f"ITEM {it['id']} | Key: {it['key']} | Topic: Equilibrium | Bloom: Apply | Difficulty: 2",
                    f"Explanation: {notes['explanation']}",
                    f"Complete Solution: {notes['solution']}",
                    "Distractor Diagnostics:",
                ]
            )
            for letter, diag in notes["distractor_diagnostics"].items():
                lines.append(f"  - {letter}: {diag}")
            lines.append(f"Teaching Note: {notes['teaching_note']}")
            lines.append("")
    return "\n".join(lines)


def render_clean_html(
    items: list[dict] | None,
    *,
    embed_style: str = "script_json",
    include_nowrap: bool = True,
    include_print: bool = True,
    include_break_avoid: bool = True,
    external_cdn: str = "",
    extra_body: str = "",
) -> str:
    nowrap_rule = "flex-wrap: nowrap;" if include_nowrap else "flex-wrap: wrap;"
    print_rule = (
        "@media print { .topbar { display: none; } "
        + (".item { break-inside: avoid; }" if include_break_avoid else "")
        + " }"
        if include_print
        else ""
    )
    payload_block = ""
    if items is not None:
        raw_json = json.dumps({"items": items}, indent=2)
        if embed_style == "script_json":
            payload_block = f'<script type="application/json" id="mcq-data">\n{raw_json}\n</script>'
        elif embed_style == "const_js":
            payload_block = f"<script>\nconst MCQ_DATA = {raw_json};\n</script>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>MCQ Assessment</title>
  {external_cdn}
  <style>
    .topbar {{ display: flex; {nowrap_rule} align-items: center; justify-content: space-between; height: 46px; }}
    .item {{ margin-bottom: 18px; }}
    {print_rule}
  </style>
</head>
<body>
  <header class="topbar">
    <div>Quiz</div>
    <button type="button">PDF</button>
  </header>
  <main>
    <article class="item"><p>Rendered assessment items.</p></article>
    {extra_body}
  </main>
  {payload_block}
</body>
</html>
"""


# ---------------------------------------------------------------------------
# PASSING CASES (strict mode -> exit 0)
# ---------------------------------------------------------------------------


def test_clean_json_12_balanced_strict_pass(tmp_path: Path) -> None:
    p = tmp_path / "clean_12.json"
    out_json = tmp_path / "report.json"
    p.write_text(json.dumps({"items": make_balanced_items(12)}, indent=2), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--strict", "--json-out", str(out_json))
    assert res.returncode == 0, res.stdout + res.stderr
    assert "MCQ Audit: PASS" in res.stdout

    report = json.loads(out_json.read_text(encoding="utf-8"))
    assert report["status"] == "PASS"
    assert report["metrics"]["h_norm"] == 1.0
    assert report["metrics"]["max_run"] == 1
    assert report["critical_defects"] == []
    assert report["minor_defects"] == []


def test_clean_json_list_root_strict_pass(tmp_path: Path) -> None:
    p = tmp_path / "list_root.json"
    p.write_text(json.dumps(make_balanced_items(12), indent=2), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr


def test_clean_text_mode_strict_pass(tmp_path: Path) -> None:
    p = tmp_path / "clean_exam.txt"
    p.write_text(render_clean_txt(make_balanced_items(12)), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr
    assert "MCQ Audit: PASS" in res.stdout


def test_clean_aiken_txt_strict_pass(tmp_path: Path) -> None:
    items = make_balanced_items(8, include_notes=False)
    blocks = []
    for it in items:
        block = [it["stem"]]
        for letter in ("A", "B", "C", "D"):
            block.append(f"{letter}. {it['options'][letter]}")
        block.append(f"ANSWER: {it['key']}")
        blocks.append("\n".join(block))
    p = tmp_path / "aiken.txt"
    p.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "8", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr


def test_clean_html_script_json_strict_pass(tmp_path: Path) -> None:
    p = tmp_path / "clean_exam.html"
    p.write_text(render_clean_html(make_balanced_items(12), embed_style="script_json"), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr
    assert "MCQ Audit: PASS" in res.stdout


def test_clean_html_const_mcq_data_strict_pass(tmp_path: Path) -> None:
    p = tmp_path / "clean_const.htm"
    p.write_text(render_clean_html(make_balanced_items(12), embed_style="const_js"), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr


def test_clean_student_only_html_strict_pass(tmp_path: Path) -> None:
    items = make_balanced_items(12, include_notes=False, include_keys=False)
    p = tmp_path / "student_clean.html"
    p.write_text(render_clean_html(items, embed_style="script_json"), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--student-only", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr


def test_clean_student_only_txt_strict_pass(tmp_path: Path) -> None:
    items = make_balanced_items(12, include_notes=False, include_keys=False)
    p = tmp_path / "student_clean.txt"
    p.write_text(render_clean_txt(items, student_only=True), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "12", "--student-only", "--strict")
    assert res.returncode == 0, res.stdout + res.stderr


def test_small_set_balanced_passes(tmp_path: Path) -> None:
    items = make_balanced_items(6)
    # 6 items with keys A,B,C,D,A,B -> counts {A:2, B:2, C:1, D:1}, diff = 1 <= 1
    for it, k in zip(items, ["A", "B", "C", "D", "A", "B"]):
        it["key"] = k
    p = tmp_path / "small_ok.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p), "--strict")
    assert res.returncode == 0, res.stdout + res.stderr


# ---------------------------------------------------------------------------
# FAILING CASES (exit 1)
# ---------------------------------------------------------------------------


def test_fail_low_entropy(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    # Heavily skewed keys: 9 A's, 1 B, 1 C, 1 D -> H_norm << 0.95
    skewed = ["A", "B", "A", "A", "C", "A", "A", "D", "A", "A", "A", "A"]
    for it, k in zip(items, skewed):
        it["key"] = k
    p = tmp_path / "low_entropy.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "low_key_entropy" in res.stdout


def test_fail_consecutive_run_ge_3(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    # Balanced counts (3 each) but 3 consecutive A's at start
    keys = ["A", "A", "A", "B", "C", "D", "B", "C", "D", "B", "C", "D"]
    for it, k in zip(items, keys):
        it["key"] = k
    p = tmp_path / "run3.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "consecutive_key_run" in res.stdout


def test_fail_longest_choice_bias(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    # Make the keyed option strictly longest in 6/12 = 50% (> 0.25 + 0.10 = 0.35)
    for it in items[:6]:
        k = it["key"]
        it["options"][k] = it["options"][k] + " extended specification"
    p = tmp_path / "longest_bias.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "longest_choice_bias" in res.stdout


def test_fail_banned_all_of_the_above(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    items[3]["options"]["D"] = "All of the above"
    p = tmp_path / "banned.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "banned_option_phrase" in res.stdout


def test_fail_rationale_stuffed_option(tmp_path: Path) -> None:
    # Single rationale-stuffed option -> minor (passes default, fails --strict)
    items_one = make_balanced_items(12)
    items_one[0]["options"]["A"] = "Use higher steel ratio because it increases ductility"
    p1 = tmp_path / "rationale_one.json"
    p1.write_text(json.dumps({"items": items_one}), encoding="utf-8")

    res_strict = run_cli(str(p1), "--strict")
    assert res_strict.returncode == 1
    assert "verbose_or_rationale_options" in res_strict.stdout

    # Two rationale-stuffed options -> critical (fails even without --strict)
    items_two = make_balanced_items(12)
    items_two[0]["options"]["A"] = "Use higher steel ratio because it increases ductility"
    items_two[1]["options"]["B"] = "Reduce stirrup spacing which ensures shear capacity"
    p2 = tmp_path / "rationale_two.json"
    p2.write_text(json.dumps({"items": items_two}), encoding="utf-8")

    res_crit = run_cli(str(p2))
    assert res_crit.returncode == 1
    assert "[CRITICAL] verbose_or_rationale_options" in res_crit.stdout


def test_fail_stray_markdown_in_txt(tmp_path: Path) -> None:
    txt = render_clean_txt(make_balanced_items(12))
    txt = "## Quiz Heading\n\n" + txt.replace("structural design", "**structural design**", 1)
    p = tmp_path / "stray_md.txt"
    p.write_text(txt, encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "stray_markdown" in res.stdout


def test_fail_stray_html_in_txt(tmp_path: Path) -> None:
    txt = render_clean_txt(make_balanced_items(12)) + "\n<div class='footer'>End</div>\n"
    p = tmp_path / "stray_html.txt"
    p.write_text(txt, encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "stray_html" in res.stdout


def test_fail_leaked_key_in_student_only_html(tmp_path: Path) -> None:
    # Contains embedded items with keys while audited with --student-only
    p = tmp_path / "leaked_student.html"
    p.write_text(render_clean_html(make_balanced_items(12), embed_style="script_json"), encoding="utf-8")

    res = run_cli(str(p), "--student-only")
    assert res.returncode == 1
    assert "student_only_leakage" in res.stdout


def test_fail_leaked_key_in_student_only_txt(tmp_path: Path) -> None:
    p = tmp_path / "leaked_student.txt"
    p.write_text(render_clean_txt(make_balanced_items(12), student_only=False), encoding="utf-8")

    res = run_cli(str(p), "--student-only")
    assert res.returncode == 1
    assert "student_only_leakage" in res.stdout


def test_fail_missing_flex_wrap_nowrap_in_html(tmp_path: Path) -> None:
    p = tmp_path / "no_nowrap.html"
    p.write_text(
        render_clean_html(make_balanced_items(12), include_nowrap=False),
        encoding="utf-8",
    )

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "missing_single_row_toolbar_css" in res.stdout


def test_fail_external_cdn_and_missing_print_css_in_html(tmp_path: Path) -> None:
    p = tmp_path / "cdn_no_print.html"
    p.write_text(
        render_clean_html(
            make_balanced_items(12),
            include_print=False,
            external_cdn='<script src="https://cdn.example.com/lib.js"></script>',
        ),
        encoding="utf-8",
    )

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "external_cdn_dependency" in res.stdout
    assert "missing_print_media_query" in res.stdout
    assert "missing_print_break_inside_avoid" in res.stdout


def test_fail_duplicate_stem_and_option(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    items[1]["stem"] = items[0]["stem"]
    items[2]["options"]["B"] = items[2]["options"]["A"]
    p = tmp_path / "dupes.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "duplicate_stem" in res.stdout
    assert "duplicate_option" in res.stdout


def test_fail_skeletal_instructor_notes(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    items[4]["instructor_notes"]["explanation"] = "Because A."
    p = tmp_path / "short_notes.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res = run_cli(str(p))
    assert res.returncode == 1
    assert "incomplete_instructor_notes" in res.stdout


def test_fail_expected_count_mismatch(tmp_path: Path) -> None:
    p = tmp_path / "count.json"
    p.write_text(json.dumps({"items": make_balanced_items(12)}), encoding="utf-8")

    res = run_cli(str(p), "--expected-count", "15")
    assert res.returncode == 1
    assert "item_count_mismatch" in res.stdout


def test_instructor_copy_zero_notes_fails_strict_but_student_only_passes(tmp_path: Path) -> None:
    # Instructor copy with keys but zero instructor_notes
    inst_items = make_balanced_items(12, include_notes=False, include_keys=True)
    p_inst = tmp_path / "inst_no_notes.json"
    p_inst.write_text(json.dumps({"items": inst_items}), encoding="utf-8")

    res_strict = run_cli(str(p_inst), "--strict")
    assert res_strict.returncode == 1
    assert "missing_instructor_notes" in res_strict.stdout

    # Student-only copy with neither keys nor instructor_notes passes --strict --student-only
    stu_items = make_balanced_items(12, include_notes=False, include_keys=False)
    p_stu = tmp_path / "stu_no_notes.json"
    p_stu.write_text(json.dumps({"items": stu_items}), encoding="utf-8")

    res_stu = run_cli(str(p_stu), "--student-only", "--strict")
    assert res_stu.returncode == 0


def test_missing_distractor_diagnostics_fails_strict(tmp_path: Path) -> None:
    items = make_balanced_items(12)
    items[2]["instructor_notes"]["distractor_diagnostics"] = {}
    p = tmp_path / "empty_diag.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")

    res_strict = run_cli(str(p), "--strict")
    assert res_strict.returncode == 1
    assert "missing_distractor_diagnostics" in res_strict.stdout


def test_pdf_exam_template_layout_and_hygiene() -> None:
    template = SCRIPT_PATH.parent.parent / "references" / "pdf-exam-template.html"
    html = template.read_text(encoding="utf-8")
    assert "\u2014" not in html
    assert "http://" not in html and "https://" not in html
    for token in (
        "@page", "size: A4", "margin: 11mm 12mm 13mm", "@bottom-right",
        'content: "Page " counter(page) " of " counter(pages)',
        "display: flex", "flex-wrap: nowrap", "border-bottom: 1pt solid var(--rule)",
        "h1.exam-title", "text-align: center", "font-size: 12pt", "border: none",
        ".exam-instructions", "text-align: left", "font-size: 10pt",
        "column-count: 2", "column-gap: 16pt", "column-rule: none", "line-height: 1.26",
        "break-inside: avoid", "margin-bottom: 6pt",
        ".choices-4col", ".choices-2col", ".choices-1col",
        "C#:", "Name:", "Date:", "Schedule:", "Course:", "Course Number:", "Instructions:",
    ):
        assert token in html, token
    assert html.count('class="meta-row"') == 2
    assert "<script" not in html.lower() and "@import" not in html.lower()
    assert "Answer Key" not in html and "Instructor Notes" not in html


@pytest.mark.parametrize("notation,category", [
    ("epsilon_t", "spelled_greek"), ("phi = 0.90", "spelled_greek"),
    ("sigma stress", "spelled_greek"), ("w_D", "ascii_sub_sup"),
    ("M_u", "ascii_sub_sup"), ("L^2", "ascii_sub_sup"),
    ("10^-3", "ascii_sub_sup"), ("(x+1)^2", "ascii_sub_sup"),
    (">=", "ascii_operator"), ("&lt;=", "ascii_operator"),
    ("!=", "ascii_operator"), ("+/-", "ascii_operator"),
    ("phi * S_n", "ascii_operator"), ("w_u * L", "ascii_operator"),
    ("3 * 4", "ascii_operator"), (r"\phi", "raw_latex"),
    (r"\epsilon_t", "raw_latex"), (r"\frac{a}{b}", "raw_latex"),
    ("$x$", "raw_latex"), ("$x+1$", "raw_latex"), ("$$x^2$$", "raw_latex"),
    ("$x - y$", "raw_latex"), (r"\(x+y\)", "raw_latex"), (r"\[x+y\]", "raw_latex"),
])
def test_math_notation_critical_standard_and_strict(tmp_path: Path, notation: str, category: str) -> None:
    items = make_balanced_items()
    items[0]["stem"] += " " + notation
    p = tmp_path / "bank.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")
    audit = tmp_path / "audit.json"
    for flags in ((), ("--strict",)):
        result = run_cli(str(p), "--json-out", str(audit), *flags)
        assert result.returncode == 1, result.stdout
        report = json.loads(audit.read_text(encoding="utf-8"))
        assert report["status"] == "FAIL"
        assert any(d["code"] == "raw_ascii_math_notation" for d in report["critical_defects"])
        assert any(v["category"] == category and v["field"] == "stem" and v["item_id"] == "1"
                   for v in report["metrics"]["math_notation_violations"])
        assert report["metrics"]["math_notation_check_bypassed"] is False
        assert "MathViolations=" in result.stdout


@pytest.mark.parametrize("format_name", ["json", "html", "txt"])
def test_math_notes_and_options_scan_all_formats(tmp_path: Path, format_name: str) -> None:
    items = make_balanced_items()
    items[0]["options"]["B"] = "Unfactored load w_D on beam"
    items[1]["instructor_notes"]["solution"] += " Apply L^2."
    items[2]["instructor_notes"]["distractor_diagnostics"]["A"] = "Incorrect substitution: phi = 0.90."
    items[3]["instructor_notes"]["explanation"] += " Check M_u."
    p = tmp_path / f"bank.{format_name}"
    text = json.dumps({"items": items}) if format_name == "json" else (
        render_clean_html(items) if format_name == "html" else render_clean_txt(items)
    )
    p.write_text(text, encoding="utf-8")
    audit = tmp_path / "audit.json"
    result = run_cli(str(p), "--strict", "--json-out", str(audit))
    assert result.returncode == 1
    hits = json.loads(audit.read_text(encoding="utf-8"))["metrics"]["math_notation_violations"]
    assert any(v["field"] == "options.B" and v["match"] == "w_D" for v in hits)
    for item_id, token in (("2", "L^2"), ("3", "phi"), ("4", "M_u")):
        assert any(v["item_id"] == item_id and v["field"].startswith("instructor_notes")
                   and v["match"] == token for v in hits), hits
    assert p.read_text(encoding="utf-8") == text


@pytest.mark.parametrize("format_name", ["json", "html", "txt"])
def test_math_clean_and_exempt_prose_strict(tmp_path: Path, format_name: str) -> None:
    items = make_balanced_items()
    rendered = "φS<sub>n</sub> ≥ U and ε<sub>t</sub> ≤ 0.003; L²; w<sub>D</sub>" if format_name != "txt" else "φSₙ ≥ U and εₜ ≤ 0.003; L²; dead load"
    items[0]["stem"] += " " + rendered
    items[1]["stem"] += " beta version, alpha release, delta airline, pi day, gamma ray, omega-3."
    items[2]["stem"] += " Costs $19.99 to $49.99; see https://example.test/x_y?q=a!=b."
    items[3]["stem"] += " Code: " + ("<code>x >= 0; max_val</code>" if format_name != "txt" else "\x60x >= 0; max_val\x60")
    items[4]["stem"] += " instructor_notes and student_only are identifiers."
    if format_name != "txt":
        items[5]["stem"] += " <math><msup><mi>L</mi><mn>2</mn></msup></math>"
        items[6]["stem"] += (r' <math><semantics><msup><mi>L</mi><mn>2</mn></msup>'
                             r'<annotation encoding="application/x-tex">L^2</annotation></semantics></math>')
    p = tmp_path / f"bank.{format_name}"
    p.write_text(json.dumps({"items": items}) if format_name == "json" else (
        render_clean_html(items) if format_name == "html" else render_clean_txt(items)
    ), encoding="utf-8")
    audit = tmp_path / "audit.json"
    result = run_cli(str(p), "--strict", "--json-out", str(audit))
    assert result.returncode == 0, result.stdout
    assert json.loads(audit.read_text(encoding="utf-8"))["metrics"]["math_notation_violations"] == []
    assert "MathViolations=0" in result.stdout


def test_math_bypass_only_disables_math_gate(tmp_path: Path) -> None:
    items = make_balanced_items()
    items[0]["stem"] += r" epsilon_t >= 0.003; L^2; \phi"
    p = tmp_path / "bank.json"
    audit = tmp_path / "audit.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")
    result = run_cli(str(p), "--strict", "--allow-ascii-math", "--json-out", str(audit))
    assert result.returncode == 0, result.stdout
    report = json.loads(audit.read_text(encoding="utf-8"))
    assert report["metrics"]["math_notation_check_bypassed"] is True
    assert report["metrics"]["math_notation_violations"] == []
    assert "MathCheckBypassed=true" in result.stdout
    items[0]["options"]["B"] = "All of the above"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")
    result = run_cli(str(p), "--strict", "--allow-ascii-math", "--json-out", str(audit))
    assert result.returncode == 1
    report = json.loads(audit.read_text(encoding="utf-8"))
    assert any(d["code"] == "banned_option_phrase" for d in report["critical_defects"])


def test_math_gate_student_only_without_keys(tmp_path: Path) -> None:
    items = make_balanced_items(include_notes=False, include_keys=False)
    items[0]["stem"] += " Compute M_u."
    p = tmp_path / "student.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")
    result = run_cli(str(p), "--student-only", "--strict")
    assert result.returncode == 1
    assert "raw_ascii_math_notation" in result.stdout


@pytest.mark.parametrize("format_name", ["json", "html", "txt"])
def test_empty_or_unparseable_bank_cannot_pass(tmp_path: Path, format_name: str) -> None:
    p = tmp_path / f"empty.{format_name}"
    content = {"json": '{"items":[]}', "html": render_clean_html(None, extra_body="<p>Compute M_u.</p>"), "txt": "No numbered questions."}[format_name]
    p.write_text(content, encoding="utf-8")
    for flags in ((), ("--strict", "--allow-ascii-math")):
        result = run_cli(str(p), *flags)
        assert result.returncode == 1, result.stdout
        assert "no_auditable_items" in result.stdout


def test_mathml_visible_notation_is_still_checked(tmp_path: Path) -> None:
    items = make_balanced_items()
    items[0]["stem"] += '<math><semantics><mi>w_D</mi><annotation encoding="application/x-tex">w_D</annotation></semantics></math>'
    p = tmp_path / "bank.json"
    p.write_text(json.dumps({"items": items}), encoding="utf-8")
    result = run_cli(str(p), "--strict")
    assert result.returncode == 1
    assert "raw_ascii_math_notation" in result.stdout


def test_audit_report_cannot_overwrite_input(tmp_path: Path) -> None:
    p = tmp_path / "bank.json"
    content = json.dumps({"items": make_balanced_items()})
    p.write_text(content, encoding="utf-8")
    alias = tmp_path / "alias.json"
    alias.hardlink_to(p)
    for output in (p, alias):
        result = run_cli(str(p), "--json-out", str(output))
        assert result.returncode == 1
        assert "must not refer to the audited input file" in result.stderr
        assert p.read_text(encoding="utf-8") == content
