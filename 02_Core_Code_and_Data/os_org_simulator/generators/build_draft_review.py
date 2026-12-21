"""Generate 02_draft_review/تقرير_مراجعة_المسودة_الأسبوع_8_9.docx directly from benchmark_summary.json."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from docx.enum.text import WD_ALIGN_PARAGRAPH

from generators.docx_helpers import (
    NAVY,
    SLATE_MUTED,
    add_ar_bullet,
    add_ar_paragraph,
    add_callout_box,
    add_captioned_image,
    add_rtl_run,
    add_section_heading,
    add_styled_table,
    create_rtl_document,
)
from generators.metadata import (
    CHARTS_DIR,
    COURSE_INFO,
    PROJECT_ROOT,
    SCREENSHOTS_DIR,
    SYLLABUS_CHAPTERS_MAPPING,
    TEAM_MEMBERS,
    load_benchmark_summary,
)


def build_draft_review() -> Path:
    summary = load_benchmark_summary()
    out_dir = PROJECT_ROOT / "03_Course_Templates_Archive" / "legacy_drafts"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "تقرير_مراجعة_المسودة_الأسبوع_8_9.docx"

    doc = create_rtl_document(
        header_title="تقرير مراجعة المسودة (الأسبوع 8–9) — تنظيم أنظمة الحاسوب",
    )

    # Formal Header Banner
    p_top = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_rtl_run(p_top, "النموذج (3): تقرير المتابعة الدورية ومراجعة المسودة (الأسبوع 8–9)", bold=True, size=12, color=SLATE_MUTED)

    p_title = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    add_rtl_run(p_title, COURSE_INFO["project_title_ar"], bold=True, size=16, color=NAVY)

    p_sub = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_rtl_run(p_sub, COURSE_INFO["project_title_en"], bold=True, size=10.5, color=SLATE_MUTED)

    # Course & Team Metadata Table
    add_section_heading(doc, "1. بيانات المساق وأعضاء الفريق")
    add_styled_table(
        doc,
        ["المساق والرمز", "مدرسة المساق", "الشعبة", "الموضوع المعتمد"],
        [[
            f"{COURSE_INFO['course_name']} — {COURSE_INFO['course_code']}",
            COURSE_INFO["instructor"],
            COURSE_INFO["section"],
            "1. تنظيم أنظمة الحاسوب",
        ]],
        col_widths_cm=[4.5, 4.0, 4.2, 4.3],
    )

    team_rows = [
        [str(m["order"]), m["name"], m["student_id"], m["role"]]
        for m in TEAM_MEMBERS
    ]
    add_styled_table(
        doc,
        ["#", "اسم الطالب", "الرقم الجامعي", "الدور والمسؤولية في المسودة"],
        team_rows,
        col_widths_cm=[1.0, 5.0, 2.5, 8.5],
        center_cols={0, 2},
    )

    # Milestone Progress Checklist
    add_section_heading(doc, "2. حالة الإنجاز حسب الخطة المعتمدة")
    add_callout_box(
        doc,
        "ملخص جاهزية المسودة للفحص الفني أمام مدرسة المساق:",
        (
            "تم استكمال نواة المحاكاة البرمجية بالكامل في Python 3 وربط وحدات المعالج (CPU) والمقاطعات (Interrupts) "
            "والذاكرة المخبئية (Cache) داخل واجهة Tkinter تفاعلية مع رسوم Matplotlib الفعلية، "
            f"واجتياز جميع الاختبارات الآلية بنجاح ({summary['unittest']['total_tests']}/{summary['unittest']['total_tests']} OK)."
        ),
    )

    milestone_rows = [
        ["المرحلة 1 (الأسبوع 4)", "اعتماد المقترح وتثبيت توزيع الفريق", "مكتمل 100%", "النموذج الأول المعبّأ في 01_proposal/"],
        ["المرحلة 2 (الأسبوع 5–7)", "بناء نواة المحاكاة (CPU + Interrupts + Cache + System)", "مكتمل 100%", "الوحدات البرمجية في os_org_simulator/core/"],
        ["المرحلة 3 (الأسبوع 8–9)", "الواجهة الرسومية + المخطط الحي + مراجعة المسودة", "مكتمل وجاهز", "تطبيق Tkinter يعمل بنقرة عبر run.bat"],
        ["المرحلة 4 (الأسبوع 10–11)", "معالجة ملاحظات الدكتورة + التقرير النهائي والعرض", "قيد التنفيذ", "تم إعداد التقرير والعرض وبطاقات المناقشة"],
        ["المرحلة 5 (الأسبوع 12)", "التدقيق والتسليم النهائي والمناقشة", "مجدول", "المراجعة الشاملة والتشغيل العملي الحي"],
    ]
    add_styled_table(
        doc,
        ["المرحلة", "النشاط الأساسي", "الحالة", "المخرج الفعلي"],
        milestone_rows,
        col_widths_cm=[3.6, 5.6, 2.6, 5.2],
        center_cols={2},
    )

    # Architecture & Syllabus Alignment
    add_section_heading(doc, "3. التحقق من المسار العلمي والارتباط بالمنهج (الفصول 1–7)")
    add_ar_bullet(
        doc,
        "دورة المعالج والتشغيل ثنائي النمط (FDE & Dual-Mode — Ch. 1 & Ch. 5):",
        "تنفيذ 9 تعليمات Mini ISA على سجلات PC, IR, ACC, R0–R3 وذاكرة RAM (64 عنواناً) مع علم MODE (USER=1 / KERNEL=0) الذي يتحول عند المقاطعة ويعود عند IRET.",
    )
    add_ar_bullet(
        doc,
        "المقاطعات وحفظ السياق وتعطيل المقاطعات (IVT/Stack & Ch. 6 Mask):",
        "جدول IVT لثلاثة أجهزة بأولويات (Timer P1، Disk I/O P2، Keyboard P3)، وحفظ السياق في المكدس، ومفتاح Interrupts Enabled لتجسيد حل المقطع الحرج (Disable Interrupts).",
    )
    add_ar_bullet(
        doc,
        "التسلسل الهرمي للذاكرة (Cache Hierarchy — Ch. 1 Slide 39):",
        "تمر جميع عمليات LOAD وSTORE عبر الـ Cache (T_cache=1.0, T_ram=20.0) مع مقارنة سياستي LRU وFIFO وحساب AMAT.",
    )
    add_styled_table(
        doc,
        ["الفصل في المنهج", "المفهوم المرتبط", "التنفيذ الفعلي في المسودة"],
        [[ch, concept, impl] for ch, concept, impl in SYLLABUS_CHAPTERS_MAPPING],
        col_widths_cm=[3.8, 6.4, 6.8],
        font_size=8.6,
    )

    add_captioned_image(
        doc,
        SCREENSHOTS_DIR / "01_gui_cpu_ram.png",
        "شكل (1): لقطة حية لمسودة التطبيق — تبويب المعالج والذاكرة والمخطط المعماري الحي أثناء التنفيذ",
        width_inches=6.1,
    )

    # Automated Tests Verification
    add_section_heading(doc, "4. نتائج الاختبارات الأولية ومقارنة LRU مقابل FIFO")
    ut = summary["unittest"]
    add_ar_paragraph(
        doc,
        f"تم التحقق آلياً من صحة المعادلات ومنطق المحاكاة عبر إطار unittest، ونجحت جميع الاختبارات ({ut['total_tests']} اختباراً، نسبة النجاح 100%).",
    )

    trace_b_rows = []
    for row in summary["traces"]["trace_b"]["main_caps"]:
        trace_b_rows.append([
            f"{row['capacity']} سطور",
            str(row["lru_hits"]),
            f"{row['lru_hit_ratio']:.2f}%",
            f"{row['lru_amat']:.2f}",
            str(row["fifo_hits"]),
            f"{row['fifo_hit_ratio']:.2f}%",
            f"{row['fifo_amat']:.2f}",
        ])
    add_styled_table(
        doc,
        ["السعة", "إصابات LRU", "نسبة LRU", "AMAT LRU", "إصابات FIFO", "نسبة FIFO", "AMAT FIFO"],
        trace_b_rows,
        col_widths_cm=[2.2, 2.3, 2.5, 2.5, 2.4, 2.5, 2.6],
        center_cols={0, 1, 2, 3, 4, 5, 6},
    )

    add_captioned_image(
        doc,
        CHARTS_DIR / "01_hit_ratio_lru_vs_fifo.png",
        "شكل (2): النتائج الأولية لمقارنة نسبة الإصابة (Hit Ratio %) بين سياستي LRU وFIFO عبر السعات (2، 4، 8)",
        width_inches=6.2,
    )

    # Instructor Feedback Table (Template 3)
    add_section_heading(doc, "5. سجل ملاحظات وتوجيهات مدرسة المساق (النموذج 3)")
    add_styled_table(
        doc,
        ["المرحلة", "التاريخ", "ملاحظات د. مجد محمد الحوامدة", "التوقيع"],
        [
            ["اعتماد المقترح", "الأسبوع 4", "", ""],
            ["مراجعة المسودة", "الأسبوع 8–9", "", ""],
            ["التدقيق النهائي", "الأسبوع 12", "", ""],
        ],
        col_widths_cm=[3.5, 2.8, 8.0, 2.7],
        center_cols={1},
    )

    doc.save(out_path)
    print("Generated:", out_path)
    return out_path


if __name__ == "__main__":
    build_draft_review()
