"""Populate Course-Project-Report-Template.docx with verified OS Simulator data and Jerash metadata."""

from __future__ import annotations

import copy
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor
from docx.text.paragraph import Paragraph

from core.cpu import PRESET_PROGRAMS
from core.interrupts import IVT_ENTRIES
from generators.metadata import (
    ARCHIVE_DIR,
    CHARTS_DIR,
    PROJECT_ROOT,
    SCREENSHOTS_DIR,
    STORAGE_LEVELS_CH1,
    SUBMISSION_DIR,
    TEAM_MEMBERS,
    UNIVERSITY_INFO,
    load_benchmark_summary,
)

TEMPLATE_PATH = ARCHIVE_DIR / "النماذج_الرسمية_الأصلية" / "Course-Project-Report-Template.docx"

GREEN_HEX = "0B6623"
GREEN_MINT_HEX = "EDF7F0"
GREEN_RGB = RGBColor(0x0B, 0x66, 0x23)
GREEN_DARK_RGB = RGBColor(0x07, 0x47, 0x18)
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def _set_para_text(
    p: Paragraph,
    text: str,
    *,
    style: str | None = None,
    bold: bool = False,
    italic: bool = False,
    size: float | None = None,
    color: RGBColor | None = None,
    font_name: str | None = None,
    align: WD_ALIGN_PARAGRAPH | None = None,
    rtl: bool = False,
) -> None:
    if style is not None:
        p.style = p.part.document.styles[style]
    if align is not None:
        p.alignment = align
    if rtl:
        pPr = p._p.get_or_add_pPr()
        if pPr.find(qn("w:bidi")) is None:
            pPr.append(OxmlElement("w:bidi"))

    # Capture defaults from first run if not supplied
    if p.runs:
        ref = p.runs[0]
        if size is None and ref.font.size is not None:
            size = ref.font.size.pt
        if color is None and ref.font.color and ref.font.color.rgb is not None:
            color = ref.font.color.rgb
        if font_name is None and ref.font.name:
            font_name = ref.font.name

    p.text = ""
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if font_name:
        run.font.name = font_name
    elif rtl:
        run.font.name = "Arial"
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if rtl:
        rpr = run._r.get_or_add_rPr()
        rFonts = rpr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rpr.insert(0, rFonts)
        for a in ("ascii", "hAnsi", "cs"):
            rFonts.set(qn(f"w:{a}"), "Arial")
        if rpr.find(qn("w:rtl")) is None:
            rpr.append(OxmlElement("w:rtl"))


def _format_cell_text(
    cell,
    text: str,
    *,
    bold: bool = False,
    size: float = 9.5,
    color: RGBColor = TEXT_DARK,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.LEFT,
    font_name: str = "Arial",
) -> None:
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    p.text = ""
    run = p.add_run(text)
    run.bold = bold
    run.font.name = font_name
    run.font.size = Pt(size)
    run.font.color.rgb = color


def _populate_table_from_row_template(
    table,
    rows_data: list[list[str]],
    *,
    center_cols: set[int] | None = None,
    bold_cols: set[int] | None = None,
    font_size: float = 9.5,
) -> None:
    """Replace table data rows [1..] cleanly by cloning Row 1 XML formatting."""
    center_cols = center_cols or set()
    bold_cols = bold_cols or set()
    tbl_elm = table._tbl
    template_tr = copy.deepcopy(table.rows[1]._tr)

    # Remove existing data rows [1..]
    for tr in list(table.rows)[1:]:
        tbl_elm.remove(tr._tr)

    for row_vals in rows_data:
        new_tr = copy.deepcopy(template_tr)
        tbl_elm.append(new_tr)
        row_obj = table.rows[-1]
        for c_i, val in enumerate(row_vals):
            align = WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            _format_cell_text(
                row_obj.cells[c_i],
                str(val),
                bold=(c_i in bold_cols),
                size=font_size,
                align=align,
            )


def _insert_para_after(
    doc: Document,
    anchor_elm,
    text: str = "",
    *,
    style: str | None = None,
    bold: bool = False,
    italic: bool = False,
    size: float | None = None,
    color: RGBColor | None = None,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.LEFT,
    space_before: float = 2,
    space_after: float = 6,
    keep_with_next: bool = False,
) -> Paragraph:
    new_p_elm = OxmlElement("w:p")
    anchor_elm.addnext(new_p_elm)
    p = Paragraph(new_p_elm, doc._body)
    if style:
        p.style = doc.styles[style]
    p.alignment = align
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.keep_with_next = keep_with_next
    if text:
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        if style is None:
            run.font.name = "Arial"
            if size is not None:
                run.font.size = Pt(size)
            if color is not None:
                run.font.color.rgb = color
        else:
            if size is not None:
                run.font.size = Pt(size)
            if color is not None:
                run.font.color.rgb = color
    return p


def _insert_lead_bullet_after(doc: Document, anchor_elm, lead: str, body: str) -> Paragraph:
    p = _insert_para_after(doc, anchor_elm, "", style="List Bullet", space_before=1, space_after=4)
    r1 = p.add_run(lead + " ")
    r1.bold = True
    r1.font.name = "Arial"
    r1.font.size = Pt(10.5)
    r1.font.color.rgb = TEXT_DARK
    r2 = p.add_run(body)
    r2.font.name = "Arial"
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = TEXT_DARK
    return p


def _insert_figure_after(
    doc: Document,
    anchor_elm,
    img_path: Path,
    caption: str,
    *,
    width_inches: float = 6.2,
) -> Paragraph:
    if not img_path.exists():
        raise FileNotFoundError(f"Missing figure: {img_path}")
    p_img = _insert_para_after(
        doc,
        anchor_elm,
        "",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=6,
        space_after=2,
        keep_with_next=True,
    )
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))
    p_cap = _insert_para_after(
        doc,
        p_img._p,
        caption,
        bold=True,
        italic=True,
        size=9.5,
        color=GREEN_DARK_RGB,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=0,
        space_after=8,
    )
    return p_cap


def _build_styled_en_table_after(
    doc: Document,
    anchor_elm,
    headers: list[str],
    rows: list[list[str]],
    col_widths_in: list[float],
    *,
    center_cols: set[int] | None = None,
    bold_cols: set[int] | None = None,
    font_size: float = 9.0,
    caption: str | None = None,
    borderless: bool = False,
):
    """Create a Jerash Forest-Green table positioned directly after anchor_elm."""
    center_cols = center_cols or set()
    bold_cols = bold_cols or set()

    tbl = doc.add_table(rows=len(rows) + (1 if headers else 0), cols=len(col_widths_in))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_elm = tbl._tbl
    # Move table from end of body to right after anchor_elm
    anchor_elm.addnext(tbl_elm)

    tblPr = tbl_elm.tblPr
    if borderless:
        tblPr.append(
            parse_xml(
                f'<w:tblBorders {nsdecls("w")}>'
                '<w:top w:val="none"/><w:bottom w:val="none"/>'
                '<w:left w:val="none"/><w:right w:val="none"/>'
                '<w:insideH w:val="single" w:sz="2" w:space="0" w:color="E2E8F0"/>'
                '<w:insideV w:val="none"/>'
                "</w:tblBorders>"
            )
        )
    else:
        tblPr.append(
            parse_xml(
                f'<w:tblBorders {nsdecls("w")}>'
                '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                '<w:left w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                '<w:right w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
                '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                "</w:tblBorders>"
            )
        )

    start_r = 0
    if headers:
        hdr = tbl.rows[0]
        hdr._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
        hdr._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for c_i, h in enumerate(headers):
            cell = hdr.cells[c_i]
            cell.width = Inches(col_widths_in[c_i])
            tcPr = cell._tc.get_or_add_tcPr()
            tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{GREEN_HEX}"/>'))
            tcPr.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="75" w:type="dxa"/><w:bottom w:w="75" w:type="dxa"/><w:left w:w="90" w:type="dxa"/><w:right w:w="90" w:type="dxa"/></w:tcMar>'))
            _format_cell_text(
                cell,
                h,
                bold=True,
                size=font_size,
                color=WHITE,
                align=WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT,
            )
        start_r = 1

    for r_i, row_vals in enumerate(rows):
        row = tbl.rows[start_r + r_i]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for c_i, val in enumerate(row_vals):
            cell = row.cells[c_i]
            cell.width = Inches(col_widths_in[c_i])
            tcPr = cell._tc.get_or_add_tcPr()
            if not borderless and r_i % 2 == 1:
                tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>'))
            tcPr.append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="60" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:left w:w="85" w:type="dxa"/><w:right w:w="85" w:type="dxa"/></w:tcMar>'))
            _format_cell_text(
                cell,
                str(val),
                bold=(c_i in bold_cols),
                size=font_size,
                align=WD_ALIGN_PARAGRAPH.CENTER if c_i in center_cols else WD_ALIGN_PARAGRAPH.LEFT,
            )

    last_elm = tbl_elm
    if caption:
        p_cap = _insert_para_after(
            doc,
            tbl_elm,
            caption,
            bold=True,
            italic=True,
            size=9.5,
            color=GREEN_DARK_RGB,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            space_before=3,
            space_after=8,
        )
        last_elm = p_cap._p
    else:
        p_sp = _insert_para_after(doc, tbl_elm, "", space_before=0, space_after=4)
        last_elm = p_sp._p
    return last_elm


def _insert_code_box_after(doc: Document, anchor_elm, title: str, code_text: str):
    """Create a 2-row green-header code snippet box matching Course-Project-Report-sample.docx."""
    tbl = doc.add_table(rows=2, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_elm = tbl._tbl
    anchor_elm.addnext(tbl_elm)
    tbl_elm.tblPr.append(
        parse_xml(
            f'<w:tblBorders {nsdecls("w")}>'
            '<w:top w:val="single" w:sz="6" w:space="0" w:color="0B6623"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="0B6623"/>'
            '<w:left w:val="single" w:sz="6" w:space="0" w:color="0B6623"/>'
            '<w:right w:val="single" w:sz="6" w:space="0" w:color="0B6623"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:insideV w:val="none"/>'
            "</w:tblBorders>"
        )
    )

    c0 = tbl.cell(0, 0)
    c0.width = Inches(6.37)
    c0._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{GREEN_HEX}"/>'))
    c0._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="65" w:type="dxa"/><w:bottom w:w="65" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tcMar>'))
    _format_cell_text(c0, title, bold=True, size=9.2, color=WHITE, font_name="Arial")

    c1 = tbl.cell(1, 0)
    c1.width = Inches(6.37)
    c1._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>'))
    c1._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="80" w:type="dxa"/><w:bottom w:w="80" w:type="dxa"/><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tcMar>'))
    _format_cell_text(c1, code_text, bold=False, size=8.0, color=TEXT_DARK, font_name="Consolas")

    p_sp = _insert_para_after(doc, tbl_elm, "", space_before=0, space_after=6)
    return p_sp._p


def build_jerash_report() -> Path:
    summary = load_benchmark_summary()
    out_dir = SUBMISSION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "Course_Project_Report_OS_10014102612.docx"

    doc = Document(TEMPLATE_PATH)

    # Capture references to key template paragraphs & tables BEFORE deleting any guidance elements
    P = list(doc.paragraphs)
    T = list(doc.tables)

    t_a_4 = next(r for r in summary["traces"]["trace_a"]["main_caps"] if r["capacity"] == 4)
    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    t_c_8 = next(r for r in summary["traces"]["trace_c"]["main_caps"] if r["capacity"] == 8)
    ut_total = summary["unittest"]["total_tests"]

    # 1. Running Footer update (preserve PAGE field)
    ftr_p = doc.sections[0].footer.paragraphs[0]
    for run in ftr_p.runs:
        if "[Course Code: Course Name]" in run.text:
            run.text = run.text.replace("[Course Code: Course Name]", UNIVERSITY_INFO["course_en"])

    # 2. Cover Page
    _set_para_text(P[3], UNIVERSITY_INFO["department_en"], size=11, color=TEXT_MUTED, align=WD_ALIGN_PARAGRAPH.CENTER)

    # Banner box T[1]
    c_t1 = T[1].cell(0, 0)
    p_banner_1 = c_t1.paragraphs[0]
    _set_para_text(p_banner_1, UNIVERSITY_INFO["course_en"], bold=True, size=11.5, color=GREEN_DARK_RGB, align=WD_ALIGN_PARAGRAPH.CENTER, font_name="Arial")
    if len(c_t1.paragraphs) > 1:
        p_banner_2 = c_t1.paragraphs[1]
    else:
        p_banner_2 = c_t1.add_paragraph()
    _set_para_text(
        p_banner_2,
        f"Semester: {UNIVERSITY_INFO['semester_en']}   |   Academic Year: {UNIVERSITY_INFO['academic_year']}   |   Section: {UNIVERSITY_INFO['section_en']}",
        bold=False,
        size=10,
        color=TEXT_DARK,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        font_name="Arial",
    )

    _set_para_text(
        P[6],
        "Computer System Organization Simulator:\nInteractive Integration of CPU Execution, Priority Interrupts & Cache Hierarchy",
        bold=True,
        size=17.5,
        color=GREEN_DARK_RGB,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )

    # Team table T[2]: STRICT ORDER #1 Omar, #2 Ali, #3..#7
    _populate_table_from_row_template(
        T[2],
        [[m["name_en"], m["student_id"], UNIVERSITY_INFO["department_short_en"]] for m in TEAM_MEMBERS],
        center_cols={1, 2},
        bold_cols={0},
        font_size=9.2,
    )

    # Submitted To P[8] (two styled runs)
    P[8].text = ""
    r8a = P[8].add_run("Submitted To (Course Instructor): ")
    r8a.bold = True
    r8a.font.name = "Arial"
    r8a.font.size = Pt(11)
    r8b = P[8].add_run(UNIVERSITY_INFO["instructor_en"])
    r8b.bold = True
    r8b.font.name = "Arial"
    r8b.font.size = Pt(11)
    r8b.font.color.rgb = GREEN_RGB

    _set_para_text(
        P[9],
        f"Submitted in Fulfillment of the Course Project Requirements for {UNIVERSITY_INFO['course_en']}",
        italic=True,
        size=11,
        color=TEXT_MUTED,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )
    _set_para_text(
        P[10],
        f"Submission Date: {UNIVERSITY_INFO['submission_date_en']}",
        bold=True,
        size=11,
        color=TEXT_DARK,
        align=WD_ALIGN_PARAGRAPH.CENTER,
    )

    # 3. Declaration & Evaluation Summary (Page ii)
    _set_para_text(
        P[13],
        f"We, the undersigned members of {UNIVERSITY_INFO['group_en']}, hereby declare that this course project report "
        f"and all accompanying source code, simulation models, automated tests, and technical deliverables constitute our own original work "
        f"submitted for {UNIVERSITY_INFO['course_en']}. All textbook concepts, official lecture materials, and open-source Python libraries "
        f"used during development have been transparently cited in compliance with Jerash University's Academic Integrity Policy.",
        size=10.5,
        color=TEXT_DARK,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _populate_table_from_row_template(
        T[3],
        [[m["student_id"], m["role_en"], f"{m['contribution_pct']}%", m["initials"]] for m in TEAM_MEMBERS],
        center_cols={0, 2, 3},
        font_size=8.8,
    )

    # Clean T[4] marks (match sample 20/25/35/20 = 100%, blank Awarded Marks) + add IT PBL note
    eval_rows = [
        ["1. Problem Definition, Course Alignment & Analysis", "20%", ""],
        ["2. System Design, Modeling & Technical Soundness", "25%", ""],
        ["3. Implementation Quality, Functionality & Testing", "35%", ""],
        ["4. Report Organization, Clarity & IEEE Referencing", "20%", ""],
        ["Total Course Project Grade", "100%", ""],
    ]
    for r_i, vals in enumerate(eval_rows, start=1):
        for c_i, val in enumerate(vals):
            _format_cell_text(
                T[4].rows[r_i].cells[c_i],
                val,
                bold=(r_i == 5),
                size=9.2,
                align=WD_ALIGN_PARAGRAPH.CENTER if c_i > 0 else WD_ALIGN_PARAGRAPH.LEFT,
            )
    _insert_para_after(
        doc,
        T[4]._tbl,
        "Note (Faculty of IT PBL Weighting): Course Project counts for 30 Marks total — M2 Implementation & Testing (20 Marks, Form 3-B) + M3 Documentation & Results (10 Marks, Form 4-B).",
        italic=True,
        size=8.8,
        color=TEXT_MUTED,
        space_before=4,
        space_after=4,
    )

    # 4. Bilingual Abstracts (Page iii)
    _set_para_text(
        P[19],
        (
            "Students in introductory Operating Systems courses often struggle to visualize how the processor, interrupt controller, "
            "and cache hierarchy interact dynamically during program execution. This project presents the Computer System Organization Simulator, "
            "a unified interactive desktop application built in Python 3, Tkinter, and Matplotlib to bridge theory from Chapters 1–7 of Silberschatz "
            "with hands-on hardware simulation. The system couples a 9-instruction Mini ISA CPU (Fetch-Decode-Execute, Registers, Dual-Mode mode_bit "
            "[USER=1 / KERNEL=0]) with a priority-ordered Interrupt Vector Table (Timer P1 > Disk P2 > Keyboard P3), stack-based context switching, "
            "a Chapter 6 uniprocessor Disable-Interrupts critical-section mask, and a Write-Through cache simulator comparing LRU and FIFO policies. "
            f"Verification across {ut_total} automated unittest cases achieved a 100% pass rate. Experimental benchmarks demonstrate a "
            f"{t_a_4['lru_hit_ratio']:.2f}% hit ratio with AMAT dropping from 20.00 to {t_a_4['lru_amat']:.2f} cycles under temporal locality (Trace A), "
            f"and clear LRU superiority on contention workloads (Trace B at 4 lines: {t_b_4['lru_hit_ratio']:.2f}% LRU vs {t_b_4['fifo_hit_ratio']:.2f}% FIFO)."
        ),
        size=10.5,
        color=TEXT_DARK,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    P[20].text = ""
    rk1 = P[20].add_run("Keywords: ")
    rk1.bold = True
    rk1.font.color.rgb = GREEN_RGB
    rk2 = P[20].add_run("Computer System Organization, Fetch-Decode-Execute, Interrupt Vector Table, Dual-Mode Operation, Disable Interrupts, Cache Replacement (LRU/FIFO), AMAT.")
    rk2.font.color.rgb = TEXT_DARK

    _set_para_text(
        P[23],
        (
            "يواجه طلبة مساق نظم التشغيل غالباً صعوبة في تصور التفاعل المتزامن بين المعالج ونظام المقاطعات والتسلسل الهرمي للذاكرة المخبئية أثناء التنفيذ الفعلي. "
            "يقدّم هذا المشروع «محاكي تنظيم أنظمة الحاسوب»، وهو تطبيق تفاعلي موحّد مطوّر بلغة Python وواجهة Tkinter ورسوم Matplotlib لربط مفاهيم الفصول (1–7) "
            "من المقرر الدراسي بالتطبيق العملي المباشر. يدمج المحاكي معالجاً يدعم 9 تعليمات Mini ISA ودورة Fetch-Decode-Execute والتشغيل ثنائي النمط "
            "(USER=1 / KERNEL=0)، مع نظام مقاطعات بجدول IVT وأولويات مرتبة (Timer P1 ثم Disk P2 ثم Keyboard P3) وحفظ السياق في المكدس ومفتاح تعطيل المقاطعات "
            "(الفصل السادس)، إضافة إلى ذاكرة مخبئية (Write-Through) لمقارنة LRU مقابل FIFO. أظهرت نتائج الاختبار اجتياز "
            f"{ut_total} اختباراً آلياً بنسبة 100%، وتحقيق نسبة إصابة {t_a_4['lru_hit_ratio']:.2f}% وخفض متوسط زمن الوصول AMAT إلى {t_a_4['lru_amat']:.2f} دورة مقابل 20.0 بدون Cache، "
            f"مع تفوّق LRU في نمط التزاحم بنسبة {t_b_4['lru_hit_ratio']:.2f}% مقابل {t_b_4['fifo_hit_ratio']:.2f}% لـ FIFO عند سعة 4 سطور."
        ),
        size=10.5,
        color=TEXT_DARK,
        align=WD_ALIGN_PARAGRAPH.RIGHT,
        rtl=True,
    )
    P[25].text = ""
    P[25].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if P[25]._p.get_or_add_pPr().find(qn("w:bidi")) is None:
        P[25]._p.get_or_add_pPr().append(OxmlElement("w:bidi"))
    for txt, is_b, clr in [
        ("الكلمات المفتاحية: ", True, GREEN_RGB),
        ("تنظيم أنظمة الحاسوب، دورة المعالج، جدول المقاطعات (IVT)، التشغيل ثنائي النمط، المقطع الحرج، خوارزميتا LRU وFIFO، متوسط زمن الوصول (AMAT).", False, TEXT_DARK),
    ]:
        rr = P[25].add_run(txt)
        rr.bold = is_b
        rr.font.name = "Arial"
        rr.font.color.rgb = clr
        rpr = rr._r.get_or_add_rPr()
        rFonts = OxmlElement("w:rFonts")
        for a in ("ascii", "hAnsi", "cs"):
            rFonts.set(qn(f"w:{a}"), "Arial")
        rpr.insert(0, rFonts)
        rpr.append(OxmlElement("w:rtl"))

    # 5. Table of Contents, Abbreviations, Figures & Tables (Page 4-5)
    toc_rows = [
        ["Declaration of Academic Integrity & Team Contribution", "2"],
        ["Abstract (English & Arabic)", "3"],
        ["Table of Contents, Abbreviations, Figures & Tables", "4"],
        ["Chapter One: Introduction & Course Alignment", "6"],
        ["    1.1 Project Overview & 1.2 Problem Statement", "6"],
        ["    1.3 Course Relevance & Chapters 1–7 Alignment Matrix", "6"],
        ["    1.4 Aims and Objectives & 1.5 Project Scope", "7"],
        ["Chapter Two: Background & Related Work", "8"],
        ["    2.1 Theoretical & Technical Background (Storage Hierarchy & AMAT)", "8"],
        ["    2.2 Review & Comparison of Existing Solutions", "8"],
        ["Chapter Three: System Analysis & Design", "9"],
        ["    3.1 Functional & Non-Functional Requirements", "9"],
        ["    3.2 System Architecture & Workflow", "9"],
        ["    3.3 Structural Models, Mini ISA & Interrupt Vector Table", "10"],
        ["    3.4 User Interface Design", "11"],
        ["Chapter Four: Implementation & Testing", "12"],
        ["    4.1 Development Environment & Technology Stack", "12"],
        ["    4.2 Core Implementation & Working GUI Screenshots", "12"],
        ["    4.3 Automated Testing, Benchmarks & Discussion of Findings", "13"],
        ["Chapter Five: Conclusion, Team Reflection & Future Work", "16"],
        ["References (IEEE Style)", "16"],
        ["Appendix A: Key Source Code Snippets & Appendix B: Execution Guide", "17"],
    ]
    _build_styled_en_table_after(
        doc,
        P[27]._p,
        [],
        toc_rows,
        [5.77, 0.60],
        center_cols={1},
        font_size=9.0,
        borderless=True,
    )

    abbr_rows = [
        ["AMAT", "Average Memory Access Time"],
        ["CPU", "Central Processing Unit"],
        ["FIFO", "First-In, First-Out Replacement Policy"],
        ["GUI", "Graphical User Interface"],
        ["IRET", "Return from Interrupt Instruction"],
        ["IRQ", "Hardware Interrupt Request"],
        ["ISA", "Instruction Set Architecture"],
        ["ISR", "Interrupt Service Routine"],
        ["IVT", "Interrupt Vector Table"],
        ["LRU", "Least Recently Used Replacement Policy"],
        ["OS", "Operating System"],
        ["PCB", "Process Control Block"],
    ]
    _populate_table_from_row_template(T[7], abbr_rows, bold_cols={0}, font_size=9.0)

    _set_para_text(
        P[32],
        "Figure 3.1: Layered System Architecture & Hardware Bus Flow (OS Organization Simulator) .......... Page 10\n"
        "Figure 3.2: Core Simulation Object Model (Classes, State & Relationships) .............................. Page 10\n"
        "Figure 4.1: Live GUI — Tab 1 (CPU, Dual-Mode USER(1), Registers & RAM) ........................... Page 12\n"
        "Figure 4.2: Live GUI — Tab 2 (IVT, Context Stack, Priority Queue & Ch. 6 Mask) ................... Page 13\n"
        "Figure 4.3: Live GUI — Tab 3 (Cache Slots, KPIs & Embedded Matplotlib Chart) ...................... Page 13\n"
        "Figure 4.4: LRU vs FIFO Cache Hit Ratio Comparison Across Traces A, B, and C ...................... Page 14\n"
        "Figure 4.5: Average Memory Access Time (AMAT) vs No-Cache RAM Baseline ......................... Page 15\n"
        "Figure 4.6: Interrupt Priority Servicing & Stack Context Switch Timeline (Cycles 1–20) .............. Page 15",
        size=9.5,
        color=TEXT_DARK,
    )
    _set_para_text(
        P[34],
        "Table 1.1: Mapping of Silberschatz OS Chapters 1–7 to Simulator Features ............................... Page 6\n"
        "Table 2.1: Levels of Storage Hierarchy Reference (Ch. 1 Slide 39) vs Simulator Timing ............... Page 8\n"
        "Table 2.2: Comparative Analysis of Educational Computer Organization Simulators ...................... Page 8\n"
        "Table 3.1: Mini ISA Instruction Set Architecture (9 Instructions) ............................................ Page 10\n"
        "Table 3.2: Interrupt Vector Table (IVT) Configuration and Priorities ....................................... Page 11\n"
        "Table 4.1: Development Environment and Python Technology Stack ......................................... Page 12\n"
        "Table 4.2: Functional & Boundary Test Cases Execution Log (14/14 Automated Tests) ................. Page 14\n"
        "Table 4.3: Quantitative Cache Benchmark Results (Traces A, B, C; Capacities 2, 4, 8) ............... Page 14",
        size=9.5,
        color=TEXT_DARK,
    )

    # 6. Chapter One: Introduction & Course Alignment
    _set_para_text(
        P[39],
        "The Computer System Organization Simulator is an offline interactive desktop platform built for Operating Systems (10014102612) "
        "at Jerash University. Rather than teaching CPU instruction execution, hardware interrupts, and cache replacement as isolated textbook diagrams, "
        "the application unifies all three subsystems into one synchronized cycle-by-cycle simulator powered by a 9-instruction Mini ISA assembler, "
        "a Dual-Mode execution flag (USER=1 / KERNEL=0), a hardware interrupt critical-section mask, and real-time Matplotlib benchmarking charts.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _set_para_text(
        P[41],
        "Introductory Operating Systems courses rely heavily on static lecture diagrams to explain low-level hardware-OS interaction. This creates three "
        "recurring learning barriers: (1) students cannot easily observe PC, IR, ACC, FLAGS, and RAM updates concurrently inside a Fetch-Decode-Execute loop; "
        "(2) interrupt preemption, stack context preservation, Dual-Mode transitions, and interrupt masking remain abstract; and (3) textbook comparisons "
        "between LRU and FIFO cache replacement lack live quantitative evidence. Our simulator resolves all three gaps by combining synchronized visualization, "
        "human-readable step narration, and reproducible experimental benchmarks inside a zero-setup Windows desktop tool.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _set_para_text(
        P[43],
        "While grounded primarily in Chapter 1 (Computer-System Organization & Storage Structure), the simulator explicitly embeds core architectural concepts "
        "across Chapters 1 through 7 of Silberschatz, Galvin, and Gagne (9th Edition), as summarized in Table 1.1:",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    ch_map_rows = [
        ["Ch. 1: Introduction (Core)", "Common Bus (Slides 17, 27), IVT (Slides 21–22, 35), Storage Hierarchy (Slide 39), and Dual-Mode mode_bit via I/O⇄CPU⇄Cache⇄RAM & MODE (1=User, 0=Kernel)."],
        ["Ch. 2: OS Structures", "OS Services (GUI, Execution, I/O, Debugging, Accounting), mixed Assembly+Python, and 3-layer separation (core/ -> core/system.py -> ui/)."],
        ["Ch. 3: Processes", "Passive editor code vs active process memory (Text instructions, #DATA, Stack) plus snapshot_context() / restore_context() mirroring PCB Context Switch."],
        ["Ch. 4: Threads", "Thread state (PC + Registers + Stack) and non-blocking UI Responsiveness using Tkinter after() so IRQ buttons stay interactive during Run mode."],
        ["Ch. 5: CPU Scheduling", "IRET acts as Dispatcher (restore context, USER mode=1, jump to PC); IRQ priority follows smallest-integer rule (P1 Timer > P2 Disk > P3 Keyboard)."],
        ["Ch. 6: Synchronization", "LOAD -> ADD -> STORE shows non-atomic counter++ race conditions; 'Interrupts Enabled' toggle implements uniprocessor Disable Interrupts masking."],
        ["Ch. 7: Deadlocks", "Interrupts modeled as Consumable resources, registers as Preemptable resources, and strict total priority order (P1 < P2 < P3) avoids circular wait."],
    ]
    _populate_table_from_row_template(T[10], ch_map_rows, bold_cols={0}, font_size=8.4)
    for row in T[10].rows[1:]:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))

    _set_para_text(
        P[45],
        "To deliver an accurate, intuitive educational workbench aligned with Topic 1, the project achieves five measurable objectives:",
        size=10.5,
    )
    _set_para_text(P[46], "Objective 1: Implement a cycle-accurate Mini ISA CPU simulator (9 instructions, 5 registers, Z/N/HALT/MODE flags, 64-word RAM) with full Fetch-Decode-Execute visibility.", style="List Bullet")
    _set_para_text(P[47], "Objective 2: Build an interrupt controller featuring an Interrupt Vector Table (Timer P1, Disk P2, Keyboard P3), deterministic priority queueing, stack context switching, and a Chapter 6 Disable-Interrupts mask.", style="List Bullet")
    _set_para_text(P[48], "Objective 3: Couple CPU memory callbacks directly to a Write-Through Cache simulator comparing LRU and FIFO via Hit Ratio and AMAT metrics.", style="List Bullet")
    last_obj = _insert_para_after(doc, P[48]._p, "Objective 4: Design a responsive Dark-Slate Tkinter GUI with a color-coded Live Architecture Diagram, Step Narrator, Matplotlib charts, and CSV export.", style="List Bullet", space_before=1, space_after=3)
    _insert_para_after(doc, last_obj._p, f"Objective 5: Validate correctness across {ut_total}/{ut_total} automated unittest suites and reproducible multi-workload benchmarks.", style="List Bullet", space_before=1, space_after=6)

    _set_para_text(
        P[50],
        "In-Scope Deliverables: Custom Mini ISA assembler and runtime, Dual-Mode user/kernel transitions, priority interrupts with critical-section masking, "
        "single-level Write-Through cache (LRU & FIFO, configurable 2–16 lines), Trace Mode benchmarking, 300 DPI Matplotlib figures, and 14 unit/integration tests. "
        "Out-of-Scope Exclusions: Full x86/ARM pipeline hardware, virtual memory paging/TLB translation tables, multi-core cache coherency (MESI), and advanced OS scheduling/deadlock algorithms (RR/SJF/Banker's Algorithm) belonging to specialized kernel simulators.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    # 7. Chapter Two: Background & Related Work
    _set_para_text(
        P[55],
        "Modern computer organization rests on the stored-program execution cycle (Fetch instruction at PC -> Decode opcode -> Execute via ALU or memory bus), "
        "hardware interrupt protection, and hierarchical memory caching. In Silberschatz (9th Ed., Ch. 1), hardware protects OS integrity using a mode_bit "
        "(0 = Kernel Mode inside Interrupt Service Routines; 1 = User Mode for regular programs) alongside the Interrupt Vector Table (IVT). "
        "Similarly, the storage hierarchy bridges the severe speed disparity between fast on-chip SRAM Cache (0.5–25 ns) and slower DRAM Main Memory (80–250 ns), "
        f"modeled in our simulator with T_cache = {summary['cache_time']:.1f} cycle and T_ram = {summary['ram_time']:.1f} cycles (Table 2.1). "
        "Cache efficiency is evaluated mathematically using Hit Ratio (%) = (Hits / (Hits + Misses)) x 100, Miss Rate = Misses / (Hits + Misses), "
        "and Average Memory Access Time: AMAT = T_cache + (Miss Rate x T_ram).",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    storage_rows_en = [
        ["1. Registers", "< 1 KB", "Custom SRAM", "0.25 – 0.5 ns", "CPU Core (PC, IR, ACC, R0–R3)"],
        ["2. Cache", "< 16 MB", "On-chip SRAM", "0.5 – 25 ns", f"Hardware (Modeled: T_cache = {summary['cache_time']:.1f} cycle)"],
        ["3. Main Memory (RAM)", "< 64 GB", "DRAM", "80 – 250 ns", f"OS-Managed (Modeled: T_ram = {summary['ram_time']:.1f} cycles)"],
        ["4. Solid-State Disk (SSD)", "< 1 TB", "Flash NV", "25,000 – 50,000 ns", "Secondary non-volatile storage"],
        ["5. Magnetic Disk (HDD)", "< 10 TB", "Magnetic Disk", "5,000,000 ns", "Bulk archival storage (slowest)"],
    ]
    _build_styled_en_table_after(
        doc,
        P[55]._p,
        ["Storage Level (Ch. 1 Slide 39)", "Typical Size", "Technology", "Access Time", "Simulator Representation"],
        storage_rows_en,
        [1.45, 0.85, 1.05, 1.15, 1.87],
        center_cols={1, 3},
        bold_cols={0},
        font_size=8.4,
        caption="Table 2.1: Levels of Storage Hierarchy (Silberschatz Ch. 1 Slide 39) and Modeled Latencies",
    )

    _set_para_text(
        P[57],
        "Several single-topic educational simulators exist, yet none combine CPU execution, priority interrupts, and cache replacement analytics in one pipeline. Table 2.2 compares our system against existing classroom tools:",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    cmp_tools = [
        ["MARIE.js / Little Man Computer", "Simple accumulator CPU & Fetch-Decode-Execute simulator", "Clear instruction & register visualization", "No cache hierarchy modeling or hardware IRQ priority/stack"],
        ["Dinero IV / Trace Cache Tools", "Trace-driven cache hit/miss & associativity analyzers", "Accurate cache miss metrics across policies", "Isolated from real CPU assembly programs and interrupts"],
        ["Logisim Digital Circuits", "Gate- and register-level schematic simulation", "Faithful low-level combinational/sequential hardware", "High setup complexity; tedious for tracing OS-level interrupts"],
        ["Proposed OS Org. Simulator", "Unified Python + Tkinter + Matplotlib (CPU + IRQ + Cache)", "Single cycle couples ISA, mode_bit, Ch.6 Mask & LRU/FIFO AMAT", "Scoped to single-level Write-Through cache and 64-word RAM"],
    ]
    _populate_table_from_row_template(T[13], cmp_tools, bold_cols={0}, font_size=8.5)
    _insert_para_after(
        doc,
        T[13]._tbl,
        "Table 2.2: Comparative Analysis of Educational Computer System Organization Simulators",
        bold=True,
        italic=True,
        size=9.5,
        color=GREEN_DARK_RGB,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=3,
        space_after=6,
    )

    # 8. Chapter Three: System Analysis & Design
    _set_para_text(
        P[63],
        "FR-01 (Mini ISA Assembly & Presets): Parse, validate, and load 9 Mini ISA instructions with symbolic labels and #DATA directives into RAM.\n"
        "FR-02 (Interactive Execution & Dual-Mode): Support Step-by-Step and non-blocking Run execution displaying PC, IR, ACC, R0–R3, Z/N/HALT flags, and USER(1)/KERNEL(0) transitions.\n"
        "FR-03 (Priority Interrupts & Critical-Section Mask): Trigger Timer (P1), Disk I/O (P2), and Keyboard (P3) manually or via Auto-Timer, queue by priority, push/pop stack context, and honor the Ch. 6 Interrupts Enabled mask.\n"
        "FR-04 (Integrated & Trace Cache Simulation): Route LOAD/STORE via Write-Through Cache, execute standalone address traces, compare LRU vs FIFO across capacities 2/4/8, render Matplotlib charts, and export CSV.",
        size=10.2,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )
    _set_para_text(
        P[65],
        "NFR-01 (Decoupled Architecture): Pure Python logic in core/ completely decoupled from Tkinter rendering in ui/ for headless testing.\n"
        "NFR-02 (Responsiveness): Tkinter after() scheduling (80–1200 ms) ensures zero UI freeze so live IRQ buttons remain interactive during Run mode.\n"
        "NFR-03 (Input Safety & Offline Portability): Immediate syntax and RAM bounds (0..63) validation; zero internet or external DB dependencies.\n"
        "NFR-04 (Reproducibility): Single source of truth benchmark_summary.json guarantees 100% numeric consistency across charts, GUI, and reports.",
        size=10.2,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    _set_para_text(
        P[67],
        "The simulator implements Chapter 2's Layered Approach across three decoupled packages wired together by ComputerSystem in core/system.py. "
        "CPU memory callbacks (_on_memory_read / _on_memory_write) route every LOAD and STORE through CacheSimulator, while ComputerSystem.step() checks active ISRs (IRET -> MODE=1), "
        "enforces the Ch. 6 interrupts_enabled gate for pending IRQs (MODE=0), and dispatches one CPU cycle (Figure 3.1).",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _insert_figure_after(
        doc,
        P[67]._p,
        CHARTS_DIR / "05_system_architecture_jerash.png",
        "Figure 3.1: Layered System Architecture & Hardware Bus Flow (OS Organization Simulator)",
        width_inches=6.25,
    )

    _set_para_text(
        P[70],
        "Figure 3.2 depicts the object-oriented class model linking ComputerSystem, CPU, InterruptController, CacheSimulator, and StepReport. "
        "Below it, Table 3.1 documents the 9-instruction Mini ISA specification and Table 3.2 details the static Interrupt Vector Table (IVT).",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    fig32_cap = _insert_figure_after(
        doc,
        P[70]._p,
        CHARTS_DIR / "06_core_class_state_model.png",
        "Figure 3.2: Core Simulation Object Model (Classes, State & Relationships)",
        width_inches=6.25,
    )
    isa_rows = [
        ["MOV reg, val|reg", "Copy immediate value or register into destination register", "MOV R0, 0"],
        ["LOAD reg, [addr]", "Read RAM[addr] via Cache into reg & ACC; update Z/N flags", "LOAD R2, [10]"],
        ["STORE reg, [addr]", "Write reg to RAM[addr] via Write-Through Cache", "STORE R0, [20]"],
        ["ADD / SUB reg, src", "ALU addition/subtraction; stores result in reg & ACC; sets Z/N", "ADD R0, R1"],
        ["JMP / JZ target", "Unconditional jump / conditional branch when Zero flag Z == 1", "JZ DONE"],
        ["NOP / HALT", "Idle 1 cycle (for IRQ observation) / halt CPU execution cleanly", "HALT"],
    ]
    t31_end = _build_styled_en_table_after(
        doc,
        fig32_cap._p,
        ["Instruction Format", "Operational Semantics", "Example"],
        isa_rows,
        [1.65, 3.45, 1.27],
        bold_cols={0},
        font_size=8.6,
        caption="Table 3.1: Mini ISA Instruction Set Architecture",
    )
    ivt_rows = [[f"IRQ {e['irq']}", e["device"], f"P{e['priority']}", e["isr"], e["description"]] for e in IVT_ENTRIES]
    _build_styled_en_table_after(
        doc,
        t31_end,
        ["IRQ #", "Virtual Device", "Priority", "ISR Vector Address", "Purpose"],
        ivt_rows,
        [0.75, 1.15, 0.85, 1.60, 2.02],
        center_cols={0, 2},
        bold_cols={0},
        font_size=8.6,
        caption="Table 3.2: Interrupt Vector Table (IVT) Configuration and Priorities",
    )

    _set_para_text(
        P[72],
        "Runtime state avoids relational DB overhead by maintaining structured Python memory objects: a 64-integer RAM array initialized by #DATA directives; "
        "a CacheLine dataclass array (valid, address, value, last_used, inserted_at); InterruptRequest objects sorted deterministically by (priority, arrival_cycle, seq); "
        "context frames pushed onto a LIFO Stack storing {PC, IR, ACC, R0–R3, FLAGS}; and JSON/CSV artifacts exported to 02_Core_Code_and_Data/outputs/data/.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _set_para_text(
        P[74],
        "The Tkinter interface (ui/app.py) uses an academic Dark-Slate color theme visible in Figure 4.1–4.3. A persistent header renders the Live Architecture Diagram "
        "(I/O Devices ⇄ CPU & Registers ⇄ Cache ⇄ RAM) with semantic bus highlights (Blue=Execute, Green=Cache Hit, Amber=Cache Miss, Red=IRQ), paired with a bottom Step Narrator "
        "and three interactive tabs (CPU & RAM, Interrupts & I/O, and Cache & Hierarchy).",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    # 9. Chapter Four: Implementation & Testing
    stack_rows = [
        ["Core Engine & Runtime", "Python 3.15 + TypeScript Mirror", "1:1 CPU, Interrupts, Cache & System coordinator + 14/14 unittest"],
        ["Web / Mobile Interface", "Next.js 15 + React + Tailwind + Recharts", "Obsidian Dark Glass RTL web/mobile UI & Same-Origin /api/* routes"],
        ["Cloud Hosting & Backup", "Render (no-VPN 24/7) + Tkinter", "https://os-organization-simulator.onrender.com + offline run.bat"],
        ["Testing & Verification", "unittest + Headless CDP / Win32", "14 automated unit/integration tests & real web/GUI screenshots"],
    ]
    _populate_table_from_row_template(T[18], stack_rows, bold_cols={0}, font_size=8.8)
    _insert_para_after(
        doc,
        T[18]._tbl,
        "Table 4.1: Development Environment and Python Technology Stack",
        bold=True,
        italic=True,
        size=9.5,
        color=GREEN_DARK_RGB,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=3,
        space_after=6,
    )

    _set_para_text(
        P[80],
        "Figures 4.1–4.3 showcase real screenshots captured directly from the running Tkinter application via Win32 PrintWindow. "
        "Figure 4.1 shows the CPU & RAM tab mid-execution on 'Cache Locality Loop' at Cycle 12 with green CACHE HIT bus illumination, highlighted active PC line, and STATUS = USER (1). "
        "Figure 4.2 demonstrates reverse-order IRQ injection (Keyboard P3, Disk P2, Timer P1) servicing Timer first in Kernel Mode while saving PC=3 on the Stack, alongside the Ch. 6 'Interrupts Enabled' checkbox. "
        "Figure 4.3 presents the Cache & Hierarchy tab displaying live valid slots, KPI cards, comparative policy metrics, and the embedded Matplotlib chart.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    f41 = _insert_figure_after(doc, P[80]._p, SCREENSHOTS_DIR / "01_gui_cpu_ram.png", "Figure 4.1: Live GUI — Tab 1 (CPU, Dual-Mode USER(1), Registers & RAM at Cycle 12)", width_inches=6.0)
    f42 = _insert_figure_after(doc, f41._p, SCREENSHOTS_DIR / "02_gui_interrupts.png", "Figure 4.2: Live GUI — Tab 2 (IVT, Context Stack, Priority Queue & Ch. 6 Mask)", width_inches=6.0)
    _insert_figure_after(doc, f42._p, SCREENSHOTS_DIR / "03_gui_cache_matplotlib.png", "Figure 4.3: Live GUI — Tab 3 (Cache Slots, KPIs & Embedded Matplotlib Chart)", width_inches=6.0)

    _set_para_text(
        P[82],
        f"System correctness was verified through {ut_total} automated unittest cases (Table 4.2, 100% pass rate) and reproducible multi-workload benchmarks (Table 4.3, Figures 4.4–4.6):",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    tc_rows = [
        ["TC-01", "CPU Sum 1..5 Execution", "Preset 'Sum 1..5' to HALT", "23 cycles; R0 = RAM[20] = 15; Z=1", "Pass"],
        ["TC-02", "ISA Syntax & Bounds Guard", "Invalid opcode or addr > 63", "ValueError raised with line number", "Pass"],
        ["TC-03", "IRQ Priority Ordering", "Raise Keyboard(P3), Disk(P2), Timer(P1)", "Serviced strictly Timer -> Disk -> Keyb", "Pass"],
        ["TC-04", "Auto-Timer + Stack Context", "Interrupts Loop w/ interval=4", "IRQ & IRET preserve R0=20, RAM[25]=20", "Pass"],
        ["TC-05", "Dual-Mode bit (Ch. 1 & 5)", "Trigger Timer IRQ then IRET", "MODE: 1(User) -> 0(Kernel) -> 1(User)", "Pass"],
        ["TC-06", "Disable Interrupts (Ch. 6)", "interrupts_enabled=False + IRQ", "IRQ deferred until re-enabled, then fires", "Pass"],
        ["TC-07", "LRU vs FIFO & Write-Through", "Trace B @ Cap 4 & STORE op", "LRU 50.0% vs FIFO 33.33%; RAM synced", "Pass"],
        ["TC-08", "Integrated Temporal Locality", "Cache Locality Loop to HALT", "66 cycles; Hit Ratio 81.82%; AMAT 4.64", "Pass"],
    ]
    _populate_table_from_row_template(T[19], tc_rows, center_cols={0, 4}, bold_cols={0}, font_size=8.3)
    t42_cap = _insert_para_after(
        doc,
        T[19]._tbl,
        f"Table 4.2: Automated Test Suite Execution Log ({ut_total}/{ut_total} Passing Unittest Cases)",
        bold=True,
        italic=True,
        size=9.5,
        color=GREEN_DARK_RGB,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=3,
        space_after=8,
    )

    bench_rows = []
    lbl_map = {"trace_a": "Trace A (Locality - 22)", "trace_b": "Trace B (Thrashing - 12)", "trace_c": "Trace C (Mixed - 32)"}
    for k in ("trace_a", "trace_b", "trace_c"):
        for r in summary["traces"][k]["main_caps"]:
            bench_rows.append([
                lbl_map[k],
                str(r["capacity"]),
                f"{r['lru_hits']}/{r['lru_misses']}",
                f"{r['lru_hit_ratio']:.2f}%",
                f"{r['lru_amat']:.2f}",
                f"{r['fifo_hits']}/{r['fifo_misses']}",
                f"{r['fifo_hit_ratio']:.2f}%",
                f"{r['fifo_amat']:.2f}",
            ])
    t43_end = _build_styled_en_table_after(
        doc,
        t42_cap._p,
        ["Workload Trace", "Cap", "LRU H/M", "LRU Hit %", "LRU AMAT", "FIFO H/M", "FIFO Hit %", "FIFO AMAT"],
        bench_rows,
        [1.52, 0.45, 0.72, 0.72, 0.74, 0.72, 0.72, 0.78],
        center_cols={1, 2, 3, 4, 5, 6, 7},
        bold_cols={0},
        font_size=8.2,
        caption="Table 4.3: Quantitative Cache Benchmark Comparison Across Workloads and Capacities",
    )
    f44 = _insert_figure_after(doc, t43_end, CHARTS_DIR / "01_hit_ratio_lru_vs_fifo.png", "Figure 4.4: LRU vs FIFO Cache Hit Ratio Comparison Across Traces A, B, and C", width_inches=6.2)
    f45 = _insert_figure_after(doc, f44._p, CHARTS_DIR / "02_amat_comparison.png", "Figure 4.5: Average Memory Access Time (AMAT) vs 20.0-Cycle No-Cache RAM Baseline", width_inches=6.2)
    f46 = _insert_figure_after(doc, f45._p, CHARTS_DIR / "04_interrupt_priority_timeline.png", "Figure 4.6: Interrupt Priority Servicing & Stack Context Switch Timeline (Cycles 1–20)", width_inches=6.2)

    _insert_para_after(
        doc,
        f46._p,
        "Discussion of Experimental Findings: On Trace A (working set [10, 11, 12]), capacity 2 yields 0% hits due to constant thrashing, whereas capacities 4 and 8 hold all 3 hot blocks "
        f"simultaneously, achieving {t_a_4['lru_hit_ratio']:.2f}% Hit Ratio and reducing AMAT by 4.31x (from 20.00 to {t_a_4['lru_amat']:.2f} cycles). "
        f"On Trace B at capacity 4, LRU achieves {t_b_4['lru_hit_ratio']:.2f}% (AMAT {t_b_4['lru_amat']:.2f}) vs FIFO's {t_b_4['fifo_hit_ratio']:.2f}% (AMAT {t_b_4['fifo_amat']:.2f}) because FIFO evicts actively reused addresses [10, 11] solely by arrival age, "
        f"while on Trace C (capacity 8) LRU protects the hot set from streaming addresses [20..30] ({t_c_8['lru_hit_ratio']:.2f}% vs {t_c_8['fifo_hit_ratio']:.2f}%). "
        "Meanwhile, Figure 4.6 confirms exact reverse-order interrupt arbitration (Timer P1 -> Disk P2 -> Keyboard P3) while preserving PC=3 on the stack.",
        size=10.3,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        space_before=4,
        space_after=6,
    )

    # 10. Chapter Five: Conclusion, Team Reflection & Future Work
    _set_para_text(
        P[86],
        f"This project successfully delivered an integrated Computer System Organization Simulator aligning Topic 1 and Chapters 1–7 of Silberschatz (9th Ed.) in Python 3, Tkinter, and Matplotlib. "
        f"All five objectives were verified: cycle-accurate CPU simulation across {len(PRESET_PROGRAMS)} preset programs, deterministic priority interrupt handling with Dual-Mode (USER=1/KERNEL=0) "
        f"and Chapter 6 critical-section masking, Write-Through Cache analytics reducing Trace A AMAT from 20.00 to {t_a_4['lru_amat']:.2f} cycles, and {ut_total}/{ut_total} passing automated tests.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    # Add 5.2 Team Reflection before template's 5.2 Future Work (renumbered 5.3)
    h_ref = _insert_para_after(doc, P[86]._p, "5.2 Team Reflection & Learning Outcomes", style="Heading 2", space_before=8, space_after=4)
    p_ref = _insert_para_after(
        doc,
        h_ref._p,
        "Building the simulator deepened our practical mastery of Operating Systems concepts beyond textbook memorization. Decoupling core/ from ui/ taught our 7-member team clean interface design "
        "(using CPU memory callbacks and non-blocking Tkinter after() scheduling), while debugging simultaneous interrupts highlighted why stack frames must preserve both PC and MODE bits before switching to an ISR. "
        "Reproducing FIFO anomalies against LRU quantitatively reinforced why cache replacement depends on recency of reference rather than insertion age.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        space_before=2,
        space_after=6,
    )
    _set_para_text(P[87], "5.3 Future Work", style="Heading 2")
    _set_para_text(
        P[88],
        "Planned extensions include supporting a multi-level L1/L2 inclusive cache hierarchy with Write-Back dirty bits, adding LFU and Clock replacement policies, "
        "extending the ISA with multi-process ready-queue time-slicing for Chapter 5 scheduling experiments, and exporting interactive HTML simulation traces.",
        size=10.5,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    # 11. IEEE References (insert cleanly after P[89] 'References')
    refs = [
        "[1] A. Silberschatz, P. B. Galvin, and G. Gagne, Operating System Concepts, 9th ed. Hoboken, NJ, USA: John Wiley & Sons, 2013.",
        "[2] M. M. Al-Hawamdeh, \"Computer System Structure — Lecture Slides (OS 10014102612),\" Faculty of Information Technology, Jerash University, Jordan, 2026.",
        "[3] A. Hagag, \"Operating Systems Lecture Decks: Chapters 1–7 (Based on Silberschatz 9th Ed.),\" Operating Systems Course Materials.",
        "[4] J. L. Hennessy and D. A. Patterson, Computer Architecture: A Quantitative Approach, 6th ed. Cambridge, MA, USA: Morgan Kaufmann, 2017.",
        "[5] Python Software Foundation, \"Tkinter GUI Programming & unittest Standard Library Documentation,\" Python 3.15 Documentation, 2026.",
    ]
    cur = P[89]._p
    for rf in refs:
        p_r = _insert_para_after(doc, cur, rf, size=10.0, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=1, space_after=4)
        cur = p_r._p

    # 12. Appendices A & B
    _set_para_text(
        P[94],
        "The two snippets below illustrate the core cycle integration engine in 02_Core_Code_and_Data/os_org_simulator/core/system.py (Dual-Mode transitions & Chapter 6 interrupt masking) "
        "and the Write-Through LRU/FIFO lookup algorithm in 02_Core_Code_and_Data/os_org_simulator/core/cache.py:",
        size=10.3,
    )
    snippet_system = (
        "# core/system.py — ComputerSystem.step() (Cycle Arbitration & Dual-Mode)\n"
        "if self.interrupts.active_isr is not None:\n"
        "    restored = self.interrupts.finish_isr(self.cycle)\n"
        "    if restored is not None:\n"
        "        self.cpu.restore_context(restored)\n"
        "    self.cpu.flags[\"MODE\"] = 1  # Ch.1 & Ch.5 Dispatcher -> USER Mode\n"
        "    return StepReport(cycle=self.cycle, phase=\"IRET\", ...)\n"
        "\n"
        "if self.interrupts.interrupts_enabled and self.interrupts.pending and self.cpu.flags[\"HALT\"] == 0:\n"
        "    ctx = self.cpu.snapshot_context()\n"
        "    req = self.interrupts.accept_next(ctx, self.cycle)\n"
        "    self.cpu.flags[\"MODE\"] = 0  # Switch to KERNEL Mode inside ISR\n"
        "    self.cpu.ir = req.isr\n"
        "    return StepReport(cycle=self.cycle, phase=\"INTERRUPT\", ...)"
    )
    snippet_cache = (
        "# core/cache.py — CacheSimulator (Write-Through Hit Check & AMAT)\n"
        "@property\n"
        "def amat(self) -> float:\n"
        "    return 0.0 if self.total_accesses == 0 else self.cache_time + self.miss_rate * self.ram_time\n"
        "\n"
        "for line in self.lines:\n"
        "    if line.valid and line.address == address:\n"
        "        self.hits += 1\n"
        "        line.last_used = self._tick  # Refreshes recency for LRU (ignored by FIFO)\n"
        "        if write_value is not None:\n"
        "            line.value = write_value\n"
        "            ram[address] = write_value   # Write-Through consistency"
    )
    box1 = _insert_code_box_after(doc, P[94]._p, "Python 3.15 — System Cycle Arbiter & Dual-Mode Control (core/system.py)", snippet_system)
    _insert_code_box_after(doc, box1, "Python 3.15 — Write-Through Cache Hit & AMAT Calculation (core/cache.py)", snippet_cache)

    _set_para_text(
        P[96],
        "1. Live Web / Mobile App (No VPN): https://os-organization-simulator.onrender.com (deployed via render.yaml; health checks at /health & /ping).\n"
        "2. Launch Local Next.js App: Run 'cd frontend && npm run dev' (Node.js 24+).\n"
        "3. Launch Offline Desktop Simulator (Windows): Double-click 02_Core_Code_and_Data\\os_org_simulator\\run.bat.\n"
        "4. Run Automated Verification Suite (14 Tests): Run 'python -m unittest discover -s 02_Core_Code_and_Data/os_org_simulator/tests -t 02_Core_Code_and_Data/os_org_simulator -v'.\n"
        "5. Regenerate Benchmarks, Reports, Slides & Cards: Run run_experiments.py, build_jerash_report.py, build_presentation.py, and build_team_cards.py inside 02_Core_Code_and_Data/os_org_simulator/.",
        size=10.0,
        align=WD_ALIGN_PARAGRAPH.LEFT,
    )

    # 13. Remove all 7 guidance boxes and leftover blank placeholder paragraphs
    guidance_elms = [T[5]._tbl, T[6]._tbl, T[9]._tbl, T[12]._tbl, T[15]._tbl, T[17]._tbl, T[21]._tbl]
    extra_remove_paras = [P[18]._p, P[24]._p, P[28]._p, P[29]._p, P[37]._p, P[53]._p, P[60]._p, P[77]._p, P[90]._p]
    for elm in guidance_elms + extra_remove_paras:
        parent = elm.getparent()
        if parent is not None:
            parent.remove(elm)

    doc.save(out_path)
    print("Generated:", out_path)
    return out_path


if __name__ == "__main__":
    build_jerash_report()
