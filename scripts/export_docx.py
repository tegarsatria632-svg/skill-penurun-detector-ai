#!/usr/bin/env python3
"""Inspect .docx templates and export academic text preserving template layout, native italics, and List Number."""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from guardrails import normalize_numbering, sanitize_unicode

_ITALIC_SPAN_RE = re.compile(r"\*([^*\n]+?)\*")
_NUMBERED_ITEM_RE = re.compile(r"^\s*\d+\.\s+(.*)$")
_HEADING_LINE_RE = re.compile(r"^(#{1,3})\s+(.*)$")
_W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _emu_to_cm(val) -> float | None:
    if val is None:
        return None
    return round(val.cm, 2)


def _pt_val(val) -> float | None:
    if val is None:
        return None
    return round(val.pt, 1)


def _alignment_name(val) -> str | None:
    if val is None:
        return None
    return str(val).split(".")[-1].split("(")[0].strip()


def _detect_columns(section) -> int:
    cols = section._sectPr.find(f"{_W_NS}cols")
    if cols is not None:
        num = cols.attrib.get(f"{_W_NS}num")
        if num and num.isdigit():
            return int(num)
    return 1


def _detect_body_fallback(doc) -> dict[str, Any]:
    """Read direct formatting from the first substantial body paragraph in case styles were overridden manually."""
    info: dict[str, Any] = {}
    for p in doc.paragraphs:
        if not p.text or len(p.text.strip().split()) < 6:
            continue
        style_name = (p.style.name or "").lower() if p.style else ""
        if "heading" in style_name or "title" in style_name:
            continue
        pf = p.paragraph_format
        if pf.line_spacing is not None:
            info["line_spacing"] = pf.line_spacing if isinstance(pf.line_spacing, (int, float)) else _pt_val(pf.line_spacing)
        if pf.space_before is not None:
            info["space_before_pt"] = _pt_val(pf.space_before)
        if pf.space_after is not None:
            info["space_after_pt"] = _pt_val(pf.space_after)
        if pf.first_line_indent is not None:
            info["first_line_indent_cm"] = _emu_to_cm(pf.first_line_indent)
        if p.alignment is not None:
            info["alignment"] = _alignment_name(p.alignment)
        for run in p.runs:
            if run.text and run.text.strip():
                if run.font.name:
                    info["font_name"] = run.font.name
                if run.font.size is not None:
                    info["font_size_pt"] = _pt_val(run.font.size)
                break
        if info:
            break
    return info


def inspect_docx_template(template_path: Path) -> dict[str, Any]:
    """Extract actual page size, margins, columns, headers/footers, and typography from a .docx template."""
    try:
        from docx import Document
    except ImportError as exc:
        raise RuntimeError(
            "Paket python-docx belum terpasang. Jalankan: pip install python-docx"
        ) from exc

    doc = Document(str(template_path))
    sec = doc.sections[0]
    normal = doc.styles["Normal"]
    normal_pf = normal.paragraph_format
    body_fallback = _detect_body_fallback(doc)

    heading_styles: dict[str, Any] = {}
    for level in ("Heading 1", "Heading 2", "Heading 3"):
        if level in doc.styles:
            st = doc.styles[level]
            heading_styles[level] = {
                "font_name": st.font.name,
                "font_size_pt": _pt_val(st.font.size),
                "bold": st.font.bold,
                "alignment": _alignment_name(st.paragraph_format.alignment),
            }

    header_texts = [p.text.strip() for p in sec.header.paragraphs if p.text and p.text.strip()]
    footer_texts = [p.text.strip() for p in sec.footer.paragraphs if p.text and p.text.strip()]

    return {
        "template_file": str(template_path),
        "page": {
            "width_cm": _emu_to_cm(sec.page_width),
            "height_cm": _emu_to_cm(sec.page_height),
            "orientation": _alignment_name(sec.orientation),
            "columns": _detect_columns(sec),
            "margins_cm": {
                "top": _emu_to_cm(sec.top_margin),
                "bottom": _emu_to_cm(sec.bottom_margin),
                "left": _emu_to_cm(sec.left_margin),
                "right": _emu_to_cm(sec.right_margin),
            },
            "has_header": bool(header_texts),
            "has_footer": bool(footer_texts),
        },
        "normal_style": {
            "font_name": normal.font.name or body_fallback.get("font_name"),
            "font_size_pt": _pt_val(normal.font.size) or body_fallback.get("font_size_pt"),
            "line_spacing": (
                normal_pf.line_spacing
                if isinstance(normal_pf.line_spacing, (int, float))
                else _pt_val(normal_pf.line_spacing)
            )
            or body_fallback.get("line_spacing"),
            "space_before_pt": _pt_val(normal_pf.space_before) or body_fallback.get("space_before_pt"),
            "space_after_pt": _pt_val(normal_pf.space_after) or body_fallback.get("space_after_pt"),
            "alignment": _alignment_name(normal_pf.alignment) or body_fallback.get("alignment"),
            "first_line_indent_cm": _emu_to_cm(normal_pf.first_line_indent)
            or body_fallback.get("first_line_indent_cm"),
        },
        "heading_styles": heading_styles,
        "body_direct_overrides": body_fallback,
    }


def _clear_body_preserve_sectpr(doc) -> None:
    """Remove template sample paragraphs/tables while preserving page setup, margins, columns, and headers/footers."""
    body = doc.element.body
    for child in list(body):
        if child.tag != f"{_W_NS}sectPr":
            body.remove(child)


def _add_formatted_runs(
    paragraph,
    text: str,
    fallback_font_name: str | None = None,
    fallback_font_size_pt: float | None = None,
) -> None:
    from docx.shared import Pt

    def _style_run(run) -> None:
        if fallback_font_name:
            run.font.name = fallback_font_name
        if fallback_font_size_pt:
            run.font.size = Pt(fallback_font_size_pt)

    cursor = 0
    for match in _ITALIC_SPAN_RE.finditer(text):
        start, end = match.span()
        if start > cursor:
            seg = text[cursor:start].replace("*", "")
            if seg:
                r = paragraph.add_run(seg)
                _style_run(r)
        italic_text = match.group(1).replace("*", "")
        if italic_text:
            r = paragraph.add_run(italic_text)
            r.italic = True
            _style_run(r)
        cursor = end
    if cursor < len(text):
        tail = text[cursor:].replace("*", "")
        if tail:
            r = paragraph.add_run(tail)
            _style_run(r)


def _apply_direct_body_format(paragraph, direct_fmt: dict[str, Any], is_list: bool = False) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm, Pt

    pf = paragraph.paragraph_format
    if direct_fmt.get("line_spacing") is not None:
        pf.line_spacing = direct_fmt["line_spacing"]
    if direct_fmt.get("space_before_pt") is not None:
        pf.space_before = Pt(direct_fmt["space_before_pt"])
    if direct_fmt.get("space_after_pt") is not None:
        pf.space_after = Pt(direct_fmt["space_after_pt"])
    if not is_list and direct_fmt.get("first_line_indent_cm") is not None:
        pf.first_line_indent = Cm(direct_fmt["first_line_indent_cm"])
    align_name = direct_fmt.get("alignment")
    if align_name and hasattr(WD_ALIGN_PARAGRAPH, align_name):
        paragraph.alignment = getattr(WD_ALIGN_PARAGRAPH, align_name)


def _clean_line_preserving_heading(line: str) -> tuple[int, str]:
    """Preserve markdown heading level (#, ##, ###) when mapping onto template heading styles."""
    m = _HEADING_LINE_RE.match(line.strip())
    if m:
        level = len(m.group(1))
        cleaned_body, _ = sanitize_unicode(m.group(2))
        return level, cleaned_body
    cleaned_body, _ = sanitize_unicode(line)
    return 0, cleaned_body


def export_docx(
    text: str,
    output_path: Path,
    title: str = "Hasil Suntingan Akademik",
    template_path: Path | None = None,
) -> dict[str, Any] | None:
    try:
        from docx import Document
        from docx.shared import Cm, Pt
    except ImportError as exc:
        raise RuntimeError(
            "Paket python-docx belum terpasang. Jalankan: pip install python-docx"
        ) from exc

    template_spec: dict[str, Any] | None = None
    direct_fmt: dict[str, Any] = {}
    fallback_font_name: str | None = None
    fallback_font_size_pt: float | None = None

    if template_path is not None:
        template_spec = inspect_docx_template(template_path)
        doc = Document(str(template_path))
        normal_style = doc.styles["Normal"]
        direct_fmt = template_spec.get("body_direct_overrides", {})
        # Apply direct body font/size only when Normal style did not define them explicitly.
        if not normal_style.font.name and direct_fmt.get("font_name"):
            fallback_font_name = direct_fmt["font_name"]
        if normal_style.font.size is None and direct_fmt.get("font_size_pt"):
            fallback_font_size_pt = direct_fmt["font_size_pt"]
        _clear_body_preserve_sectpr(doc)
    else:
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

    prepped = normalize_numbering(text.replace("\r\n", "\n"))
    blocks = [b.strip() for b in re.split(r"\n{2,}", prepped) if b.strip()]

    for block in blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        has_numbered = any(_NUMBERED_ITEM_RE.match(line) for line in lines)

        if has_numbered or any(_HEADING_LINE_RE.match(line) for line in lines):
            for line in lines:
                level, cleaned_line = _clean_line_preserving_heading(line)
                if level > 0 and template_path is not None:
                    style_key = f"Heading {level}"
                    p = doc.add_paragraph(
                        style=style_key if style_key in doc.styles else None
                    )
                    _add_formatted_runs(p, cleaned_line)
                    continue

                num_match = _NUMBERED_ITEM_RE.match(cleaned_line)
                if num_match:
                    list_style = "List Number" if "List Number" in doc.styles else None
                    p = doc.add_paragraph(style=list_style)
                    item_text = (
                        num_match.group(1).strip() if list_style else cleaned_line
                    )
                    _add_formatted_runs(p, item_text, fallback_font_name, fallback_font_size_pt)
                    if template_path is None:
                        p.paragraph_format.line_spacing = 1.5
                        p.paragraph_format.space_after = Pt(4)
                    elif direct_fmt:
                        _apply_direct_body_format(p, direct_fmt, is_list=True)
                else:
                    p = doc.add_paragraph()
                    _add_formatted_runs(p, cleaned_line, fallback_font_name, fallback_font_size_pt)
                    if template_path is None:
                        p.paragraph_format.line_spacing = 1.5
                        p.paragraph_format.space_after = Pt(6)
                    elif direct_fmt:
                        _apply_direct_body_format(p, direct_fmt, is_list=False)
        else:
            joined_clean, _ = sanitize_unicode(" ".join(lines))
            p = doc.add_paragraph()
            _add_formatted_runs(p, joined_clean, fallback_font_name, fallback_font_size_pt)
            if template_path is None:
                p.paragraph_format.line_spacing = 1.5
                p.paragraph_format.space_after = Pt(8)
            elif direct_fmt:
                _apply_direct_body_format(p, direct_fmt, is_list=False)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    return template_spec


def export_txt(text: str, output_path: Path) -> None:
    clean_text, _ = sanitize_unicode(text)
    clean_text = normalize_numbering(clean_text)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(clean_text.replace("*", ""), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect .docx templates and export academic text with native italics, List Number, and template preservation."
    )
    parser.add_argument(
        "--inspect-template",
        default=None,
        help="Inspect a .docx template and print its page size, margins, columns, and typography as JSON.",
    )
    parser.add_argument("--input", default=None, help="Path to cleaned markdown-italic text file.")
    parser.add_argument("--output", default=None, help="Destination file path (.docx or .txt).")
    parser.add_argument(
        "--template",
        default=None,
        help="Optional .docx template file whose page size, margins, columns, styles, and headers/footers will be applied.",
    )
    parser.add_argument("--title", default="Hasil Suntingan Akademik", help="Document title metadata.")
    args = parser.parse_args()

    if args.inspect_template:
        spec = inspect_docx_template(Path(args.inspect_template))
        print(json.dumps(spec, ensure_ascii=False, indent=2))
        return 0

    if not args.input or not args.output:
        parser.error("Argumen --input dan --output wajib diisi (kecuali memakai --inspect-template).")

    text = Path(args.input).read_text(encoding="utf-8")
    out_path = Path(args.output)
    template_path = Path(args.template) if args.template else None

    if out_path.suffix.lower() == ".txt":
        export_txt(text, out_path)
    else:
        spec = export_docx(text, out_path, title=args.title, template_path=template_path)
        if spec is not None:
            p = spec["page"]
            m = p["margins_cm"]
            n = spec["normal_style"]
            print(
                f"Template diterapkan: {p['width_cm']}x{p['height_cm']} cm | "
                f"margin T/B/L/R={m['top']}/{m['bottom']}/{m['left']}/{m['right']} cm | "
                f"kolom={p['columns']} | font={n['font_name']} {n['font_size_pt']}pt | "
                f"spasi={n['line_spacing']}"
            )

    print(f"Tersimpan: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
