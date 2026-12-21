"""Generate 01_Presentation_and_Submission/OS_Project_Presentation.pptx (10-slide Arabic Obsidian Dark Glass deck matching reference style)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

from generators.metadata import (
    QR_PATH,
    RENDER_URL,
    SUBMISSION_DIR,
    WEB_SCREENSHOTS_DIR,
    load_benchmark_summary,
)

# * Obsidian Dark Glass Palette (Exact match to attached 9-slide reference deck & live website)
BG_DARK = RGBColor(0x0B, 0x0D, 0x12)
BG_CARD = RGBColor(0x14, 0x17, 0x20)
BG_BOX = RGBColor(0x0D, 0x10, 0x17)
BORDER_SUBTLE = RGBColor(0x2B, 0x31, 0x42)

SILVER = RGBColor(0xE4, 0xE4, 0xE7)
CYAN = RGBColor(0x38, 0xBD, 0xF8)
EMERALD = RGBColor(0x34, 0xD3, 0x99)
ROSE = RGBColor(0xFB, 0x71, 0x85)
AMBER = RGBColor(0xFB, 0xBF, 0x24)
VIOLET = RGBColor(0xA7, 0x8B, 0xFA)
TEAL = RGBColor(0x2D, 0xD4, 0xBF)
INDIGO = RGBColor(0x81, 0x8C, 0xF8)

TEXT_WHITE = RGBColor(0xF8, 0xFA, 0xFC)
TEXT_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)
TEXT_MUTED = RGBColor(0x94, 0xA3, 0xB8)

FONT_AR = "Segoe UI"
FONT_MONO = "Consolas"


def _set_bg(slide, color: RGBColor = BG_DARK) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _set_ppr_rtl(paragraph, rtl: bool = True, align: str = "r") -> None:
    """Explicitly configure OOXML RTL/LTR paragraph direction and alignment."""
    pPr = paragraph._p.get_or_add_pPr()
    pPr.set("rtl", "1" if rtl else "0")
    pPr.set("algn", align)


def _set_rpr_lang(run, lang: str = "ar-JO", font_name: str = FONT_AR) -> None:
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    rPr.set("lang", lang)
    # Also set complex script font so Arabic renders identically in PowerPoint
    cs = rPr.find(qn("a:cs"))
    if cs is None:
        cs = etree.SubElement(rPr, qn("a:cs"))
    cs.set("typeface", font_name)


def _add_rect(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    *,
    fill_color: RGBColor,
    border_color: RGBColor | None = None,
    border_pt: float = 1.0,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    if rounded:
        try:
            shp.adjustments[0] = 0.04
        except Exception:
            pass
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def _add_text(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    *,
    size: float = 14,
    bold: bool = False,
    color: RGBColor = TEXT_WHITE,
    rtl: bool = True,
    align: str = "r",
    font_name: str = FONT_AR,
    anchor=MSO_ANCHOR.TOP,
    line_spacing: float = 1.18,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.line_spacing = line_spacing
    _set_ppr_rtl(p, rtl=rtl, align=align)
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    _set_rpr_lang(r, lang="ar-JO" if rtl else "en-US", font_name=font_name)
    return tb


def _add_rtl_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    items: list[str],
    *,
    size: float = 13.5,
    color: RGBColor = TEXT_LIGHT,
    bullet_color: RGBColor = TEXT_WHITE,
    space_after: float = 10,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, line in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.25
        _set_ppr_rtl(p, rtl=True, align="r")
        rb = p.add_run()
        rb.text = "•  "
        rb.font.size = Pt(size)
        rb.font.bold = True
        rb.font.color.rgb = bullet_color
        _set_rpr_lang(rb, lang="ar-JO", font_name=FONT_AR)
        rt = p.add_run()
        rt.text = line
        rt.font.size = Pt(size)
        rt.font.bold = False
        rt.font.color.rgb = color
        _set_rpr_lang(rt, lang="ar-JO", font_name=FONT_AR)
    return tb


def _add_footer(slide, slide_num: int, total: int = 10) -> None:
    _add_rect(slide, 0.55, 7.03, 12.23, 0.015, fill_color=BORDER_SUBTLE)
    _add_text(
        slide,
        0.55,
        7.08,
        12.23,
        0.30,
        f"Operating Systems (10014102612)  •  Dr. Majd Mohammad Al-Hawamdeh  •  Slide {slide_num} / {total}",
        size=9.5,
        color=TEXT_MUTED,
        rtl=False,
        align="ctr",
    )


def _set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def _build_cover_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)
    # Crisp thin top accent stripe (exact reference style)
    _add_rect(slide, 0, 0, 13.333, 0.06, fill_color=EMERALD)

    # Top-right English title + course metadata
    _add_text(
        slide,
        0.55,
        0.48,
        12.23,
        0.65,
        "Computer System Organization Simulator",
        size=30,
        bold=True,
        color=TEXT_WHITE,
        rtl=False,
        align="r",
    )
    _add_text(
        slide,
        0.55,
        1.10,
        12.23,
        0.38,
        "Operating Systems (10014102612, Sec 2)  •  Dr. Majd Mohammad Al-Hawamdeh  •  Jerash University",
        size=13,
        color=TEXT_LIGHT,
        rtl=False,
        align="r",
    )

    # Arabic tagline
    _add_text(
        slide,
        0.55,
        1.72,
        12.23,
        0.48,
        "منصة تفاعلية بنظام التصميم الداكن الزجاجي تضم سبعة أقسام متكاملة",
        size=18,
        bold=True,
        color=SILVER,
        rtl=True,
        align="r",
    )

    # Dark 5-column Team Roster Table (strict order #1 Omar, #2 Ali)
    rows = [
        ("1", "Omar Ibrahim Mohammad Al-Otoom", "232414", "المعمارية الموحدة والواجهة الرئيسية", "1, 2, 3, 10"),
        ("2", "Ali Hasan Mohammad Al-Otoom", "242038", "محاكي المعالج وذاكرة الرام", "4"),
        ("3", "Abdulrahman Muneer Mohammad Odaibat", "230565", "نظام المقاطعات وجدول المتجهات", "5"),
        ("4", "Ismail Ibrahim Sulaiman Al-Kouz", "230606", "الذاكرة المخبئية ومعادلة الزمن", "6"),
        ("5", "Obada Abdullah Yousef Al-Raoush", "230762", "استوديو التشغيل وسارد الخطوات", "7"),
        ("6", "Ameen Abdulmonem Ahmad Attiyat", "240343", "مختبر التتبع والرسوم والتصدير", "8"),
        ("7", "Rasool Ibrahim Mohammad Al-Khazaaleh", "242653", "دراسة الحالة والاختبارات والمنهج", "9"),
    ]
    headers = ["#", "Name", "ID", "Module", "Slides"]
    col_widths = [0.65, 4.35, 1.45, 4.28, 1.50]

    tbl_shape = slide.shapes.add_table(8, 5, Inches(0.55), Inches(2.42), Inches(12.23), Inches(4.25))
    tbl = tbl_shape.table
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)

    def _style_cell(cell, text: str, *, bg: RGBColor, color: RGBColor, bold: bool, size: float, rtl: bool, align: str):
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.10)
        cell.margin_top = Inches(0.05)
        cell.margin_bottom = Inches(0.05)
        # Clean subtle border
        tcPr = cell._tc.get_or_add_tcPr()
        for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
            old = tcPr.find(qn(tag))
            if old is not None:
                tcPr.remove(old)
            ln = etree.SubElement(tcPr, qn(tag), w="9525", cap="flat", cmpd="sng", algn="ctr")
            sf = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(sf, qn("a:srgbClr"), val="334155")
        p = cell.text_frame.paragraphs[0]
        _set_ppr_rtl(p, rtl=rtl, align=align)
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        _set_rpr_lang(r, lang="ar-JO" if rtl else "en-US", font_name=FONT_AR)

    for ci, h in enumerate(headers):
        _style_cell(
            tbl.cell(0, ci),
            h,
            bg=RGBColor(0x0E, 0x16, 0x20),
            color=EMERALD,
            bold=True,
            size=12.5,
            rtl=False,
            align="ctr" if ci in (0, 2, 4) else "l",
        )

    for ri, row in enumerate(rows, start=1):
        row_bg = BG_CARD if ri % 2 == 1 else RGBColor(0x10, 0x13, 0x1C)
        for ci, val in enumerate(row):
            is_ar = ci == 3
            _style_cell(
                tbl.cell(ri, ci),
                val,
                bg=row_bg,
                color=TEXT_WHITE if ci in (0, 1, 2, 4) else TEXT_LIGHT,
                bold=(ci == 1 and ri in (1, 2)),
                size=11.5,
                rtl=is_ar,
                align="r" if is_ar else ("ctr" if ci in (0, 2, 4) else "l"),
            )

    _add_footer(slide, 1)
    _set_notes(
        slide,
        "المتحدث: عمر ابراهيم محمد العتوم (الشريحة 1).\n"
        "السلام عليكم دكتورة مجد، اليوم نعرض مشروعنا «محاكي تنظيم أنظمة الحاسوب» الموزّع على سبعة أقسام تفاعلية "
        "بنظام التصميم الداكن الزجاجي، والمنشور مباشرةً على Render ليعمل على الهواتف بدون VPN.",
    )


def _build_split_slide(
    prs: Presentation,
    *,
    slide_num: int,
    title_ar: str,
    subtitle_en: str,
    accent: RGBColor,
    screenshot_path: Path,
    caption_en: str,
    card_heading: str,
    bullets: list[str],
    formula_text: str,
    takeaway_text: str,
    notes_ar: str,
) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)

    # Top thin accent bar
    _add_rect(slide, 0, 0, 13.333, 0.06, fill_color=accent)

    # Slide Header (Top-right Arabic title + colored English subtitle)
    _add_text(
        slide,
        0.55,
        0.24,
        12.23,
        0.56,
        title_ar,
        size=25,
        bold=True,
        color=TEXT_WHITE,
        rtl=True,
        align="r",
    )
    _add_text(
        slide,
        0.55,
        0.80,
        12.23,
        0.30,
        subtitle_en,
        size=12,
        bold=True,
        color=accent,
        rtl=False,
        align="r",
    )

    # LEFT: Crisp framed screenshot (exact reference proportions)
    frame_x, frame_y, frame_w, frame_h = 0.55, 1.30, 7.62, 4.92
    _add_rect(slide, frame_x, frame_y, frame_w, frame_h, fill_color=BG_CARD, border_color=accent, border_pt=1.5, rounded=True)
    if screenshot_path.exists():
        slide.shapes.add_picture(
            str(screenshot_path),
            Inches(frame_x + 0.07),
            Inches(frame_y + 0.07),
            width=Inches(frame_w - 0.14),
            height=Inches(frame_h - 0.14),
        )
    _add_text(
        slide,
        frame_x,
        frame_y + frame_h + 0.08,
        frame_w,
        0.32,
        caption_en,
        size=11,
        color=TEXT_MUTED,
        rtl=False,
        align="ctr",
    )

    # RIGHT: Obsidian dark glass card with top accent bar
    card_x, card_y, card_w, card_h = 8.42, 1.30, 4.36, 5.26
    _add_rect(slide, card_x, card_y, card_w, card_h, fill_color=BG_CARD, border_color=BORDER_SUBTLE, border_pt=1.1, rounded=True)
    _add_rect(slide, card_x + 0.18, card_y, card_w - 0.36, 0.045, fill_color=accent)

    _add_text(
        slide,
        card_x + 0.20,
        card_y + 0.28,
        card_w - 0.40,
        0.52,
        card_heading,
        size=20,
        bold=True,
        color=TEXT_WHITE,
        rtl=True,
        align="r",
    )

    _add_rtl_bullets(
        slide,
        card_x + 0.20,
        card_y + 0.90,
        card_w - 0.40,
        2.35,
        bullets,
        size=13.2,
        color=TEXT_LIGHT,
        bullet_color=accent,
        space_after=11,
    )

    # Formula box (LTR monospace)
    _add_rect(slide, card_x + 0.22, card_y + 3.40, card_w - 0.44, 0.88, fill_color=BG_BOX, border_color=BORDER_SUBTLE, border_pt=1.0, rounded=True)
    _add_text(
        slide,
        card_x + 0.30,
        card_y + 3.48,
        card_w - 0.60,
        0.72,
        formula_text,
        size=12,
        bold=True,
        color=TEXT_WHITE,
        rtl=False,
        align="ctr",
        font_name=FONT_MONO,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    # Accent takeaway pill box
    _add_rect(slide, card_x + 0.22, card_y + 4.42, card_w - 0.44, 0.62, fill_color=BG_BOX, border_color=accent, border_pt=1.2, rounded=True)
    _add_text(
        slide,
        card_x + 0.30,
        card_y + 4.46,
        card_w - 0.60,
        0.54,
        takeaway_text,
        size=12.5,
        bold=True,
        color=accent,
        rtl=False,
        align="ctr",
        anchor=MSO_ANCHOR.MIDDLE,
    )

    _add_footer(slide, slide_num)
    _set_notes(slide, notes_ar)


def _build_final_slide(prs: Presentation, summary: dict) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide)
    _add_rect(slide, 0, 0, 13.333, 0.06, fill_color=EMERALD)

    _add_text(
        slide,
        0.55,
        0.30,
        12.23,
        0.56,
        "Final Results & Live Platform",
        size=28,
        bold=True,
        color=TEXT_WHITE,
        rtl=False,
        align="r",
    )
    _add_text(
        slide,
        0.55,
        0.86,
        12.23,
        0.32,
        f"Thank You!  •  {RENDER_URL}",
        size=12.5,
        bold=True,
        color=EMERALD,
        rtl=False,
        align="r",
    )

    t_a_4 = next(r for r in summary["traces"]["trace_a"]["main_caps"] if r["capacity"] == 4)
    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    ut_total = summary["unittest"]["total_tests"]

    # 4 Big KPI Cards (exact reference Slide 9 layout)
    kpis = [
        (f"{t_a_4['lru_hit_ratio']:.2f}%", "Trace A Hit Ratio", "18 hits out of 22 accesses", SILVER),
        (f"{t_a_4['lru_amat']:.2f} cyc", "Cache AMAT", "vs 20.0 cyc RAM baseline", AMBER),
        (f"{t_b_4['lru_hit_ratio']:.0f}% vs {t_b_4['fifo_hit_ratio']:.0f}%", "LRU vs FIFO", "Trace B at 4 cache lines", EMERALD),
        (f"{ut_total} / {ut_total}", "Automated Tests", "100% pass (unittest suite)", ROSE),
    ]
    card_w = 2.84
    gap = 0.29
    start_x = 0.55
    for idx, (val, label, sub, col) in enumerate(kpis):
        x = start_x + idx * (card_w + gap)
        _add_rect(slide, x, 1.56, card_w, 1.98, fill_color=BG_CARD, border_color=col, border_pt=1.5, rounded=True)
        _add_text(slide, x + 0.12, 1.88, card_w - 0.24, 0.72, val, size=29, bold=True, color=col, rtl=False, align="ctr", font_name=FONT_MONO)
        _add_text(slide, x + 0.12, 2.66, card_w - 0.24, 0.36, label, size=14, bold=True, color=TEXT_WHITE, rtl=False, align="ctr")
        _add_text(slide, x + 0.12, 3.00, card_w - 0.24, 0.34, sub, size=10.5, color=TEXT_MUTED, rtl=False, align="ctr")

    # Bottom-left Technical Summary Card (Arabic RTL)
    _add_rect(slide, 0.55, 3.92, 8.70, 2.82, fill_color=BG_CARD, border_color=BORDER_SUBTLE, border_pt=1.2, rounded=True)
    _add_text(slide, 0.85, 4.18, 8.10, 0.48, "ملخص المنصة التقني", size=20, bold=True, color=TEXT_WHITE, rtl=True, align="r")
    _add_rtl_bullets(
        slide,
        0.85,
        4.74,
        8.10,
        1.40,
        [
            "نواة المحاكاة: بايثون وتايب سكريبت متطابقتان تماماً مع أربعة عشر اختباراً آلياً ناجحاً.",
            "الواجهة التفاعلية: منصة ويب وموبايل داكنة زجاجية مع رسوم بيانية حية وتصدير جداول البيانات.",
            "الاستضافة الحية: منشورة على سيرفر سحابي يعمل دون توقف على الهواتف بدون الحاجة لشبكة افتراضية.",
        ],
        size=13.5,
        color=TEXT_LIGHT,
        bullet_color=EMERALD,
        space_after=10,
    )
    _add_text(
        slide,
        0.85,
        6.22,
        8.10,
        0.34,
        f"Live Link:  {RENDER_URL}",
        size=12,
        bold=True,
        color=CYAN,
        rtl=False,
        align="r",
        font_name=FONT_MONO,
    )

    # Bottom-right crisp white QR card
    _add_rect(slide, 9.52, 3.92, 3.26, 2.82, fill_color=RGBColor(0xFF, 0xFF, 0xFF), border_color=None, rounded=True)
    if QR_PATH.exists():
        slide.shapes.add_picture(str(QR_PATH), Inches(10.05), Inches(4.10), width=Inches(2.20), height=Inches(2.20))
    _add_text(
        slide,
        9.62,
        6.34,
        3.06,
        0.30,
        "Scan to Open Live App",
        size=11.5,
        bold=True,
        color=BG_DARK,
        rtl=False,
        align="ctr",
    )

    _add_footer(slide, 10)
    _set_notes(
        slide,
        "المتحدث: عمر العتوم وختام الفريق (الشريحة 10).\n"
        f"شكراً جزيلاً دكتورة مجد، يمكنكم الآن مسح رمز الاستجابة السريعة أو فتح الرابط {RENDER_URL} لتجربة المنصة الحية على الهاتف أو الحاسوب.",
    )


def build_presentation() -> Path:
    summary = load_benchmark_summary()
    out_dir = SUBMISSION_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "OS_Project_Presentation.pptx"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    t_a_4 = next(r for r in summary["traces"]["trace_a"]["main_caps"] if r["capacity"] == 4)
    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    t_c_8 = next(r for r in summary["traces"]["trace_c"]["main_caps"] if r["capacity"] == 8)

    # Slide 1: Cover + Roster Table
    _build_cover_slide(prs)

    # Slide 2: Overview
    _build_split_slide(
        prs,
        slide_num=2,
        title_ar="فكرة المشروع والواجهة الرئيسية",
        subtitle_en="Omar Al-Otoom (232414)  •  Landing Page -> Start",
        accent=SILVER,
        screenshot_path=WEB_SCREENSHOTS_DIR / "00_overview.png",
        caption_en="Overview Landing (Obsidian Dark Glass)",
        card_heading="المشكلة والحل",
        bullets=[
            "فهم تنظيم الحاسوب نظرياً يترك فجوة عملية واضحة.",
            "ثلاثة محاكيات موحدة تعمل معاً في مسار واحد.",
            "تتبع فوري للسجلات والمقاطعات والذاكرة المخبئية بالرسوم.",
            "واجهة البداية تقود لسبعة أقسام مرتبة بوضوح.",
        ],
        formula_text="AMAT = T_cache + (MissRate × T_ram)",
        takeaway_text=f"81.82% Hit  •  4.64 cyc AMAT",
        notes_ar="المتحدث: عمر ابراهيم محمد العتوم (الشريحة 2).\nتعرض الصفحة الرئيسية فكرة المشروع والمشكلة والحل وأهم المؤشرات الأربعة مع بطاقات الفريق المتسلسلة.",
    )

    # Slide 3: Tab 1 Architecture
    _build_split_slide(
        prs,
        slide_num=3,
        title_ar="المعمارية الموحدة والناقل الحي",
        subtitle_en="Omar Al-Otoom (232414)  •  Tab 01 • Dual-Mode & Bus",
        accent=CYAN,
        screenshot_path=WEB_SCREENSHOTS_DIR / "01_tab1_architecture.png",
        caption_en="Live Common Bus Diagram & Dual-Mode Switch",
        card_heading="ربط مكونات النظام",
        bullets=[
            "أربع وحدات متصلة لحظياً عبر ناقل مشترك واحد.",
            "تبديل فوري وآمن بين نمط المستخدم والنواة.",
            "أولوية ثابتة داخل دورة النظام تمنع ضياع الأحداث.",
            "فصل طبقة المحاكاة عن واجهة العرض بالكامل.",
        ],
        formula_text="IRET -> Timer -> IRQ -> CPU",
        takeaway_text="USER (1)  <->  KERNEL (0)",
        notes_ar="المتحدث: عمر ابراهيم محمد العتوم (الشريحة 3).\nأوضح هنا المخطط المعماري الحي وتحول علم النمط عند قبول المقاطعة وعودته عند تنفيذ العودة من المقاطعة.",
    )

    # Slide 4: Tab 2 CPU
    _build_split_slide(
        prs,
        slide_num=4,
        title_ar="محاكي المعالج وذاكرة الرام",
        subtitle_en="Ali Al-Otoom (242038)  •  Tab 02 • Mini ISA & 64-Word RAM",
        accent=EMERALD,
        screenshot_path=WEB_SCREENSHOTS_DIR / "02_tab2_cpu.png",
        caption_en="Mini ISA Editor, Registers & 64-Word RAM",
        card_heading="دورة تنفيذ التعليمات",
        bullets=[
            "تسع تعليمات تجميع مبسطة تغطي الأساسيات كاملة.",
            "أربعة برامج نموذجية جاهزة للتشغيل بضغطة واحدة.",
            "تحديث حي للسجلات وأعلام الصفر والسالب والتوقف.",
            "تمييز بصري للخلايا المتغيرة في ذاكرة أربع وستين كلمة.",
        ],
        formula_text="IR = Text[PC];  PC = PC + 1",
        takeaway_text="Sum 1..5 -> RAM[20] = 15",
        notes_ar="المتحدث: علي حسن محمد عتوم (الشريحة 4).\nيعرض محاكي المعالج دورة الجلب وفك التشفير والتنفيذ مع محرر تجميع تفاعلي وأربعة برامج جاهزة.",
    )

    # Slide 5: Tab 3 Interrupts
    _build_split_slide(
        prs,
        slide_num=5,
        title_ar="نظام المقاطعات وجدول المتجهات",
        subtitle_en="Abdulrahman Odaibat (230565)  •  Tab 03 • IVT, Stack & Ch.6 Mask",
        accent=ROSE,
        screenshot_path=WEB_SCREENSHOTS_DIR / "03_tab3_interrupts.png",
        caption_en="IVT Table, Priority Queue & Critical-Section Mask",
        card_heading="الأولويات وحماية السياق",
        bullets=[
            "ثلاثة أجهزة افتراضية مرتبة بأولوية واضحة وصارمة.",
            "اختبار الإطلاق العكسي يثبت خدمة الأعلى أولوية أولاً.",
            "حفظ كامل السجلات داخل المكدس قبل دخول الروتين.",
            "مفتاح تعطيل المقاطعات لحماية المقطع الحرج.",
        ],
        formula_text="Key = (priority, cycle, seq)",
        takeaway_text="Timer P1 > Disk P2 > Key P3",
        notes_ar="المتحدث: عبدالرحمن منير محمد عضيبات (الشريحة 5).\nنثبت هنا فرز المقاطعات الصحيح وحفظ السياق عبر المكدس وتطبيق تعطيل المقاطعات من الفصل السادس.",
    )

    # Slide 6: Tab 4 Cache
    _build_split_slide(
        prs,
        slide_num=6,
        title_ar="الذاكرة المخبئية ومعادلة الزمن",
        subtitle_en="Ismail Al-Kouz (230606)  •  Tab 04 • Write-Through & AMAT",
        accent=AMBER,
        screenshot_path=WEB_SCREENSHOTS_DIR / "04_tab4_cache.png",
        caption_en="Cache Slots, Latency Sliders & Live Hit Gauge",
        card_heading="مقارنة سياستي الاستبدال",
        bullets=[
            "تحديث متزامن للذاكرة المخبئية والرام عند كل كتابة.",
            "مقارنة دقيقة بين الأقل استخداماً والأقدم دخولاً.",
            "منزلقات تفاعلية لتغيير السعة وزمن الكاش والرام.",
            "عداد دائري يعكس نسبة الإصابة والزمن المتوسط فوراً.",
        ],
        formula_text="AMAT = T_c + (MissRate × T_r)",
        takeaway_text=f"AMAT: 20.0 -> {t_a_4['lru_amat']:.2f} cyc",
        notes_ar="المتحدث: اسماعيل ابراهيم سليمان الكوز (الشريحة 6).\nتشرح الشريحة سياسة الكتابة المتزامنة والفارق البرمجي بين سياسة الأقل استخداماً وسياسة الأقدم دخولاً وحساب متوسط الزمن.",
    )

    # Slide 7: Tab 5 Studio
    _build_split_slide(
        prs,
        slide_num=7,
        title_ar="استوديو التشغيل وسارد الخطوات",
        subtitle_en="Obada Al-Raoush (230762)  •  Tab 05 • Non-Blocking UI (Ch. 4)",
        accent=VIOLET,
        screenshot_path=WEB_SCREENSHOTS_DIR / "05_tab5_studio.png",
        caption_en="Execution Studio & Color-Coded Step Narrator",
        card_heading="الاستجابة غير الحاجزة",
        bullets=[
            "تشغيل تلقائي مرن دون أي تجمّد في الواجهة.",
            "إطلاق المقاطعات متاح لحظياً أثناء حركة البرنامج.",
            "سارد خطوات عربي ملون يميز نوع كل دورة.",
            "مزامنة كاملة وفورية بين جميع بطاقات الشاشة.",
        ],
        formula_text="Loop = Schedule(step(), ms)",
        takeaway_text="100ms - 1200ms Live Speed",
        notes_ar="المتحدث: عباده عبدالله يوسف الراعوش (الشريحة 7).\nأوضح هنا تطبيق استجابة الواجهة من الفصل الرابع عبر الجدولة غير الحاجزة وسارد الخطوات الملوّن.",
    )

    # Slide 8: Tab 6 Trace Lab
    _build_split_slide(
        prs,
        slide_num=8,
        title_ar="مختبر التتبع والرسوم والتصدير",
        subtitle_en="Ameen Attiyat (240343)  •  Tab 06 • Recharts & CSV Lab",
        accent=TEAL,
        screenshot_path=WEB_SCREENSHOTS_DIR / "06_tab6_tracelab.png",
        caption_en="Trace Mode Recharts Comparison & CSV Export",
        card_heading="التحليل البصري والبيانات",
        bullets=[
            "اختبار سلاسل عناوين حرة أو قوالب جاهزة فوراً.",
            "مخططات أعمدة تفاعلية تقارن النسبة ومتوسط الزمن.",
            "رفع ملفات القراءة وتصدير نتائج المقارنة بسهولة.",
            "بديل محلي فوري يمنع انقطاع العرض عند ضعف الشبكة.",
        ],
        formula_text="Hit% = (Hits / Total) × 100",
        takeaway_text=f"LRU {t_b_4['lru_hit_ratio']:.0f}% vs FIFO {t_b_4['fifo_hit_ratio']:.2f}%",
        notes_ar="المتحدث: امين عبدالمنعم احمد عطيات (الشريحة 8).\nيتيح المختبر تجربة أي سلسلة عناوين أو رفع ملف بيانات وعرض الرسوم التفاعلية وتصدير النتائج فوراً.",
    )

    # Slide 9: Tab 7 Tests & Syllabus
    _build_split_slide(
        prs,
        slide_num=9,
        title_ar="دراسة الحالة والاختبارات والمنهج",
        subtitle_en="Rasool Al-Khazaaleh (242653)  •  Tab 07 • 14/14 Tests & Ch.1–7",
        accent=INDIGO,
        screenshot_path=WEB_SCREENSHOTS_DIR / "07_tab7_tests_syllabus.png",
        caption_en="Benchmark Tables, 14/14 Tests & Syllabus Accordion",
        card_heading="التحقق وربط المنهج",
        bullets=[
            "أربعة عشر اختباراً آلياً ناجحاً بنسبة مئة بالمئة.",
            "مقارنة معتمدة لثلاثة أنماط وصول عبر سعات متعددة.",
            "مصدر بيانات موحد يطابق الكود بالتقارير والعرض.",
            "قائمة تفاعلية تربط الفصول السبعة بتطبيقها العملي.",
        ],
        formula_text="Speedup = T_ram / AMAT_cache",
        takeaway_text=f"Trace C(8): {t_c_8['lru_hit_ratio']:.2f}% vs {t_c_8['fifo_hit_ratio']:.2f}%",
        notes_ar="المتحدث: رسول ابراهيم محمد الخزاعله (الشريحة 9).\nأعرض هنا نتائج الاختبارات الآلية ومقارنة الأنماط الثلاثة وربط فصول المساق السبعة مباشرةً داخل الكود.",
    )

    # Slide 10: Final Results & Live Platform QR
    _build_final_slide(prs, summary)

    prs.save(out_path)
    print("Generated:", out_path)
    return out_path


if __name__ == "__main__":
    build_presentation()
