"""Reusable Arabic RTL python-docx formatting helpers."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Inches, Pt, RGBColor


NAVY = RGBColor(0x1B, 0x36, 0x5D)
SLATE_DARK = RGBColor(0x0F, 0x17, 0x2A)
SLATE_MUTED = RGBColor(0x47, 0x55, 0x69)
CYAN_DARK = RGBColor(0x03, 0x69, 0xA1)
EMERALD_DARK = RGBColor(0x04, 0x78, 0x57)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

AR_FONT = "Segoe UI"


def create_rtl_document(
    header_title: str = "",
    footer_label: str = "نظم التشغيل (10014102612) — مشروع تنظيم أنظمة الحاسوب",
) -> Document:
    """Create a styled A4 Arabic RTL Word document with clean margins, header, and footer."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.0)
    section.right_margin = Cm(2.0)

    # Configure Normal style
    normal = doc.styles["Normal"]
    normal.font.name = AR_FONT
    normal.font.size = Pt(11)
    normal.font.color.rgb = SLATE_DARK
    rpr = normal.element.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), AR_FONT)
    rFonts.set(qn("w:hAnsi"), AR_FONT)
    rFonts.set(qn("w:cs"), AR_FONT)

    # Header & Footer
    section.different_first_page_header_footer = True
    if header_title:
        hp = section.header.paragraphs[0]
        set_paragraph_rtl(hp)
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        hr = add_rtl_run(hp, header_title, size=9, color=SLATE_MUTED)
        hr.italic = True

    fp = section.footer.paragraphs[0]
    set_paragraph_rtl(fp)
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_rtl_run(fp, f"{footer_label}   |   صفحة ", size=9, color=SLATE_MUTED)
    _add_page_number_field(fp)

    return doc


def _add_page_number_field(paragraph) -> None:
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(fld_end)
    run.font.name = AR_FONT
    run.font.size = Pt(9)
    run.font.color.rgb = SLATE_MUTED


def set_paragraph_rtl(paragraph) -> None:
    ppr = paragraph._p.get_or_add_pPr()
    bidi = ppr.find(qn("w:bidi"))
    if bidi is None:
        bidi = OxmlElement("w:bidi")
        ppr.append(bidi)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def add_rtl_run(
    paragraph,
    text: str,
    *,
    bold: bool = False,
    italic: bool = False,
    size: int = 11,
    color: RGBColor = SLATE_DARK,
    font_name: str = AR_FONT,
):
    run = paragraph.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    if rpr.find(qn("w:rtl")) is None:
        rpr.append(OxmlElement("w:rtl"))
    return run


def add_ar_paragraph(
    doc: Document,
    text: str = "",
    *,
    bold: bool = False,
    size: int = 11,
    color: RGBColor = SLATE_DARK,
    space_before: int = 2,
    space_after: int = 5,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.RIGHT,
):
    p = doc.add_paragraph()
    set_paragraph_rtl(p)
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    if text:
        add_rtl_run(p, text, bold=bold, size=size, color=color)
    return p


def add_ar_bullet(doc: Document, lead: str, body: str = "", *, size: int = 10.5) -> None:
    p = doc.add_paragraph()
    set_paragraph_rtl(p)
    p.paragraph_format.right_indent = Cm(0.55)
    p.paragraph_format.space_before = Pt(1.5)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.22
    add_rtl_run(p, "• ", bold=True, size=size, color=CYAN_DARK)
    if body:
        add_rtl_run(p, lead + " ", bold=True, size=size, color=SLATE_DARK)
        add_rtl_run(p, body, bold=False, size=size, color=SLATE_DARK)
    else:
        add_rtl_run(p, lead, bold=False, size=size, color=SLATE_DARK)


def add_section_heading(doc: Document, title: str, *, level: int = 1) -> None:
    p = doc.add_paragraph()
    set_paragraph_rtl(p)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        add_rtl_run(p, title, bold=True, size=15, color=NAVY)
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(
            f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="4" w:color="0369A1"/></w:pBdr>'
        )
        pPr.append(pBdr)
    else:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        add_rtl_run(p, title, bold=True, size=12.5, color=CYAN_DARK)


def add_callout_box(doc: Document, title: str, body: str, *, bg_hex: str = "EFF6FF", border_hex: str = "1D4ED8") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(tbl)
    cell = tbl.cell(0, 0)
    cell.width = Cm(16.8)
    _shade_cell(cell, bg_hex)
    tcPr = cell._tc.get_or_add_tcPr()
    borders = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
        f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{border_hex}"/>'
        f'<w:right w:val="single" w:sz="24" w:space="0" w:color="{border_hex}"/>'
        f'</w:tcBorders>'
    )
    tcPr.append(borders)
    _set_cell_margins(cell, top=110, bottom=110, left=140, right=160)

    p = cell.paragraphs[0]
    set_paragraph_rtl(p)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    add_rtl_run(p, title, bold=True, size=11, color=NAVY)

    p2 = cell.add_paragraph()
    set_paragraph_rtl(p2)
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.25
    add_rtl_run(p2, body, bold=False, size=10.5, color=SLATE_DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)


def add_styled_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    *,
    col_widths_cm: list[float] | None = None,
    header_hex: str = "1B365D",
    zebra_hex: str = "F1F5F9",
    center_cols: set[int] | None = None,
    font_size: int = 9.5,
):
    """Create an RTL styled table with Navy headers, clean borders, and alternating shading."""
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(tbl)
    _set_table_borders(tbl, "CBD5E1")
    center_cols = center_cols or set()

    # Header row
    hdr_row = tbl.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for idx, text in enumerate(headers):
        cell = hdr_row.cells[idx]
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[idx])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _shade_cell(cell, header_hex)
        _set_cell_margins(cell, top=90, bottom=90, left=90, right=90)
        p = cell.paragraphs[0]
        set_paragraph_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if idx in center_cols else WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_rtl_run(p, str(text), bold=True, size=font_size, color=WHITE)

    # Data rows
    for r_idx, row_vals in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        bg = zebra_hex if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _shade_cell(cell, bg)
            _set_cell_margins(cell, top=75, bottom=75, left=90, right=90)
            p = cell.paragraphs[0]
            set_paragraph_rtl(p)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            add_rtl_run(p, str(val), bold=False, size=font_size, color=SLATE_DARK)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl


def add_captioned_image(doc: Document, img_path: Path, caption: str, *, width_inches: float = 6.3) -> None:
    if not img_path.exists():
        raise FileNotFoundError(f"Missing image to embed: {img_path}")
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.keep_with_next = True
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    set_paragraph_rtl(p_cap)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    add_rtl_run(p_cap, caption, bold=True, size=9.5, color=SLATE_MUTED)


def _set_table_rtl(table) -> None:
    tblPr = table._tbl.tblPr
    if tblPr.find(qn("w:bidiVisual")) is None:
        tblPr.append(OxmlElement("w:bidiVisual"))


def _shade_cell(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def _set_cell_margins(cell, *, top: int, bottom: int, left: int, right: int) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def _set_table_borders(table, color_hex: str) -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:left w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:right w:val="single" w:sz="6" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{color_hex}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)
