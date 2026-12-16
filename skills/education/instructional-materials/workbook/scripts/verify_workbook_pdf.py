#!/usr/bin/env python3
"""Read-only deterministic verification for print-first PDF workbooks."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

A4_WIDTH_PT = 595.28
A4_HEIGHT_PT = 841.89
DIM_TOLERANCE_PT = 12.0


def count_bookmarks(outlines):
    """Recursively count nested PDF outline bookmark items."""
    total = 0
    for item in outlines or []:
        if isinstance(item, list):
            total += count_bookmarks(item)
        else:
            total += 1
    return total


def verify_pdf(
    pdf_path: Path,
    min_chars: int = 350,
    min_bookmarks: int = 20,
    require_a4: bool = True,
):
    """Inspect a saved PDF workbook and return structured verification telemetry."""
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError(
            "pypdf is required to inspect PDF workbooks; install pypdf before auditing."
        ) from exc

    raw = pdf_path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    reader = PdfReader(str(pdf_path))
    num_pages = len(reader.pages)

    sparse_pages = []
    non_a4_pages = []
    hygiene_hits = []
    total_words = 0
    total_images = 0
    figure_numbers = set()

    hygiene_patterns = (
        ("placeholder", re.compile(r"\b(?:TODO|TBD|FIXME|Lorem ipsum)\b", re.I)),
        ("raw_heading", re.compile(r"(?m)^\s*#{2,6}\s+\S")),
        ("raw_bold", re.compile(r"\*\*[^*\n]{2,60}\*\*")),
    )

    for idx, page in enumerate(reader.pages, start=1):
        box = page.mediabox
        w = float(box.width)
        h = float(box.height)
        is_a4_portrait = (
            abs(w - A4_WIDTH_PT) <= DIM_TOLERANCE_PT
            and abs(h - A4_HEIGHT_PT) <= DIM_TOLERANCE_PT
        )
        is_a4_landscape = (
            abs(w - A4_HEIGHT_PT) <= DIM_TOLERANCE_PT
            and abs(h - A4_WIDTH_PT) <= DIM_TOLERANCE_PT
        )
        if require_a4 and not (is_a4_portrait or is_a4_landscape):
            non_a4_pages.append({"page": idx, "width_pt": round(w, 2), "height_pt": round(h, 2)})

        text = (page.extract_text() or "").strip()
        char_count = len(text)
        total_words += len(text.split())
        if char_count < min_chars:
            sparse_pages.append({"page": idx, "chars": char_count})

        try:
            total_images += len(page.images)
        except Exception:
            pass

        for match in re.finditer(r"\bFigure\s+(\d+)\b", text):
            figure_numbers.add(int(match.group(1)))

        for label, pattern in hygiene_patterns:
            if pattern.search(text):
                hygiene_hits.append({"page": idx, "type": label})

    bookmark_count = count_bookmarks(getattr(reader, "outline", []))

    errors = []
    if num_pages == 0:
        errors.append("PDF has 0 pages")
    if sparse_pages:
        errors.append(f"{len(sparse_pages)} sparse page(s) below {min_chars} chars")
    if non_a4_pages:
        errors.append(f"{len(non_a4_pages)} page(s) deviate from A4 dimensions")
    if bookmark_count < min_bookmarks:
        errors.append(f"Outline bookmarks {bookmark_count} below minimum {min_bookmarks}")
    if hygiene_hits:
        errors.append(f"{len(hygiene_hits)} text hygiene issue(s) detected")

    return {
        "file": str(pdf_path),
        "sha256": sha256,
        "bytes": len(raw),
        "pages": num_pages,
        "total_words": total_words,
        "embedded_images": total_images,
        "figure_numbers_found": sorted(figure_numbers),
        "bookmarks": bookmark_count,
        "sparse_pages": sparse_pages,
        "non_a4_pages": non_a4_pages,
        "hygiene_hits": hygiene_hits,
        "errors": errors,
        "verdict": "PASS" if not errors else "FAIL",
    }


def main():
    parser = argparse.ArgumentParser(
        description="Read-only deterministic verification for compiled PDF workbooks."
    )
    parser.add_argument("pdf", type=Path, help="Path to the compiled PDF workbook.")
    parser.add_argument(
        "--min-chars",
        type=int,
        default=350,
        help="Minimum extracted characters per page before flagging sparse (default: 350).",
    )
    parser.add_argument(
        "--min-bookmarks",
        type=int,
        default=20,
        help="Minimum required PDF outline bookmarks (default: 20).",
    )
    parser.add_argument(
        "--allow-non-a4",
        action="store_true",
        help="Skip strict A4 page dimension enforcement.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON report.")
    args = parser.parse_args()

    if not args.pdf.is_file():
        print(f"ERROR: PDF not found: {args.pdf}", file=sys.stderr)
        return 2

    try:
        report = verify_pdf(
            args.pdf,
            min_chars=args.min_chars,
            min_bookmarks=args.min_bookmarks,
            require_a4=not args.allow_non_a4,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(
            f"{report['verdict']}: {report['pages']} pages, "
            f"{report['total_words']} words, {report['bookmarks']} bookmarks, "
            f"{len(report['sparse_pages'])} sparse pages (sha256={report['sha256'][:12]})"
        )
        for err in report["errors"]:
            print("FAIL:", err)
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
