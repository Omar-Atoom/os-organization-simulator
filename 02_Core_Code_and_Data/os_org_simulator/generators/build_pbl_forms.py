"""Generate official Jerash University Faculty of IT PBL forms (1-B, 2-B, 3-B & 4-B)."""

from __future__ import annotations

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
from docx.shared import Cm, Inches, Pt, RGBColor

from generators.docx_helpers import (
    NAVY,
    SLATE_DARK,
    SLATE_MUTED,
    _set_cell_margins,
    _set_table_borders,
    _set_table_rtl,
    _shade_cell,
    add_rtl_run,
    set_paragraph_rtl,
)
from generators.metadata import (
    COURSE_INFO,
    PROJECT_ROOT,
    TEAM_MEMBERS,
    UNIVERSITY_INFO,
    load_benchmark_summary,
)

HEADER_SHADE = "D9E6F2"
TEAL_ACCENT = RGBColor(0x0B, 0x66, 0x23)


def _new_pbl_doc() -> Document:
    """Create a tight-margin A4 RTL document matching official Jerash PBL appendix layout."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(0.75)
    sec.bottom_margin = Cm(0.70)
    sec.left_margin = Cm(1.25)
    sec.right_margin = Cm(1.25)

    normal = doc.styles["Normal"]
    normal.font.name = "Segoe UI"
    normal.font.size = Pt(9.5)
    normal.font.color.rgb = SLATE_DARK
    rpr = normal.element.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rpr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs"):
        rFonts.set(qn(f"w:{attr}"), "Segoe UI")
    return doc


def _clear_table_borders(tbl) -> None:
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:bottom w:val="none"/>'
        '<w:left w:val="none"/><w:right w:val="none"/>'
        '<w:insideH w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)


def _set_cell_text(
    cell,
    text: str,
    *,
    bold: bool = False,
    italic: bool = False,
    size: float = 9.0,
    color: RGBColor = SLATE_DARK,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.RIGHT,
    shade: str | None = None,
    pad: tuple[int, int, int, int] = (55, 55, 80, 80),
) -> None:
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if shade:
        _shade_cell(cell, shade)
    _set_cell_margins(cell, top=pad[0], bottom=pad[1], left=pad[2], right=pad[3])
    p = cell.paragraphs[0]
    set_paragraph_rtl(p)
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    add_rtl_run(p, text, bold=bold, italic=italic, size=size, color=color)


def _add_jerash_pbl_header(doc: Document, form_code: str, title_ar: str, subtitle: str, *, page_break_before: bool = False) -> None:
    """Render official Jerash University 3-column PBL header matching PDF pages 7/9/10/12."""
    p_code = doc.add_paragraph()
    set_paragraph_rtl(p_code)
    p_code.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_code.paragraph_format.page_break_before = page_break_before
    p_code.paragraph_format.space_before = Pt(0)
    p_code.paragraph_format.space_after = Pt(2)
    add_rtl_run(p_code, form_code, bold=False, italic=True, size=9, color=SLATE_MUTED)

    hdr_tbl = doc.add_table(rows=1, cols=3)
    hdr_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(hdr_tbl)
    _clear_table_borders(hdr_tbl)
    widths = [Cm(6.5), Cm(4.2), Cm(7.5)]
    for i, w in enumerate(widths):
        hdr_tbl.rows[0].cells[i].width = w
        hdr_tbl.rows[0].cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Right cell (Arabic in RTL table = cell 0)
    c_ar = hdr_tbl.rows[0].cells[0]
    p_ar = c_ar.paragraphs[0]
    set_paragraph_rtl(p_ar)
    p_ar.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_ar.paragraph_format.space_after = Pt(1)
    add_rtl_run(p_ar, UNIVERSITY_INFO["university_ar"], bold=True, size=11.5, color=NAVY)
    p_ar2 = c_ar.add_paragraph()
    set_paragraph_rtl(p_ar2)
    p_ar2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_ar2.paragraph_format.space_after = Pt(0)
    add_rtl_run(p_ar2, UNIVERSITY_INFO["faculty_ar"], bold=True, size=9.5, color=SLATE_DARK)

    # Center cell: Official crest logo
    c_logo = hdr_tbl.rows[0].cells[1]
    p_logo = c_logo.paragraphs[0]
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_after = Pt(0)
    p_logo.add_run().add_picture(str(UNIVERSITY_INFO["logo_path"]), width=Inches(0.44))

    # Left cell (English in RTL table = cell 2)
    c_en = hdr_tbl.rows[0].cells[2]
    p_en = c_en.paragraphs[0]
    p_en.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_en.paragraph_format.space_after = Pt(1)
    r_en = p_en.add_run(UNIVERSITY_INFO["university_en"])
    r_en.bold = True
    r_en.font.name = "Arial"
    r_en.font.size = Pt(11)
    r_en.font.color.rgb = NAVY
    p_en2 = c_en.add_paragraph()
    p_en2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_en2.paragraph_format.space_after = Pt(0)
    r_en2 = p_en2.add_run(UNIVERSITY_INFO["faculty_short_en"])
    r_en2.bold = True
    r_en2.font.name = "Arial"
    r_en2.font.size = Pt(9.5)
    r_en2.font.color.rgb = SLATE_DARK

    # Navy horizontal rule + form title
    p_title = doc.add_paragraph()
    set_paragraph_rtl(p_title)
    p_title.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_title.paragraph_format.space_before = Pt(3)
    p_title.paragraph_format.space_after = Pt(1)
    pPr = p_title._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:top w:val="single" w:sz="14" w:space="4" w:color="1B365D"/></w:pBdr>'))
    add_rtl_run(p_title, title_ar, bold=True, size=13, color=NAVY)

    p_sub = doc.add_paragraph()
    set_paragraph_rtl(p_sub)
    p_sub.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sub.paragraph_format.space_before = Pt(0)
    p_sub.paragraph_format.space_after = Pt(4)
    add_rtl_run(p_sub, subtitle, italic=True, size=9, color=SLATE_MUTED)


def _add_label_para(doc: Document, text: str, *, bold: bool = True, size: float = 9.5, space_before: int = 4) -> None:
    p = doc.add_paragraph()
    set_paragraph_rtl(p)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(2)
    add_rtl_run(p, text, bold=bold, size=size, color=NAVY)


def _add_single_box(doc: Document, text: str, *, min_height_cm: float | None = None, size: float = 8.8) -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(tbl)
    _set_table_borders(tbl, "64748B")
    cell = tbl.cell(0, 0)
    cell.width = Cm(18.2)
    _set_cell_text(cell, text, size=size, pad=(55, 55, 85, 85))
    if min_height_cm:
        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:trHeight {nsdecls("w")} w:val="{int(min_height_cm * 567)}" w:hRule="atLeast"/>'))


def _add_sig_row(doc: Document, items: list[str], *, space_before: int = 8) -> None:
    p = doc.add_paragraph()
    set_paragraph_rtl(p)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(0)
    add_rtl_run(p, "     |     ".join(items), bold=True, size=8.3, color=NAVY)


def build_form_1b() -> Path:
    """Generate official نموذج (1-ب): مقترح مشروع التعلم القائم على المشروع (PBL)."""
    out_dir = PROJECT_ROOT / "01_Presentation_and_Submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "نموذج_1ب_مقترح_مشروع_PBL.docx"

    doc = _new_pbl_doc()
    _add_jerash_pbl_header(
        doc,
        "نموذج (1-ب)",
        "مقترح مشروع التعلم القائم على المشروع (PBL)",
        "المرحلة الأولى M1 – Project Proposal (قسم علم الحاسوب — جامعة جرش)",
    )

    p_dept = doc.add_paragraph()
    set_paragraph_rtl(p_dept)
    p_dept.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_dept.paragraph_format.space_before = Pt(1)
    p_dept.paragraph_format.space_after = Pt(4)
    add_rtl_run(p_dept, "القسم الأكاديمي:  ", bold=True, size=9.5, color=NAVY)
    add_rtl_run(
        p_dept,
        "☐ قسم الشبكات والأمن السيبراني (البرنامج: ......................)      ☑ قسم علم الحاسوب",
        bold=True,
        size=9.5,
        color=SLATE_DARK,
    )

    # Course Metadata Grid (3 rows x 4 cols)
    meta_tbl = doc.add_table(rows=3, cols=4)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(meta_tbl)
    _set_table_borders(meta_tbl, "64748B")
    meta_widths = [Cm(2.7), Cm(6.4), Cm(2.7), Cm(6.4)]
    meta_data = [
        ("اسم المادة", UNIVERSITY_INFO["course_short_ar"], "رقم المادة", UNIVERSITY_INFO["course_code"]),
        ("مدرس المادة", UNIVERSITY_INFO["instructor_ar"], "الشعبة", UNIVERSITY_INFO["section_short_ar"]),
        ("الفصل الدراسي", UNIVERSITY_INFO["semester_ar"], "العام الجامعي", UNIVERSITY_INFO["academic_year"]),
    ]
    for r_i, (k1, v1, k2, v2) in enumerate(meta_data):
        row = meta_tbl.rows[r_i]
        vals = [(k1, True, HEADER_SHADE), (v1, False, None), (k2, True, HEADER_SHADE), (v2, False, None)]
        for c_i, (txt, is_b, shd) in enumerate(vals):
            row.cells[c_i].width = meta_widths[c_i]
            _set_cell_text(row.cells[c_i], txt, bold=is_b, size=8.8, shade=shd, pad=(45, 45, 70, 70))

    # Team Roster (7 approved members per Section 2 approval)
    _add_label_para(doc, "أعضاء الفريق (7 طلاب بموافقة مدرسة المساق وفق البند 3 من تعليمات PBL):", space_before=5)
    team_tbl = doc.add_table(rows=len(TEAM_MEMBERS) + 1, cols=5)
    team_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(team_tbl)
    _set_table_borders(team_tbl, "64748B")
    t_widths = [Cm(0.8), Cm(4.8), Cm(2.3), Cm(8.0), Cm(2.3)]
    headers = ["#", "اسم الطالب", "الرقم الجامعي", "الدور في الفريق", "التوقيع"]
    for c_i, h in enumerate(headers):
        team_tbl.rows[0].cells[c_i].width = t_widths[c_i]
        _set_cell_text(
            team_tbl.rows[0].cells[c_i],
            h,
            bold=True,
            size=8.6,
            align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 2, 4) else WD_ALIGN_PARAGRAPH.RIGHT,
            shade=HEADER_SHADE,
            pad=(45, 45, 55, 55),
        )
    for r_i, m in enumerate(TEAM_MEMBERS, start=1):
        row_vals = [str(m["order"]), m["name"], m["student_id"], m["role"], ""]
        for c_i, val in enumerate(row_vals):
            team_tbl.rows[r_i].cells[c_i].width = t_widths[c_i]
            _set_cell_text(
                team_tbl.rows[r_i].cells[c_i],
                val,
                bold=False,
                size=8.3,
                align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 2, 4) else WD_ALIGN_PARAGRAPH.RIGHT,
                pad=(35, 35, 55, 55),
            )

    # Project Title Table
    _add_label_para(doc, "عنوان المشروع", space_before=4)
    ttl_tbl = doc.add_table(rows=2, cols=2)
    ttl_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(ttl_tbl)
    _set_table_borders(ttl_tbl, "64748B")
    ttl_rows = [
        ("بالعربية", COURSE_INFO["project_title_ar"]),
        ("Project Title (English)", COURSE_INFO["project_title_en"]),
    ]
    for r_i, (lbl, val) in enumerate(ttl_rows):
        ttl_tbl.rows[r_i].cells[0].width = Cm(3.5)
        ttl_tbl.rows[r_i].cells[1].width = Cm(14.7)
        _set_cell_text(ttl_tbl.rows[r_i].cells[0], lbl, bold=True, size=8.6, shade=HEADER_SHADE, pad=(40, 40, 65, 65))
        _set_cell_text(ttl_tbl.rows[r_i].cells[1], val, bold=True, size=8.6, pad=(40, 40, 65, 65))

    _add_label_para(doc, "المشكلة التي يعالجها المشروع وأهدافه", space_before=4)
    _add_single_box(
        doc,
        "تصعب رؤية التفاعل اللحظي بين دورة المعالج (Fetch-Decode-Execute) والمقاطعات والذاكرة المخبئية من الشرح النظري وحده. "
        "يعالج المشروع هذه المشكلة ببناء محاكي تعليمي موحّد يوضح: (1) تنفيذ تعليمات Mini ISA على السجلات والأعلام وحفظ RAM خطوة بخطوة، "
        "(2) جدول IVT والأولويات وحفظ السياق عبر Stack مع التشغيل ثنائي النمط (USER/KERNEL) وقفل المقاطعات، "
        "و(3) قياس أداء الـ Cache (Hit Ratio وAMAT) والمقارنة الكمية بين LRU وFIFO عبر الرسوم البيانية وتصدير CSV.",
        size=8.4,
    )

    _add_label_para(doc, "مخرجات تعلم المادة التي يغطيها المشروع", space_before=4)
    _add_single_box(
        doc,
        "تطبيق مفاهيم تنظيم أنظمة الحاسوب في الفصل الأول (الناقل المشترك، جدول المقاطعات IVT، التشغيل ثنائي النمط mode_bit، والتسلسل الهرمي للتخزين T_cache مقابل T_ram)، "
        "مع ربط معماري بالفصول 2–7: التصميم الطبقي، سياق العملية والـ PCB (Ch.3)، استجابة الواجهة (Ch.4)، الموزع وأولوية الرقم الأصغر (Ch.5)، تعطيل المقاطعات للمقطع الحرج (Ch.6)، ومنع الاختناق بالترتيب الكلي (Ch.7).",
        size=8.4,
    )

    _add_label_para(doc, "الأدوات والتقنيات المقترحة", space_before=4)
    _add_single_box(
        doc,
        "Python 3.15 + مكتبة Tkinter (الواجهة الداكنة التفاعلية والمخطط الحي) + مكتبة Matplotlib (الرسوم البيانية بدقة 300 DPI) + إطار unittest (14 اختبار تحقق آلي) + تصدير CSV / JSON.",
        size=8.4,
    )

    _add_label_para(doc, "خطة العمل المبدئية وتوزيع المهام (وفق مراحل PBL المعتمدة)", space_before=4)
    _add_single_box(
        doc,
        "• M1 المقترح والتخطيط (الأسابيع 1–3): تشكيل الفريق من 7 طلبة، تثبيت الموضوع، واعتماد نموذج (1-ب).\n"
        "• التنفيذ والمتابعة (الأسابيع 4–10): بناء وحدات cpu.py وinterrupts.py وcache.py وربطها في system.py مع واجهة Tkinter ولقاء متابعة (نموذج 2-ب).\n"
        "• M2 التنفيذ والاختبار — 20 علامة (الأسبوع 11–12): استكمال الاختبارات الآلية (14 اختباراً) والعرض العملي الحي أمام المدرسة (نموذج 3-ب).\n"
        "• M3 التوثيق والنتائج — 10 علامات (الأسبوع 13–15): تسليم التقرير النهائي المعتمد (نموذج جامعة جرش)، مناقشة النتائج، والعرض النهائي والدفاع (نموذج 4-ب).",
        size=8.3,
    )

    p_dec = doc.add_paragraph()
    set_paragraph_rtl(p_dec)
    p_dec.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_dec.paragraph_format.space_before = Pt(5)
    p_dec.paragraph_format.space_after = Pt(2)
    add_rtl_run(p_dec, "قرار مدرس المادة:    ☐ مقبول      ☐ مقبول مع تعديلات      ☐ مرفوض", bold=True, size=9.2, color=NAVY)

    _add_label_para(doc, "ملاحظات مدرس المادة", bold=True, size=8.8, space_before=2)
    _add_single_box(doc, "", min_height_cm=1.0)
    _add_sig_row(doc, ["مدرس المادة: د. مجد محمد الحوامدة", "التوقيع: ........................", "التاريخ:      /      / 2026"], space_before=6)

    doc.save(out_path)
    print("Generated:", out_path)
    return out_path


def build_form_2b(summary: dict) -> Path:
    """Generate official نموذج (2-ب): نموذج متابعة تقدم مشروع PBL."""
    out_dir = PROJECT_ROOT / "01_Presentation_and_Submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "نموذج_2ب_متابعة_تقدم_مشروع_PBL.docx"

    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    ut_total = summary["unittest"]["total_tests"]

    doc = _new_pbl_doc()
    _add_jerash_pbl_header(
        doc,
        "نموذج (2-ب)",
        "نموذج متابعة تقدم مشروع PBL",
        "يُعبأ في كل لقاء متابعة (كل أسبوعين على الأقل) – للمتابعة والتوثيق دون علامة",
    )

    # Top metadata box (3 rows x 4 cols)
    meta_tbl = doc.add_table(rows=3, cols=4)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(meta_tbl)
    _set_table_borders(meta_tbl, "64748B")
    meta_widths = [Cm(2.9), Cm(6.5), Cm(2.5), Cm(6.3)]

    # Row 0: span across 3 cells for project title
    r0 = meta_tbl.rows[0]
    r0.cells[0].width = meta_widths[0]
    _set_cell_text(r0.cells[0], "عنوان المشروع", bold=True, size=8.8, shade=HEADER_SHADE, pad=(45, 45, 70, 70))
    merged = r0.cells[1].merge(r0.cells[3])
    merged.width = Cm(15.3)
    _set_cell_text(merged, f"{COURSE_INFO['project_title_ar']}", bold=True, size=8.8, pad=(45, 45, 70, 70))

    rows_meta = [
        ("اسم المادة / الشعبة", f"{UNIVERSITY_INFO['course_short_ar']} ({UNIVERSITY_INFO['course_code']}) — شعبة (2)", "مدرس المادة", UNIVERSITY_INFO["instructor_ar"]),
        ("رقم اللقاء", "لقاء المتابعة الدوري (مراجعة منتصف الفصل)", "التاريخ", UNIVERSITY_INFO["submission_date_ar"]),
    ]
    for r_i, (k1, v1, k2, v2) in enumerate(rows_meta, start=1):
        row = meta_tbl.rows[r_i]
        for c_i, (txt, is_b, shd) in enumerate([(k1, True, HEADER_SHADE), (v1, False, None), (k2, True, HEADER_SHADE), (v2, False, None)]):
            row.cells[c_i].width = meta_widths[c_i]
            _set_cell_text(row.cells[c_i], txt, bold=is_b, size=8.4, shade=shd, pad=(28, 28, 60, 60))

    p_stg = doc.add_paragraph()
    set_paragraph_rtl(p_stg)
    p_stg.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_stg.paragraph_format.space_before = Pt(3)
    p_stg.paragraph_format.space_after = Pt(2)
    add_rtl_run(p_stg, "المرحلة الحالية:   ☐ M1 المقترح والتخطيط     ☑ M2 التنفيذ والاختبار     ☐ M3 التوثيق والنتائج", bold=True, size=9.0, color=NAVY)

    _add_label_para(doc, "1. حضور الطلبة ومساهماتهم", space_before=1)
    done_next_map = {
        1: ("إنجاز ComputerSystem.step() وربط mode_bit + التنسيق", "مراجعة التقرير النهائي (نموذج جرش) وتنسيق البروفة الشفهية"),
        2: ("بناء محاكي CPU ودورة FDE و9 تعليمات و4 برامج نموذجية", "توثيق أمثلة Mini ISA والربط مع PCB في الفصل الثالث"),
        3: ("تطوير IVT وأولويات P1>P2>P3 ومفتاح Disable Interrupts (Ch.6)", "إعداد سيناريو عرض المقاطعات المباشر لجلسة M2"),
        4: ("تطوير محاكي Cache (LRU vs FIFO) ومعادلة AMAT وتصدير CSV", "تدقيق جداول مقارنة السعات (2، 4، 8) للتقرير النهائي"),
        5: ("تطوير واجهة Tkinter والمخطط الحي ولوحتي CPU والمقاطعات", "ضبط مظهر لقطات الشاشة وتجهيز العرض التفاعلي على جهاز الكلية"),
        6: (f"دمج رسوم Matplotlib وجمع نتائج Trace B (LRU {t_b_4['lru_hit_ratio']:.0f}% مقابل FIFO {t_b_4['fifo_hit_ratio']:.1f}%)", "إدراج الأشكال بدقة 300 DPI ومناقشة النتائج في التقرير"),
        7: (f"تنفيذ {ut_total}/{ut_total} اختبارات unittest ناجحة بنسبة 100% + تحضير الشرائح", "المراجعة النهائية للشرائح الـ 16 باللغة الإنجليزية وبنك الأسئلة"),
    }

    att_tbl = doc.add_table(rows=len(TEAM_MEMBERS) + 1, cols=5)
    att_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(att_tbl)
    _set_table_borders(att_tbl, "64748B")
    a_widths = [Cm(0.7), Cm(3.9), Cm(1.9), Cm(6.1), Cm(5.6)]
    a_hdrs = ["#", "اسم الطالب", "الحضور", "ما أنجزه منذ اللقاء السابق", "المطلوب منه حتى اللقاء القادم"]
    for c_i, h in enumerate(a_hdrs):
        att_tbl.rows[0].cells[c_i].width = a_widths[c_i]
        _set_cell_text(
            att_tbl.rows[0].cells[c_i],
            h,
            bold=True,
            size=8.3,
            align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 2) else WD_ALIGN_PARAGRAPH.RIGHT,
            shade=HEADER_SHADE,
            pad=(30, 30, 45, 45),
        )
    for r_i, m in enumerate(TEAM_MEMBERS, start=1):
        done_txt, next_txt = done_next_map[m["order"]]
        vals = [str(m["order"]), m["name"], "☐ حاضر\n☐ غائب", done_txt, next_txt]
        for c_i, val in enumerate(vals):
            att_tbl.rows[r_i].cells[c_i].width = a_widths[c_i]
            _set_cell_text(
                att_tbl.rows[r_i].cells[c_i],
                val,
                bold=False,
                size=7.7,
                align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 2) else WD_ALIGN_PARAGRAPH.RIGHT,
                pad=(14, 14, 40, 40),
            )

    _add_label_para(doc, "2. المشكلات أو العوائق التي تواجه الفريق", space_before=2)
    _add_single_box(
        doc,
        "لا توجد عوائق حالياً؛ تمت معالجة تزامن المقاطعات مع دورة المعالج ومنع تداخل رسم Matplotlib داخل Tkinter بنجاح، ويعمل النظام دون اتصال بالإنترنت.",
        size=8.0,
    )

    _add_label_para(doc, "3. توجيهات مدرس المادة", space_before=2)
    _add_single_box(doc, "", min_height_cm=0.60)

    # Progress status table
    p_sp_pr = doc.add_paragraph()
    p_sp_pr.paragraph_format.space_before = Pt(1)
    p_sp_pr.paragraph_format.space_after = Pt(1)
    prog_tbl = doc.add_table(rows=1, cols=5)
    prog_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(prog_tbl)
    _set_table_borders(prog_tbl, "64748B")
    p_widths = [Cm(4.2), Cm(3.2), Cm(3.2), Cm(3.7), Cm(3.9)]
    p_vals = [
        ("حالة التقدم مقارنة بالخطة", True, HEADER_SHADE),
        ("☐ متقدم", False, None),
        ("☑ ضمن الخطة", True, None),
        ("☐ متأخر بشكل بسيط", False, None),
        ("☐ متأخر بشكل ملحوظ*", False, None),
    ]
    for c_i, (txt, is_b, shd) in enumerate(p_vals):
        prog_tbl.rows[0].cells[c_i].width = p_widths[c_i]
        _set_cell_text(prog_tbl.rows[0].cells[c_i], txt, bold=is_b, size=8.0, align=WD_ALIGN_PARAGRAPH.CENTER if c_i > 0 else WD_ALIGN_PARAGRAPH.RIGHT, shade=shd, pad=(20, 20, 30, 30))

    p_fn = doc.add_paragraph()
    set_paragraph_rtl(p_fn)
    p_fn.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_fn.paragraph_format.space_before = Pt(1)
    p_fn.paragraph_format.space_after = Pt(1)
    add_rtl_run(p_fn, "* عند التأخر الملحوظ في لقاءين متتاليين، تُوثق الحالة في نموذج (6-ب).", italic=True, size=7.6, color=SLATE_MUTED)

    _add_sig_row(doc, ["مدرس المادة: د. مجد محمد الحوامدة", "ممثل الفريق: عمر ابراهيم العتوم", f"التاريخ: {UNIVERSITY_INFO['submission_date_ar']}"], space_before=2)

    doc.save(out_path)
    print("Generated:", out_path)
    return out_path


def _add_eval_page(
    doc: Document,
    *,
    form_code: str,
    title_ar: str,
    subtitle: str,
    criteria: list[tuple[int, str, str, str]],
    raw_total: int,
    final_label: str,
    final_max: int,
    page_break_before: bool = False,
) -> None:
    _add_jerash_pbl_header(doc, form_code, title_ar, subtitle, page_break_before=page_break_before)

    meta_tbl = doc.add_table(rows=3, cols=4)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(meta_tbl)
    _set_table_borders(meta_tbl, "64748B")
    meta_widths = [Cm(3.0), Cm(6.4), Cm(3.1), Cm(5.7)]

    r0 = meta_tbl.rows[0]
    r0.cells[0].width = meta_widths[0]
    _set_cell_text(r0.cells[0], "عنوان المشروع", bold=True, size=8.6, shade=HEADER_SHADE, pad=(40, 40, 60, 60))
    m_cell = r0.cells[1].merge(r0.cells[3])
    m_cell.width = Cm(15.2)
    _set_cell_text(m_cell, COURSE_INFO["project_title_ar"], bold=True, size=8.6, pad=(40, 40, 60, 60))

    meta_rows = [
        ("اسم المادة / الشعبة", f"{UNIVERSITY_INFO['course_short_ar']} ({UNIVERSITY_INFO['course_code']}) — شعبة (2)", "مدرس المادة", UNIVERSITY_INFO["instructor_ar"]),
        ("تاريخ التقييم", "      /      / 2026", "الفصل / العام الجامعي", f"{UNIVERSITY_INFO['semester_ar']} — {UNIVERSITY_INFO['academic_year']}"),
    ]
    for r_i, (k1, v1, k2, v2) in enumerate(meta_rows, start=1):
        row = meta_tbl.rows[r_i]
        for c_i, (txt, is_b, shd) in enumerate([(k1, True, HEADER_SHADE), (v1, False, None), (k2, True, HEADER_SHADE), (v2, False, None)]):
            row.cells[c_i].width = meta_widths[c_i]
            _set_cell_text(row.cells[c_i], txt, bold=is_b, size=8.2, shade=shd, pad=(26, 26, 55, 55))

    # Roster table (7 students)
    ros_tbl = doc.add_table(rows=len(TEAM_MEMBERS) + 1, cols=3)
    ros_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(ros_tbl)
    _set_table_borders(ros_tbl, "64748B")
    r_widths = [Cm(0.9), Cm(11.8), Cm(5.5)]
    for c_i, h in enumerate(["#", "اسم الطالب", "الرقم الجامعي"]):
        ros_tbl.rows[0].cells[c_i].width = r_widths[c_i]
        _set_cell_text(ros_tbl.rows[0].cells[c_i], h, bold=True, size=8.0, align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 2) else WD_ALIGN_PARAGRAPH.RIGHT, shade=HEADER_SHADE, pad=(18, 18, 45, 45))
    for r_i, m in enumerate(TEAM_MEMBERS, start=1):
        for c_i, val in enumerate([str(m["order"]), m["name"], m["student_id"]]):
            ros_tbl.rows[r_i].cells[c_i].width = r_widths[c_i]
            _set_cell_text(ros_tbl.rows[r_i].cells[c_i], val, size=7.8, align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 2) else WD_ALIGN_PARAGRAPH.RIGHT, pad=(12, 12, 45, 45))

    p_gap = doc.add_paragraph()
    p_gap.paragraph_format.space_before = Pt(0)
    p_gap.paragraph_format.space_after = Pt(2)
    p_gap.add_run().font.size = Pt(2)

    # Criteria grading table (cols: #, المعيار, مستوى التميز (5), العلامة, الطلاب (1)..(7))
    num_students = len(TEAM_MEMBERS)
    total_cols = 4 + num_students
    crit_tbl = doc.add_table(rows=len(criteria) + 4, cols=total_cols)
    crit_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_rtl(crit_tbl)
    _set_table_borders(crit_tbl, "64748B")

    stu_w = 0.70
    c_widths = [Cm(0.75), Cm(5.2), Cm(6.09), Cm(1.26)] + [Cm(stu_w) for _ in range(num_students)]

    # Header Rows 0 & 1 (merged vertically for first 4 cols, merged horizontally over students for row 0)
    for c_i in range(total_cols):
        crit_tbl.rows[0].cells[c_i].width = c_widths[c_i]
        crit_tbl.rows[1].cells[c_i].width = c_widths[c_i]

    for c_i, h in enumerate(["#", "المعيار", "مستوى التميز (5)", "العلامة"]):
        mc = crit_tbl.rows[0].cells[c_i].merge(crit_tbl.rows[1].cells[c_i])
        mc.width = c_widths[c_i]
        _set_cell_text(mc, h, bold=True, size=8.0, align=WD_ALIGN_PARAGRAPH.CENTER if c_i in (0, 3) else WD_ALIGN_PARAGRAPH.RIGHT, shade=HEADER_SHADE, pad=(22, 22, 30, 30))

    stu_hdr = crit_tbl.rows[0].cells[4].merge(crit_tbl.rows[0].cells[total_cols - 1])
    _set_cell_text(stu_hdr, "الطلاب (حسب الأرقام 1–7 أعلاه)", bold=True, size=7.9, align=WD_ALIGN_PARAGRAPH.CENTER, shade=HEADER_SHADE, pad=(20, 20, 25, 25))
    for s_i in range(num_students):
        _set_cell_text(crit_tbl.rows[1].cells[4 + s_i], f"({s_i + 1})", bold=True, size=7.8, align=WD_ALIGN_PARAGRAPH.CENTER, shade=HEADER_SHADE, pad=(18, 18, 15, 15))

    # Rubric Criterion rows
    for idx, (num, title_b, title_en, desc_5) in enumerate(criteria):
        r_idx = 2 + idx
        row = crit_tbl.rows[r_idx]
        for c_i in range(total_cols):
            row.cells[c_i].width = c_widths[c_i]
        _set_cell_text(row.cells[0], str(num), bold=True, size=7.7, align=WD_ALIGN_PARAGRAPH.CENTER, pad=(14, 14, 20, 20))
        _set_cell_text(row.cells[1], f"{title_b}\n{title_en}", bold=True, size=7.4, pad=(14, 14, 30, 30))
        _set_cell_text(row.cells[2], desc_5, size=7.5, pad=(14, 14, 30, 30))
        _set_cell_text(row.cells[3], "5 /", bold=True, size=7.7, align=WD_ALIGN_PARAGRAPH.CENTER, pad=(14, 14, 12, 12))
        for s_i in range(num_students):
            _set_cell_text(row.cells[4 + s_i], "", size=7.6, align=WD_ALIGN_PARAGRAPH.CENTER, pad=(14, 14, 10, 10))

    # Summary rows: Raw Total and Converted Mark
    raw_row_idx = 2 + len(criteria)
    fin_row_idx = raw_row_idx + 1
    for r_i, lbl, denom in [
        (raw_row_idx, f"المجموع الخام (من {raw_total})", f"{raw_total} /"),
        (fin_row_idx, final_label, f"{final_max} /"),
    ]:
        row = crit_tbl.rows[r_i]
        m_lbl = row.cells[0].merge(row.cells[2])
        m_lbl.width = Cm(0.75 + 5.2 + 6.09)
        _set_cell_text(m_lbl, lbl, bold=True, size=7.8, shade="F1F5F9", pad=(16, 16, 35, 35))
        row.cells[3].width = c_widths[3]
        _set_cell_text(row.cells[3], denom, bold=True, size=7.8, align=WD_ALIGN_PARAGRAPH.CENTER, shade="F1F5F9", pad=(16, 16, 12, 12))
        for s_i in range(num_students):
            row.cells[4 + s_i].width = c_widths[4 + s_i]
            _set_cell_text(row.cells[4 + s_i], "", size=7.7, align=WD_ALIGN_PARAGRAPH.CENTER, shade="F1F5F9", pad=(16, 16, 10, 10))

    p_rub = doc.add_paragraph()
    set_paragraph_rtl(p_rub)
    p_rub.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_rub.paragraph_format.space_before = Pt(1)
    p_rub.paragraph_format.space_after = Pt(1)
    add_rtl_run(
        p_rub,
        "يُقيَّم كل معيار من 1 إلى 5 حسب مستويات الأداء الموضحة في الـ Rubric المعتمد (5 ممتاز، 4 جيد جداً، 3 جيد، 2 ضعيف، 1 غير مُنجز).",
        italic=True,
        size=7.4,
        color=SLATE_MUTED,
    )

    _add_label_para(doc, "ملاحظات", size=8.0, space_before=1)
    _add_single_box(doc, "", min_height_cm=0.50)
    _add_sig_row(doc, ["مدرس المادة: د. مجد محمد الحوامدة", "التوقيع: ........................", "التاريخ:      /      / 2026"], space_before=2)


def build_forms_3b_4b() -> Path:
    """Generate official blank grading forms نموذج (3-ب) & نموذج (4-ب) for instructor use."""
    out_dir = PROJECT_ROOT / "01_Presentation_and_Submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "نماذج_التقييم_الرسمية_3ب_و_4ب_للمدرس.docx"

    doc = _new_pbl_doc()
    m2_criteria = [
        (1, "وظائف الكود", "Code Functionality", "يعمل الكود بشكل كامل ودون أخطاء."),
        (2, "التكامل", "Integration", "تكامل سلس بين جميع مكونات النظام."),
        (3, "تغطية الاختبار", "Testing Coverage", "اختبار شامل يغطي 90% فأكثر من الحالات."),
        (4, "الصحة التقنية", "Technical Correctness", "صحة تقنية عالية والتزام بجميع المعايير."),
        (5, "العرض الحي أو التسجيل التوضيحي", "Live Demo", "عرض واضح وتفاعلي ومستجيب بالكامل."),
        (6, "جلسة الأسئلة والأجوبة", "Q&A", "إجابات متميزة تعكس تمكّناً وخبرة."),
    ]
    _add_eval_page(
        doc,
        form_code="نموذج (3-ب)",
        title_ar="تقييم المرحلة الثانية M2: التنفيذ والاختبار",
        subtitle="Implementation and Testing – 20 علامة",
        criteria=m2_criteria,
        raw_total=30,
        final_label="العلامة المعتمدة (من 20) = المجموع الخام × 2/3",
        final_max=20,
    )

    m3_criteria = [
        (1, "جودة التقرير النهائي", "Final Report Quality", "تقرير منظم وواضح يغطي المشروع بشكل شامل."),
        (2, "مناقشة النتائج", "Discussion of Findings", "تحليل معمق للنتائج واستخلاص دلالاتها."),
        (3, "التأمل الذاتي", "Reflection", "تحليل ذاتي عميق وتوضيح جيد لمخرجات التعلم."),
        (4, "التواصل", "Communication", "وضوح استثنائي في الطرح وأسلوب التواصل."),
        (5, "العرض النهائي والدفاع", "Final Presentation and Defense", "عرض جذاب وأداء واثق في الدفاع عن المشروع."),
    ]
    _add_eval_page(
        doc,
        form_code="نموذج (4-ب)",
        title_ar="تقييم المرحلة الثالثة M3: التوثيق والنتائج",
        subtitle="Documentation and Results – 10 علامات",
        criteria=m3_criteria,
        raw_total=25,
        final_label="العلامة المعتمدة (من 10) = المجموع الخام × 0.4",
        final_max=10,
        page_break_before=True,
    )

    doc.save(out_path)
    print("Generated:", out_path)
    return out_path


def main() -> None:
    summary = load_benchmark_summary()
    build_form_1b()
    build_form_2b(summary)
    build_forms_3b_4b()


if __name__ == "__main__":
    main()
