#!/usr/bin/env python3
"""Export humanized Indonesian academic text to Word (.docx) with native italics & List Number, or clean .txt."""

import argparse
import re
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from guardrails import normalize_numbering, sanitize_unicode

_ITALIC_SPAN_RE = re.compile(r"\*([^*\n]+?)\*")
_NUMBERED_ITEM_RE = re.compile(r"^\s*\d+\.\s+(.*)$")


def _add_formatted_runs(paragraph, text: str) -> None:
    cursor = 0
    for match in _ITALIC_SPAN_RE.finditer(text):
        start, end = match.span()
        if start > cursor:
            seg = text[cursor:start].replace("*", "")
            if seg:
                paragraph.add_run(seg)
        italic_text = match.group(1).replace("*", "")
        if italic_text:
            run = paragraph.add_run(italic_text)
            run.italic = True
        cursor = end
    if cursor < len(text):
        tail = text[cursor:].replace("*", "")
        if tail:
            paragraph.add_run(tail)


def export_docx(text: str, output_path: Path, title: str = "Hasil Suntingan Akademik") -> None:
    try:
        from docx import Document
        from docx.shared import Cm, Pt
    except ImportError as exc:
        raise RuntimeError(
            "Paket python-docx belum terpasang. Jalankan: pip install python-docx"
        ) from exc

    clean_text, _ = sanitize_unicode(text)
    clean_text = normalize_numbering(clean_text)

    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.54)
        section.bottom_margin = Cm(2.54)
        section.left_margin = Cm(2.54)
        section.right_margin = Cm(2.54)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(12)

    doc.core_properties.title = title
    doc.core_properties.author = "skill-penurun-detector-ai"

    blocks = [b.strip() for b in clean_text.split("\n\n") if b.strip()]
    for block in blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        if any(_NUMBERED_ITEM_RE.match(line) for line in lines):
            for line in lines:
                num_match = _NUMBERED_ITEM_RE.match(line)
                if num_match:
                    p = doc.add_paragraph(style="List Number")
                    _add_formatted_runs(p, num_match.group(1).strip())
                    p.paragraph_format.line_spacing = 1.5
                    p.paragraph_format.space_after = Pt(4)
                else:
                    p = doc.add_paragraph()
                    _add_formatted_runs(p, line)
                    p.paragraph_format.line_spacing = 1.5
                    p.paragraph_format.space_after = Pt(6)
        else:
            joined = " ".join(lines)
            p = doc.add_paragraph()
            _add_formatted_runs(p, joined)
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_after = Pt(8)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))


def export_txt(text: str, output_path: Path) -> None:
    clean_text, _ = sanitize_unicode(text)
    clean_text = normalize_numbering(clean_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(clean_text.replace("*", ""), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Export academic text to Word (.docx) with native italics and List Number, or clean .txt."
    )
    parser.add_argument("--input", required=True, help="Path to cleaned markdown-italic text file.")
    parser.add_argument("--output", required=True, help="Destination file path (.docx or .txt).")
    parser.add_argument("--title", default="Hasil Suntingan Akademik", help="Document title metadata.")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    out_path = Path(args.output)
    if out_path.suffix.lower() == ".txt":
        export_txt(text, out_path)
    else:
        export_docx(text, out_path, title=args.title)

    print(f"Tersimpan: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
