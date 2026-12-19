#!/usr/bin/env python3
"""Inspect .docx templates and export academic text preserving template layout, native italics, and List Number."""

import argparse
import csv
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
_NUMBERED_ITEM_RE = re.compile(r"^\s*(\d+)\.\s+(.*)$")
_HEADING_LINE_RE = re.compile(r"^(#{1,3})\s+(.*)$")
_IMAGE_DIRECTIVE_RE = re.compile(r"^\[IMAGE:\s*([^|\]]+?)\s*(?:\|\s*([^\]]*))?\]$", re.IGNORECASE)
_TABLE_DIRECTIVE_RE = re.compile(r"^\[TABLE:\s*([^|\]]+?)\s*(?:\|\s*([^\]]*))?\]$", re.IGNORECASE)
_TOC_DIRECTIVE_RE = re.compile(r"^\[(?:TOC|DAFTAR\s+ISI)\]$", re.IGNORECASE)
_EQUATION_DIRECTIVE_RE = re.compile(r"^\[EQUATION:\s*([^|\]]+?)\s*(?:\|\s*([^\]]*))?\]$", re.IGNORECASE)
_DISPLAY_LATEX_RE = re.compile(r"^\$\$\s*(.+?)\s*\$\$(?:\s*(\([^)]+\)))?$")
_NUMERIC_CELL_RE = re.compile(r"^[+-]?\d+(?:[.,]\d+)?%?$")
_W_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_M_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
_XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

_LATEX_SYMBOL_MAP: dict[str, str] = {
    "alpha": "\u03b1", "beta": "\u03b2", "gamma": "\u03b3", "delta": "\u03b4",
    "epsilon": "\u03b5", "varepsilon": "\u03b5", "zeta": "\u03b6", "eta": "\u03b7",
    "theta": "\u03b8", "iota": "\u03b9", "kappa": "\u03ba", "lambda": "\u03bb",
    "mu": "\u03bc", "nu": "\u03bd", "xi": "\u03be", "pi": "\u03c0", "rho": "\u03c1",
    "sigma": "\u03c3", "tau": "\u03c4", "upsilon": "\u03c5", "phi": "\u03c6",
    "chi": "\u03c7", "psi": "\u03c8", "omega": "\u03c9",
    "Gamma": "\u0393", "Delta": "\u0394", "Theta": "\u0398", "Lambda": "\u039b",
    "Pi": "\u03a0", "Sigma": "\u03a3", "Phi": "\u03a6", "Psi": "\u03a8", "Omega": "\u03a9",
    "pm": "\u00b1", "mp": "\u2213", "times": "\u00d7", "cdot": "\u22c5", "div": "\u00f7",
    "leq": "\u2264", "le": "\u2264", "geq": "\u2265", "ge": "\u2265",
    "neq": "\u2260", "ne": "\u2260", "approx": "\u2248", "equiv": "\u2261",
    "infty": "\u221e", "partial": "\u2202", "nabla": "\u2207", "in": "\u2208",
    "notin": "\u2209", "subset": "\u2282", "subseteq": "\u2286", "cup": "\u222a",
    "cap": "\u2229", "forall": "\u2200", "exists": "\u2203", "rightarrow": "\u2192",
    "to": "\u2192", "Rightarrow": "\u21d2", "leftrightarrow": "\u2194", "propto": "\u221d",
    "dots": "\u2026", "ldots": "\u2026", "cdots": "\u22ef", "quad": "  ", "qquad": "    ",
}
_LATEX_NARY_MAP: dict[str, str] = {"sum": "\u2211", "prod": "\u220f", "int": "\u222b"}
_LATEX_ACCENT_MAP: dict[str, str] = {
    "bar": "\u0304", "overline": "\u0305", "hat": "\u0302", "tilde": "\u0303", "vec": "\u20d7",
}

# Detect written per-section constraints inside template body text (word counts, keywords, citation styles, captions).
_CONSTRAINT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("batas_kata", re.compile(r"(?:maksimal|maks\.?|minimal|min\.?|antara|terdiri atas|sebanyak)?\s*\d+(?:\s*(?:-|s\.?d\.?|sampai|hingga)\s*\d+)?\s+kata(?:\s+kunci)?", re.IGNORECASE)),
    ("batas_referensi", re.compile(r"(?:minimal|maksimal|sedikitnya)?\s*\d+\s+(?:referensi|pustaka|sumber|rujukan)", re.IGNORECASE)),
    ("gaya_sitasi", re.compile(r"\b(?:APA(?:\s+\d+(?:th|ed)?)?|IEEE|Vancouver|Chicago|Harvard|MLA|Mendeley|Zotero)\b", re.IGNORECASE)),
    ("aturan_caption", re.compile(r"(?:judul|keterangan)\s+(?:tabel|gambar)\s+[^.\n]{3,80}", re.IGNORECASE)),
]
_SECTION_HEADER_HEURISTIC_RE = re.compile(
    r"^(?:BAB\s+[IVX0-9]+|[IVX]+\.\s+[A-Z]|\d+(?:\.\d+)*\.?\s+[A-Z]|ABSTRAK|ABSTRACT|PENDAHULUAN|METODE|METODOLOGI|HASIL|PEMBAHASAN|SIMPULAN|KESIMPULAN|SARAN|UCAPAN TERIMA KASIH|DAFTAR PUSTAKA|REFERENSI)\b"
)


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


def _extract_sections_and_constraints(doc) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, str]]]:
    """Extract ordered section outline, per-section template instructions, table layouts, and written constraints."""
    sections_outline: list[dict[str, Any]] = []
    constraints: list[dict[str, str]] = []
    seen_constraints: set[tuple[str, str]] = set()

    current_section: dict[str, Any] = {
        "heading": "(Bagian Awal / Metadata)",
        "style": "Normal",
        "instructions_preview": [],
    }

    for p in doc.paragraphs:
        raw = (p.text or "").strip()
        if not raw:
            continue
        style_name = p.style.name if p.style else "Normal"
        low_style = style_name.lower()

        # Scan every paragraph for explicit quantitative/editorial constraints written by template authors.
        for c_type, rgx in _CONSTRAINT_PATTERNS:
            for match in rgx.finditer(raw):
                snippet = match.group(0).strip()
                key = (c_type, snippet.lower())
                if key not in seen_constraints:
                    seen_constraints.add(key)
                    constraints.append({
                        "type": c_type,
                        "section": current_section["heading"],
                        "rule_excerpt": snippet,
                    })

        is_heading = (
            "heading" in low_style
            or "title" in low_style
            or "subtitle" in low_style
            or (len(raw.split()) <= 10 and bool(_SECTION_HEADER_HEURISTIC_RE.match(raw)))
        )

        if is_heading:
            if current_section["instructions_preview"] or current_section["heading"] != "(Bagian Awal / Metadata)":
                sections_outline.append(current_section)
            run_font = None
            run_size = None
            for run in p.runs:
                if run.text and run.text.strip():
                    run_font = run.font.name
                    run_size = _pt_val(run.font.size)
                    break
            current_section = {
                "heading": raw,
                "style": style_name,
                "font_name": run_font or (p.style.font.name if p.style else None),
                "font_size_pt": run_size or (_pt_val(p.style.font.size) if p.style else None),
                "alignment": _alignment_name(p.alignment or (p.style.paragraph_format.alignment if p.style else None)),
                "instructions_preview": [],
            }
        else:
            if len(current_section["instructions_preview"]) < 4:
                current_section["instructions_preview"].append(raw[:240])

    if current_section["instructions_preview"] or current_section["heading"] != "(Bagian Awal / Metadata)":
        sections_outline.append(current_section)

    tables_structure: list[dict[str, Any]] = []
    for idx, tbl in enumerate(doc.tables, start=1):
        rows_cnt = len(tbl.rows)
        cols_cnt = len(tbl.columns) if rows_cnt else 0
        preview_rows: list[list[str]] = []
        for row in tbl.rows[:3]:
            preview_rows.append([cell.text.strip()[:80] for cell in row.cells])
        tbl_fmt = _inspect_table_formatting(tbl)
        tables_structure.append({
            "table_index": idx,
            "rows": rows_cnt,
            "cols": cols_cnt,
            "formatting": tbl_fmt,
            "preview_rows": preview_rows,
        })

    return sections_outline, tables_structure, constraints


def _inspect_table_formatting(tbl) -> dict[str, Any]:
    """Detect border pattern (open three-line vs grid), header shading/bold, and cell font from a template table."""
    style_name = tbl.style.name if tbl.style else None
    tbl_pr = tbl._tbl.find(f"{_W_NS}tblPr")
    border_style = "open_three_line"
    if tbl_pr is not None:
        borders = tbl_pr.find(f"{_W_NS}tblBorders")
        if borders is not None:
            ins_v = borders.find(f"{_W_NS}insideV")
            left_b = borders.find(f"{_W_NS}left")
            v_val = ins_v.attrib.get(f"{_W_NS}val", "none") if ins_v is not None else "none"
            l_val = left_b.attrib.get(f"{_W_NS}val", "none") if left_b is not None else "none"
            if v_val not in ("none", "nil") or l_val not in ("none", "nil"):
                border_style = "grid"
        elif style_name and "grid" in style_name.lower():
            border_style = "grid"
    elif style_name and "grid" in style_name.lower():
        border_style = "grid"

    header_bold = True
    header_shading: str | None = None
    font_name: str | None = None
    font_size_pt: float | None = None

    if tbl.rows:
        hdr_row = tbl.rows[0]
        bold_votes: list[bool] = []
        for cell in hdr_row.cells:
            tc_pr = cell._tc.find(f"{_W_NS}tcPr")
            if tc_pr is not None and header_shading is None:
                shd = tc_pr.find(f"{_W_NS}shd")
                if shd is not None:
                    fill = shd.attrib.get(f"{_W_NS}fill")
                    if fill and fill.lower() not in ("auto", "ffffff", "none"):
                        header_shading = fill
            for p in cell.paragraphs:
                for run in p.runs:
                    if run.text and run.text.strip():
                        if run.bold is not None:
                            bold_votes.append(bool(run.bold))
                        if font_name is None and run.font.name:
                            font_name = run.font.name
                        if font_size_pt is None and run.font.size is not None:
                            font_size_pt = _pt_val(run.font.size)
        if bold_votes:
            header_bold = any(bold_votes)

    return {
        "style_name": style_name,
        "border_style": border_style,
        "header_bold": header_bold,
        "header_shading": header_shading,
        "font_name": font_name,
        "font_size_pt": font_size_pt,
    }


def inspect_docx_template(template_path: Path) -> dict[str, Any]:
    """Extract actual page size, margins, columns, typography, section outline, tables, and content rules."""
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
    sections_outline, tables_structure, detected_constraints = _extract_sections_and_constraints(doc)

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
    doc_xml_str = doc.element.body.xml
    has_toc = (
        "TOC " in doc_xml_str
        or any("daftar isi" in p.text.lower() for p in doc.paragraphs if p.text)
    )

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
            "has_toc": has_toc,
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
        "sections_outline": sections_outline,
        "tables_structure": tables_structure,
        "detected_content_constraints": detected_constraints,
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


def _ensure_caption_style(doc) -> str:
    """Return Word's built-in 'Caption' style name, creating it if absent in a custom template."""
    from docx.enum.style import WD_STYLE_TYPE
    from docx.shared import Pt

    if "Caption" in doc.styles:
        return "Caption"
    style = doc.styles.add_style("Caption", WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = doc.styles["Normal"].font.name or "Times New Roman"
    style.font.size = Pt(10)
    return "Caption"


def _enable_update_fields_on_open(doc) -> None:
    """Instruct Word to refresh TOC and SEQ caption fields automatically when opening the document."""
    from docx.oxml import OxmlElement

    settings_elm = doc.settings.element
    if settings_elm.find(f"{_W_NS}updateFields") is None:
        upd = OxmlElement("w:updateFields")
        upd.set(f"{_W_NS}val", "true")
        settings_elm.append(upd)


def add_word_toc_field(doc) -> None:
    """Insert a genuine Microsoft Word Table of Contents OOXML field covering Heading 1 to Heading 3."""
    from docx.oxml import OxmlElement

    p = doc.add_paragraph()

    r_begin = OxmlElement("w:r")
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(f"{_W_NS}fldCharType", "begin")
    r_begin.append(fld_begin)
    p._p.append(r_begin)

    r_instr = OxmlElement("w:r")
    instr = OxmlElement("w:instrText")
    instr.set(_XML_SPACE, "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    r_instr.append(instr)
    p._p.append(r_instr)

    r_sep = OxmlElement("w:r")
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(f"{_W_NS}fldCharType", "separate")
    r_sep.append(fld_sep)
    p._p.append(r_sep)

    r_placeholder = OxmlElement("w:r")
    t_placeholder = OxmlElement("w:t")
    t_placeholder.text = "Klik kanan lalu pilih Update Field untuk memperbarui Daftar Isi otomatis."
    r_placeholder.append(t_placeholder)
    p._p.append(r_placeholder)

    r_end = OxmlElement("w:r")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(f"{_W_NS}fldCharType", "end")
    r_end.append(fld_end)
    p._p.append(r_end)

    _enable_update_fields_on_open(doc)


def add_word_insert_caption(
    doc,
    label: str,
    caption_text: str,
    seq_num: int,
    centered: bool = False,
) -> None:
    """Create a genuine Microsoft Word Insert Caption paragraph using OOXML SEQ field + Caption style."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement

    style_name = _ensure_caption_style(doc)
    p = doc.add_paragraph(style=style_name)
    if centered and p.alignment is None and doc.styles[style_name].paragraph_format.alignment is None:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p.add_run(f"{label} ")

    # Genuine Word OOXML SEQ field: { SEQ Gambar \* ARABIC } or { SEQ Tabel \* ARABIC }
    r_begin = OxmlElement("w:r")
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(f"{_W_NS}fldCharType", "begin")
    r_begin.append(fld_begin)
    p._p.append(r_begin)

    r_instr = OxmlElement("w:r")
    instr = OxmlElement("w:instrText")
    instr.set(_XML_SPACE, "preserve")
    instr.text = f" SEQ {label} \\* ARABIC "
    r_instr.append(instr)
    p._p.append(r_instr)

    r_sep = OxmlElement("w:r")
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(f"{_W_NS}fldCharType", "separate")
    r_sep.append(fld_sep)
    p._p.append(r_sep)

    r_val = OxmlElement("w:r")
    t_val = OxmlElement("w:t")
    t_val.text = str(seq_num)
    r_val.append(t_val)
    p._p.append(r_val)

    r_end = OxmlElement("w:r")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(f"{_W_NS}fldCharType", "end")
    r_end.append(fld_end)
    p._p.append(r_end)

    clean_cap = caption_text.strip()
    if clean_cap:
        _add_formatted_runs(p, f". {clean_cap}")
    _enable_update_fields_on_open(doc)


def _embed_user_image(
    doc,
    image_ref: str,
    caption_text: str,
    seq_num: int,
    base_dir: Path | None = None,
) -> None:
    """Embed a real user-supplied image file verbatim (never fabricated) with Word Insert Caption below."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches

    img_path = Path(image_ref.strip())
    if not img_path.is_absolute() and base_dir is not None:
        candidate = base_dir / img_path
        if candidate.exists():
            img_path = candidate
    if not img_path.exists() or not img_path.is_file():
        raise FileNotFoundError(
            f"File gambar asli pengguna tidak ditemukan: {img_path}. "
            "Dilarang mengarang gambar; pastikan path file gambar lampiran benar."
        )

    sec = doc.sections[0]
    printable_emu = int(sec.page_width - sec.left_margin - sec.right_margin)
    max_width = int(printable_emu * 0.85) if printable_emu > 0 else Inches(5.0)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.first_line_indent = 0
    run_img = p_img.add_run()
    run_img.add_picture(str(img_path), width=max_width)

    add_word_insert_caption(doc, "Gambar", caption_text, seq_num, centered=True)


def _read_user_table_rows(table_ref: str, base_dir: Path | None = None) -> list[list[str]]:
    """Read verbatim rows from a user-attached .csv or .docx table without altering values."""
    from docx import Document

    raw_ref = table_ref.strip()
    table_idx = 1
    if "#" in raw_ref:
        raw_path, raw_idx = raw_ref.rsplit("#", 1)
        if raw_idx.isdigit():
            table_idx = max(1, int(raw_idx))
            raw_ref = raw_path

    tbl_path = Path(raw_ref)
    if not tbl_path.is_absolute() and base_dir is not None:
        candidate = base_dir / tbl_path
        if candidate.exists():
            tbl_path = candidate
    if not tbl_path.exists() or not tbl_path.is_file():
        raise FileNotFoundError(
            f"File tabel asli pengguna tidak ditemukan: {tbl_path}. "
            "Dilarang mengarang data tabel; pastikan path file tabel lampiran benar."
        )

    ext = tbl_path.suffix.lower()
    if ext == ".csv":
        with open(tbl_path, "r", encoding="utf-8-sig", newline="") as fh:
            rows = [list(row) for row in csv.reader(fh) if any(cell.strip() for cell in row)]
        if not rows:
            raise ValueError(f"File tabel .csv kosong: {tbl_path}")
        return rows

    if ext == ".docx":
        src_doc = Document(str(tbl_path))
        if table_idx > len(src_doc.tables):
            raise ValueError(f"Tabel ke-{table_idx} tidak ditemukan pada {tbl_path} (tersedia {len(src_doc.tables)}).")
        src_tbl = src_doc.tables[table_idx - 1]
        return [[cell.text.strip() for cell in row.cells] for row in src_tbl.rows]

    raise ValueError(f"Format file tabel tidak didukung ({ext}). Gunakan .csv atau .docx.")


def _set_xml_border(parent, edge: str, val: str, sz: str = "6", color: str = "000000") -> None:
    from docx.oxml import OxmlElement

    existing = parent.find(f"{_W_NS}{edge}")
    if existing is not None:
        parent.remove(existing)
    b = OxmlElement(f"w:{edge}")
    b.set(f"{_W_NS}val", val)
    if val not in ("none", "nil"):
        b.set(f"{_W_NS}sz", sz)
        b.set(f"{_W_NS}space", "0")
        b.set(f"{_W_NS}color", color)
    parent.append(b)


def _apply_table_borders(word_tbl, border_style: str) -> None:
    """Apply template-matched borders: academic three-line (open horizontal) or full grid."""
    from docx.oxml import OxmlElement

    tbl_pr = word_tbl._tbl.tblPr
    tbl_borders = tbl_pr.find(f"{_W_NS}tblBorders")
    if tbl_borders is None:
        tbl_borders = OxmlElement("w:tblBorders")
        tbl_pr.append(tbl_borders)

    if border_style == "grid":
        for edge in ("top", "bottom", "left", "right", "insideH", "insideV"):
            _set_xml_border(tbl_borders, edge, "single", sz="4")
        return

    # Academic three-line open table (top, header-bottom, table-bottom; no vertical lines).
    _set_xml_border(tbl_borders, "top", "single", sz="8")
    _set_xml_border(tbl_borders, "bottom", "single", sz="8")
    for edge in ("left", "right", "insideH", "insideV"):
        _set_xml_border(tbl_borders, edge, "none")

    if word_tbl.rows:
        for cell in word_tbl.rows[0].cells:
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_borders = tc_pr.find(f"{_W_NS}tcBorders")
            if tc_borders is None:
                tc_borders = OxmlElement("w:tcBorders")
                tc_pr.append(tc_borders)
            _set_xml_border(tc_borders, "bottom", "single", sz="6")


def _embed_user_table(
    doc,
    table_ref: str,
    caption_text: str,
    seq_num: int,
    base_dir: Path | None = None,
    table_fmt: dict[str, Any] | None = None,
) -> None:
    """Embed a real user-supplied table verbatim with template-matched formatting and Word Insert Caption above."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.shared import Pt

    rows = _read_user_table_rows(table_ref, base_dir=base_dir)
    add_word_insert_caption(doc, "Tabel", caption_text, seq_num, centered=False)

    fmt = table_fmt or {}
    border_style = fmt.get("border_style") or "open_three_line"
    header_bold = fmt.get("header_bold", True)
    header_shading = fmt.get("header_shading")
    tbl_font = fmt.get("font_name") or doc.styles["Normal"].font.name or "Times New Roman"
    tbl_size = fmt.get("font_size_pt") or 10.0

    num_cols = max(len(r) for r in rows)
    word_tbl = doc.add_table(rows=len(rows), cols=num_cols)
    style_name = fmt.get("style_name")
    if style_name and style_name in doc.styles:
        word_tbl.style = style_name
    elif border_style == "grid" and "Table Grid" in doc.styles:
        word_tbl.style = "Table Grid"
    _apply_table_borders(word_tbl, border_style)

    for r_idx, row_vals in enumerate(rows):
        tr_pr = word_tbl.rows[r_idx]._tr.get_or_add_trPr()
        if tr_pr.find(f"{_W_NS}cantSplit") is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0 and tr_pr.find(f"{_W_NS}tblHeader") is None:
            tr_pr.append(OxmlElement("w:tblHeader"))

        for c_idx in range(num_cols):
            val = row_vals[c_idx] if c_idx < len(row_vals) else ""
            cell = word_tbl.cell(r_idx, c_idx)
            if r_idx == 0 and header_shading:
                tc_pr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement("w:shd")
                shd.set(f"{_W_NS}val", "clear")
                shd.set(f"{_W_NS}color", "auto")
                shd.set(f"{_W_NS}fill", header_shading)
                tc_pr.append(shd)

            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = 0
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if r_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif _NUMERIC_CELL_RE.match(val.strip()):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT

            r = p.add_run(val)
            r.font.name = tbl_font
            r.font.size = Pt(tbl_size)
            if r_idx == 0 and header_bold:
                r.bold = True


def _read_brace_group(expr: str, pos: int) -> tuple[str, int]:
    """Read either a balanced {...} group or a single token starting at pos."""
    n = len(expr)
    while pos < n and expr[pos].isspace():
        pos += 1
    if pos >= n:
        return "", pos
    if expr[pos] == "{":
        depth = 0
        start = pos + 1
        i = pos
        while i < n:
            if expr[i] == "{":
                depth += 1
            elif expr[i] == "}":
                depth -= 1
                if depth == 0:
                    return expr[start:i], i + 1
            i += 1
        return expr[start:], n
    if expr[pos] == "\\":
        j = pos + 1
        while j < n and expr[j].isalpha():
            j += 1
        return expr[pos:j], j
    return expr[pos], pos + 1


def _omml_run(text: str, plain: bool = False):
    from lxml import etree

    r = etree.Element(f"{_M_NS}r")
    if plain:
        rPr = etree.SubElement(r, f"{_M_NS}rPr")
        sty = etree.SubElement(rPr, f"{_M_NS}sty")
        sty.set(f"{_M_NS}val", "p")
    t = etree.SubElement(r, f"{_M_NS}t")
    t.set(_XML_SPACE, "preserve")
    t.text = text
    return r


def _build_omml_children(parent, expr: str) -> None:
    """Convert common academic LaTeX expressions into native Word OMML child elements."""
    from lxml import etree

    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue

        if ch == "\\":
            j = i + 1
            while j < n and expr[j].isalpha():
                j += 1
            cmd = expr[i + 1 : j]
            if not cmd and j < n:
                parent.append(_omml_run(expr[j]))
                i = j + 1
                continue
            i = j

            if cmd in ("left", "right"):
                continue
            if cmd == "frac":
                num_s, i = _read_brace_group(expr, i)
                den_s, i = _read_brace_group(expr, i)
                f_el = etree.SubElement(parent, f"{_M_NS}f")
                _build_omml_children(etree.SubElement(f_el, f"{_M_NS}num"), num_s)
                _build_omml_children(etree.SubElement(f_el, f"{_M_NS}den"), den_s)
                continue
            if cmd == "sqrt":
                deg_s = None
                while i < n and expr[i].isspace():
                    i += 1
                if i < n and expr[i] == "[":
                    end_b = expr.find("]", i + 1)
                    if end_b != -1:
                        deg_s = expr[i + 1 : end_b]
                        i = end_b + 1
                rad_s, i = _read_brace_group(expr, i)
                rad_el = etree.SubElement(parent, f"{_M_NS}rad")
                rad_pr = etree.SubElement(rad_el, f"{_M_NS}radPr")
                deg_el = etree.SubElement(rad_el, f"{_M_NS}deg")
                if deg_s:
                    _build_omml_children(deg_el, deg_s)
                else:
                    dh = etree.SubElement(rad_pr, f"{_M_NS}degHide")
                    dh.set(f"{_M_NS}val", "1")
                _build_omml_children(etree.SubElement(rad_el, f"{_M_NS}e"), rad_s)
                continue
            if cmd in _LATEX_NARY_MAP:
                sub_s, sup_s = "", ""
                for _ in range(2):
                    while i < n and expr[i].isspace():
                        i += 1
                    if i < n and expr[i] == "_":
                        sub_s, i = _read_brace_group(expr, i + 1)
                    elif i < n and expr[i] == "^":
                        sup_s, i = _read_brace_group(expr, i + 1)
                nary = etree.SubElement(parent, f"{_M_NS}nary")
                nary_pr = etree.SubElement(nary, f"{_M_NS}naryPr")
                chr_el = etree.SubElement(nary_pr, f"{_M_NS}chr")
                chr_el.set(f"{_M_NS}val", _LATEX_NARY_MAP[cmd])
                if not sub_s:
                    sh = etree.SubElement(nary_pr, f"{_M_NS}subHide")
                    sh.set(f"{_M_NS}val", "1")
                if not sup_s:
                    uh = etree.SubElement(nary_pr, f"{_M_NS}supHide")
                    uh.set(f"{_M_NS}val", "1")
                _build_omml_children(etree.SubElement(nary, f"{_M_NS}sub"), sub_s)
                _build_omml_children(etree.SubElement(nary, f"{_M_NS}sup"), sup_s)
                etree.SubElement(nary, f"{_M_NS}e")
                continue
            if cmd in _LATEX_ACCENT_MAP:
                base_s, i = _read_brace_group(expr, i)
                acc = etree.SubElement(parent, f"{_M_NS}acc")
                acc_pr = etree.SubElement(acc, f"{_M_NS}accPr")
                chr_el = etree.SubElement(acc_pr, f"{_M_NS}chr")
                chr_el.set(f"{_M_NS}val", _LATEX_ACCENT_MAP[cmd])
                _build_omml_children(etree.SubElement(acc, f"{_M_NS}e"), base_s)
                continue
            if cmd in ("text", "mathrm", "mathbf", "operatorname"):
                txt_s, i = _read_brace_group(expr, i)
                parent.append(_omml_run(txt_s, plain=True))
                continue
            if cmd in _LATEX_SYMBOL_MAP:
                node = _omml_run(_LATEX_SYMBOL_MAP[cmd])
            else:
                node = _omml_run(cmd, plain=True)
        elif ch == "{":
            grp, i = _read_brace_group(expr, i)
            sub_wrap = etree.Element(f"{_M_NS}e")
            _build_omml_children(sub_wrap, grp)
            node = sub_wrap
        else:
            node = _omml_run(ch)
            i += 1

        # Check trailing subscript/superscript attached to this base atom.
        sub_s, sup_s = "", ""
        while i < n and expr[i].isspace():
            i += 1
        for _ in range(2):
            if i < n and expr[i] == "_":
                sub_s, i = _read_brace_group(expr, i + 1)
                while i < n and expr[i].isspace():
                    i += 1
            elif i < n and expr[i] == "^":
                sup_s, i = _read_brace_group(expr, i + 1)
                while i < n and expr[i].isspace():
                    i += 1

        def _attach_base(target_e) -> None:
            if node.tag == f"{_M_NS}e":
                for child in list(node):
                    target_e.append(child)
            else:
                target_e.append(node)

        if sub_s and sup_s:
            el = etree.SubElement(parent, f"{_M_NS}sSubSup")
            _attach_base(etree.SubElement(el, f"{_M_NS}e"))
            _build_omml_children(etree.SubElement(el, f"{_M_NS}sub"), sub_s)
            _build_omml_children(etree.SubElement(el, f"{_M_NS}sup"), sup_s)
        elif sub_s:
            el = etree.SubElement(parent, f"{_M_NS}sSub")
            _attach_base(etree.SubElement(el, f"{_M_NS}e"))
            _build_omml_children(etree.SubElement(el, f"{_M_NS}sub"), sub_s)
        elif sup_s:
            el = etree.SubElement(parent, f"{_M_NS}sSup")
            _attach_base(etree.SubElement(el, f"{_M_NS}e"))
            _build_omml_children(etree.SubElement(el, f"{_M_NS}sup"), sup_s)
        else:
            if node.tag == f"{_M_NS}e":
                for child in list(node):
                    parent.append(child)
            else:
                parent.append(node)


def add_word_omml_equation(doc, latex_expr: str, eq_number: str = "") -> None:
    """Insert a genuine editable Microsoft Word OMML equation with optional right-aligned equation number."""
    from docx.enum.table import WD_ALIGN_VERTICAL
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.shared import Pt
    from lxml import etree

    omp = etree.Element(f"{_M_NS}oMathPara")
    om = etree.SubElement(omp, f"{_M_NS}oMath")
    _build_omml_children(om, latex_expr.strip())

    clean_num = eq_number.strip()
    if clean_num:
        tbl = doc.add_table(rows=1, cols=3)
        tbl_pr = tbl._tbl.tblPr
        tbl_borders = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom", "left", "right", "insideH", "insideV"):
            _set_xml_border(tbl_borders, edge, "none")
        tbl_pr.append(tbl_borders)

        sec = doc.sections[0]
        printable = int(sec.page_width - sec.left_margin - sec.right_margin)
        if printable > 0:
            widths = (int(printable * 0.12), int(printable * 0.76), int(printable * 0.12))
            for idx, w in enumerate(widths):
                tbl.rows[0].cells[idx].width = w

        c_mid = tbl.rows[0].cells[1]
        c_mid.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p_mid = c_mid.paragraphs[0]
        p_mid.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_mid.paragraph_format.first_line_indent = 0
        p_mid.paragraph_format.space_before = Pt(4)
        p_mid.paragraph_format.space_after = Pt(4)
        p_mid._p.append(omp)

        c_num = tbl.rows[0].cells[2]
        c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p_num = c_num.paragraphs[0]
        p_num.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p_num.paragraph_format.first_line_indent = 0
        p_num.paragraph_format.space_before = Pt(4)
        p_num.paragraph_format.space_after = Pt(4)
        p_num.add_run(clean_num)
    else:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = 0
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p._p.append(omp)


def _create_restarted_list_num_id(doc, style_name: str = "List Number") -> int | None:
    """Create a fresh Word numbering instance starting at 1 based on the given list style."""
    from docx.oxml import OxmlElement

    if style_name not in doc.styles:
        return None
    style_elm = doc.styles[style_name].element
    num_id_el = style_elm.find(f".//{_W_NS}numPr/{_W_NS}numId")
    if num_id_el is None:
        return None
    base_num_id = num_id_el.attrib.get(f"{_W_NS}val")
    if not base_num_id:
        return None

    try:
        numbering_elm = doc.part.numbering_part.numbering_definitions._numbering
    except Exception:
        return None

    abstract_id: str | None = None
    max_num_id = 0
    for num_el in numbering_elm.findall(f"{_W_NS}num"):
        raw_id = num_el.attrib.get(f"{_W_NS}numId", "")
        if raw_id.isdigit():
            max_num_id = max(max_num_id, int(raw_id))
        if raw_id == base_num_id:
            abs_el = num_el.find(f"{_W_NS}abstractNumId")
            if abs_el is not None:
                abstract_id = abs_el.attrib.get(f"{_W_NS}val")

    if abstract_id is None:
        return None

    next_num_id = max_num_id + 1
    new_num = OxmlElement("w:num")
    new_num.set(f"{_W_NS}numId", str(next_num_id))

    abs_ref = OxmlElement("w:abstractNumId")
    abs_ref.set(f"{_W_NS}val", str(abstract_id))
    new_num.append(abs_ref)

    lvl_override = OxmlElement("w:lvlOverride")
    lvl_override.set(f"{_W_NS}ilvl", "0")
    start_override = OxmlElement("w:startOverride")
    start_override.set(f"{_W_NS}val", "1")
    lvl_override.append(start_override)
    new_num.append(lvl_override)

    numbering_elm.append(new_num)
    return next_num_id


def _apply_list_num_id(paragraph, num_id: int) -> None:
    """Bind a paragraph to a specific Word numbering instance so each list restarts at 1."""
    from docx.oxml import OxmlElement

    pPr = paragraph._p.get_or_add_pPr()
    existing = pPr.find(f"{_W_NS}numPr")
    if existing is not None:
        pPr.remove(existing)

    numPr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(f"{_W_NS}val", "0")
    numId = OxmlElement("w:numId")
    numId.set(f"{_W_NS}val", str(num_id))
    numPr.append(ilvl)
    numPr.append(numId)
    pPr.append(numPr)


def export_docx(
    text: str,
    output_path: Path,
    title: str = "Hasil Suntingan Akademik",
    template_path: Path | None = None,
    asset_base_dir: Path | None = None,
) -> dict[str, Any] | None:
    try:
        from docx import Document
        from docx.shared import Cm, Pt
    except ImportError as exc:
        raise RuntimeError(
            "Paket python-docx belum terpasang. Jalankan: pip install python-docx"
        ) from exc

    template_spec: dict[str, Any] | None = None
    template_table_fmt: dict[str, Any] | None = None
    direct_fmt: dict[str, Any] = {}
    fallback_font_name: str | None = None
    fallback_font_size_pt: float | None = None

    if template_path is not None:
        template_spec = inspect_docx_template(template_path)
        tpl_tables = template_spec.get("tables_structure", [])
        if tpl_tables:
            template_table_fmt = tpl_tables[0].get("formatting")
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
    fig_seq = 0
    tbl_seq = 0
    active_list_num_id: int | None = None

    for block in blocks:
        lines = [line.strip() for line in block.split("\n") if line.strip()]
        has_special = any(
            _NUMBERED_ITEM_RE.match(line)
            or _HEADING_LINE_RE.match(line)
            or _IMAGE_DIRECTIVE_RE.match(line)
            or _TABLE_DIRECTIVE_RE.match(line)
            or _TOC_DIRECTIVE_RE.match(line)
            or _EQUATION_DIRECTIVE_RE.match(line)
            or _DISPLAY_LATEX_RE.match(line)
            for line in lines
        )

        if has_special:
            for line in lines:
                if _TOC_DIRECTIVE_RE.match(line):
                    active_list_num_id = None
                    add_word_toc_field(doc)
                    continue

                eq_match = _EQUATION_DIRECTIVE_RE.match(line) or _DISPLAY_LATEX_RE.match(line)
                if eq_match:
                    active_list_num_id = None
                    add_word_omml_equation(doc, eq_match.group(1), eq_match.group(2) or "")
                    continue

                img_match = _IMAGE_DIRECTIVE_RE.match(line)
                if img_match:
                    active_list_num_id = None
                    fig_seq += 1
                    _embed_user_image(
                        doc,
                        img_match.group(1),
                        img_match.group(2) or "",
                        fig_seq,
                        base_dir=asset_base_dir,
                    )
                    continue

                tbl_match = _TABLE_DIRECTIVE_RE.match(line)
                if tbl_match:
                    active_list_num_id = None
                    tbl_seq += 1
                    _embed_user_table(
                        doc,
                        tbl_match.group(1),
                        tbl_match.group(2) or "",
                        tbl_seq,
                        base_dir=asset_base_dir,
                        table_fmt=template_table_fmt,
                    )
                    continue

                num_match = _NUMBERED_ITEM_RE.match(line)
                if num_match:
                    item_num = int(num_match.group(1))
                    cleaned_body, _ = sanitize_unicode(num_match.group(2).strip())
                    list_style = "List Number" if "List Number" in doc.styles else None
                    p = doc.add_paragraph(style=list_style)
                    if list_style:
                        if active_list_num_id is None or item_num == 1:
                            active_list_num_id = _create_restarted_list_num_id(doc, list_style)
                        if active_list_num_id is not None:
                            _apply_list_num_id(p, active_list_num_id)
                    item_text = (
                        cleaned_body if list_style else f"{item_num}. {cleaned_body}"
                    )
                    _add_formatted_runs(p, item_text, fallback_font_name, fallback_font_size_pt)
                    if template_path is None:
                        p.paragraph_format.line_spacing = 1.5
                        p.paragraph_format.space_after = Pt(4)
                    elif direct_fmt:
                        _apply_direct_body_format(p, direct_fmt, is_list=True)
                    continue

                level, cleaned_line = _clean_line_preserving_heading(line)
                if level > 0:
                    active_list_num_id = None
                    style_key = f"Heading {level}"
                    p = doc.add_paragraph(
                        style=style_key if style_key in doc.styles else None
                    )
                    _add_formatted_runs(p, cleaned_line)
                    continue

                active_list_num_id = None
                p = doc.add_paragraph()
                _add_formatted_runs(p, cleaned_line, fallback_font_name, fallback_font_size_pt)
                if template_path is None:
                    p.paragraph_format.line_spacing = 1.5
                    p.paragraph_format.space_after = Pt(6)
                elif direct_fmt:
                    _apply_direct_body_format(p, direct_fmt, is_list=False)
        else:
            active_list_num_id = None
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
        spec = export_docx(
            text,
            out_path,
            title=args.title,
            template_path=template_path,
            asset_base_dir=Path(args.input).resolve().parent,
        )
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
