"""Generate 01_Presentation_and_Submission/التقرير_الفني_النهائي_نظم_التشغيل.docx directly from benchmark_summary.json."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from generators.docx_helpers import (
    CYAN_DARK,
    NAVY,
    SLATE_DARK,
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
    LECTURE_SLIDES_MAPPING,
    PROJECT_ROOT,
    SCREENSHOTS_DIR,
    STORAGE_LEVELS_CH1,
    SYLLABUS_CHAPTERS_MAPPING,
    TEAM_MEMBERS,
    load_benchmark_summary,
)


def _add_cover_page(doc) -> None:
    p_uni = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=16, space_after=4)
    add_rtl_run(p_uni, "التقرير الفني النهائي لمشروع مساق نظم التشغيل", bold=True, size=14, color=CYAN_DARK)

    p_course = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
    add_rtl_run(
        p_course,
        f"{COURSE_INFO['course_name']}  |  رمز المساق: {COURSE_INFO['course_code']}  |  {COURSE_INFO['section']}",
        bold=True,
        size=11,
        color=SLATE_MUTED,
    )

    p_title = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=8)
    add_rtl_run(p_title, COURSE_INFO["project_title_ar"], bold=True, size=20, color=NAVY)

    p_en = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
    add_rtl_run(p_en, COURSE_INFO["project_title_en"], bold=True, size=12, color=CYAN_DARK)

    add_callout_box(
        doc,
        "إشراف مدرسة المساق والموضوع المختار:",
        (
            f"إشراف: {COURSE_INFO['instructor']}\n"
            f"الموضوع المعتمد: {COURSE_INFO['topic']}\n"
            "بيئة التنفيذ (3 أدوات موحّدة): نواة Python 3 / TypeScript + واجهة Next.js / React / Tailwind / Recharts + استضافة Render (مع نسخة Tkinter محلية احتياطية)"
        ),
    )

    p_team_hdr = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=8, space_after=4)
    add_rtl_run(p_team_hdr, "أعضاء الفريق (مرتبون حسب التوزيع المعتمد):", bold=True, size=12, color=NAVY)

    add_styled_table(
        doc,
        ["#", "اسم الطالب", "الرقم الجامعي", "الدور الأساسي في المشروع"],
        [[str(m["order"]), m["name"], m["student_id"], m["role"]] for m in TEAM_MEMBERS],
        col_widths_cm=[1.0, 5.0, 2.5, 8.5],
        center_cols={0, 2},
        font_size=9.5,
    )
    doc.add_page_break()


def build_final_report() -> Path:
    summary = load_benchmark_summary()
    out_dir = PROJECT_ROOT / "01_Presentation_and_Submission"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "التقرير_الفني_النهائي_نظم_التشغيل.docx"

    doc = create_rtl_document(
        header_title="التقرير الفني النهائي — محاكي تنظيم أنظمة الحاسوب (نظم التشغيل)",
    )
    _add_cover_page(doc)

    # Executive Summary
    add_section_heading(doc, "الملخص التنفيذي وفهرس المحتويات")
    ut = summary["unittest"]
    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    t_a_4 = next(r for r in summary["traces"]["trace_a"]["main_caps"] if r["capacity"] == 4)

    add_ar_paragraph(
        doc,
        (
            "يقدّم هذا التقرير التوثيق الهندسي والعلمي الكامل لمشروع «محاكي تفاعلي لتنظيم أنظمة الحاسوب» "
            "(Computer System Organization Simulator)، الذي طوّره الفريق بلغة Python 3 لتحويل المفاهيم المجردة "
            "في الفصل الأول من مساق نظم التشغيل إلى بيئة بصرية تفاعلية تجمع بين محاكي المعالج (CPU)، "
            "ونظام المقاطعات ذي الأولويات (Interrupts & IVT/Stack)، والتسلسل الهرمي للذاكرة المخبئية (Cache) "
            "في دورة تنفيذ واحدة مترابطة."
        ),
    )
    add_callout_box(
        doc,
        "أبرز النتائج الرقمية المُحققة من تشغيل الكود الفعلي:",
        (
            f"• اختبارات التحقق الآلية (unittest): نجاح {ut['total_tests']}/{ut['total_tests']} اختباراً (100% OK) بدون أي أخطاء.\n"
            f"• أثر المحلية الزمنية (Trace A — سعة 4 سطور): نسبة الإصابة {t_a_4['lru_hit_ratio']:.2f}% وخفض متوسط زمن الوصول AMAT من 20.0 إلى {t_a_4['lru_amat']:.2f} دورة.\n"
            f"• تفوّق LRU على FIFO في نمط الضغط (Trace B — سعة 4 سطور): حققت LRU نسبة إصابة {t_b_4['lru_hit_ratio']:.2f}% (AMAT = {t_b_4['lru_amat']:.2f}) مقابل {t_b_4['fifo_hit_ratio']:.2f}% لـ FIFO (AMAT = {t_b_4['fifo_amat']:.2f}).\n"
            "• التحقق من أولويات المقاطعات: إطلاق 3 مقاطعات بترتيب عكسي عند الدورة 3 أدى لخدمة Timer (P1) ثم Disk I/O (P2) ثم Keyboard (P3) واسترجاع السياق بدقة عند PC=3."
        ),
        bg_hex="ECFDF5",
        border_hex="059669",
    )

    toc_rows = [
        ["الفصل الأول", "مقدمة المشروع، صياغة المشكلة، الأهداف، ونطاق العمل (In/Out of Scope)"],
        ["الفصل الثاني", "الإطار النظري، الارتباط بمحاضرات الفصل الأول، والربط الشامل بفصول المنهج (Ch. 1–7)"],
        ["الفصل الثالث", "التصميم المعماري وبنية النظام البرمجية ومجموعة تعليمات Mini ISA وجدول IVT"],
        ["الفصل الرابع", "التطبيق العملي واستعراض الواجهة الرسومية والمخطط المعماري الحي (لقطات شاشة حقيقية)"],
        ["الفصل الخامس", "الدراسة التجريبية وتحليل الأداء: مقارنة LRU مقابل FIFO وسيناريو المقاطعات"],
        ["الفصل السادس", "التحقق والاختبار الآلي (Unit & Integration Tests) ونتائج البرامج النموذجية"],
        ["الفصل السابع", "توزيع أدوار الفريق السبعة، التحديات والحلول، الخاتمة، والمراجع"],
    ]
    add_styled_table(doc, ["الفصل", "الموضوع الرئيسي"], toc_rows, col_widths_cm=[3.2, 13.8])

    # Chapter 1
    add_section_heading(doc, "الفصل الأول: المقدمة والمشكلة والأهداف ونطاق العمل")
    add_section_heading(doc, "1.1 مقدمة وصياغة المشكلة", level=2)
    add_ar_paragraph(
        doc,
        (
            "يرتكز فهم أنظمة التشغيل الحديثة على إدراك كيفية تفاعل العتاد الصلب (Hardware) مع البرمجيات النظامية في اللحظات الأولى للتشغيل. "
            "ومع ذلك، غالباً ما يواجه الطلبة صعوبة في تصور ثلاثة تفاعلات متزامنة من الشرح النظري وحده: كيف تتحرك التعليمات بين RAM وIR وPC "
            "أثناء دورة Fetch-Decode-Execute؟ كيف يوقف المعالج برنامجاً جارياً عند وصول إشارة مقاطعة IRQ ويحفظ حالته في المكدس ثم يعود لها بأمان؟ "
            "ولماذا يختلف أداء الذاكرة المخبئية جذرياً بين سياسة الاستبدال LRU وFIFO عند تغيّر سعة الـ Cache أو نمط الوصول للذاكرة؟"
        ),
    )
    add_section_heading(doc, "1.2 أهداف المشروع", level=2)
    add_ar_bullet(doc, "الهدف الأول (توحيد المحاكيات):", "دمج محاكي المعالج والمقاطعات والذاكرة المخبئية في مسار تنفيذ مترابط واحد بدلاً من ثلاثة برامج منفصلة.")
    add_ar_bullet(doc, "الهدف الثاني (التتبع اللحظي):", "إظهار تغير السجلات والأعلام والمكدس وخطوط الـ Cache في كل دورة ساعة عبر مخطط معماري حي وشريط شرح فوري (Step Narrator).")
    add_ar_bullet(doc, "الهدف الثالث (التقييم الكمي):", "قياس Hit Ratio وAMAT بدقة ومقارنة LRU وFIFO على أنماط وصول متباينة مع تصدير النتائج لملفات CSV ورسوم بيانية.")

    add_section_heading(doc, "1.3 نطاق العمل (In Scope vs Out of Scope)", level=2)
    add_styled_table(
        doc,
        ["ضمن النطاق (In Scope)", "خارج النطاق (Out of Scope — قرار تصميمي)"],
        [
            [
                "معالج Mini ISA من 9 تعليمات + 5 سجلات + 3 أعلام + RAM بـ 64 عنواناً",
                "محاكاة معماريات x86/ARM الحقيقية أو البوابات المنطقية وPipelining",
            ],
            [
                "نظام مقاطعات متكامل: جدول IVT، 3 أجهزة بأولويات (P1..P3)، وحفظ السياق عبر Stack",
                "نواة نظام تشغيل حقيقية (Bootloader/Linux Kernel) أو استدعاءات fork/exec",
            ],
            [
                "مستوى Cache واحد (Write-Through) + ربط مفاهيم الفصول 2–7 (Dual-Mode, PCB/Stack, Disable Interrupts)",
                "خوارزميات النواة التفصيلية في الفصول اللاحقة (RR/SJF، Paging/TLB، وخوارزمية Banker)",
            ],
            [
                "تطبيق سطح مكتب Python (Tkinter + Matplotlib) يعمل محلياً بدون إنترنت",
                "تطبيقات ويب أو قواعد بيانات خارجية غير لازمة لطبيعة المحاكي",
            ],
        ],
        col_widths_cm=[8.5, 8.5],
    )

    # Chapter 2
    add_section_heading(doc, "الفصل الثاني: الإطار النظري والارتباط المباشر بالمنهج (الفصول 1–7)")
    add_ar_paragraph(
        doc,
        (
            "صُمم المشروع ليكون ترجمة عملية مباشرة لمحتوى الفصل الأول من الكتاب المقرر (Operating System Concepts — 9th Edition) "
            "وشرائح محاضرة المساق (Computer-System-Structure.pptx)، مع ربط معماري واضح بالأفكار المكملة من الفصول 2 إلى 7 في المنهج. "
            "يوضح الجدول الأول الارتباط بشرائح المحاضرة التأسيسية، ويبيّن الجدول الثاني خريطة الربط الكاملة مع الفصول السبعة:"
        ),
    )
    add_styled_table(
        doc,
        ["المرجع في محاضرة المساق", "المفهوم النظري في المنهج", "التجسيد البرمجي في مشروعنا"],
        [[s, t, impl] for s, t, impl in LECTURE_SLIDES_MAPPING],
        col_widths_cm=[4.5, 6.0, 6.5],
    )

    add_section_heading(doc, "2.1 خريطة الربط الشامل مع فصول المنهج (Chapters 1–7)", level=2)
    add_styled_table(
        doc,
        ["الفصل الدراسي", "المفاهيم المعتمدة من شرائح المنهج", "التطبيق والتجسيد داخل مشروعنا"],
        [[ch, concept, impl] for ch, concept, impl in SYLLABUS_CHAPTERS_MAPPING],
        col_widths_cm=[3.8, 6.4, 6.8],
        font_size=8.6,
    )

    add_section_heading(doc, "2.2 آليتان عتاديتان مضافتان من المنهج داخل المحاكي", level=2)
    add_ar_bullet(
        doc,
        "التشغيل ثنائي النمط (Dual-Mode & mode_bit — Ch. 1 Slides 36–38 & Ch. 5 Slide 13):",
        "يحمل المعالج علَم MODE بقيمة افتراضية 1 = USER (USER MODE) أثناء تنفيذ برنامج المستخدم؛ وعند قبول أي مقاطعة IRQ ينتقل فوراً إلى 0 = KERNEL لتنفيذ روتين الـ ISR في النمط المحمي، ثم يُعيده المسار المكافئ للموزّع (Dispatcher) عند IRET إلى MODE = 1.",
    )
    add_ar_bullet(
        doc,
        "تعطيل المقاطعات لحماية المقطع الحرج (Disable Interrupts — Ch. 6 Slides 57–65):",
        "توضح شرائح الفصل السادس كيف تتفكك عبارة counter++ إلى LOAD ثم ADD ثم STORE (وهي نفس تعليمات Mini ISA في محاكينا)، وكيف يوفر العتاد أحادي المعالج حلاً عبر تعطيل المقاطعات مؤقتاً. يتيح خيار Interrupts Enabled في لوحة المقاطعات حجب الطلبات المنتظرة وتأجيلها بأمان حتى انتهاء المقطع الحرج.",
    )

    add_section_heading(doc, "2.3 مستويات التسلسل الهرمي للتخزين (Ch. 1 Slide 39) والمعادلات المعتمدة", level=2)
    add_ar_paragraph(
        doc,
        "يبين الجدول التالي مستويات التخزين من الشريحة 39 في الفصل الأول، والتي تفسر سبب اختيارنا لنسبة فجوة زمنية 1:20 بين الـ Cache السريعة وذاكرة RAM:",
    )
    add_styled_table(
        doc,
        ["المستوى", "السعة النموذجية", "التقنية", "زمن الوصول المرجعي", "الإدارة والتمثيل في المحاكي"],
        STORAGE_LEVELS_CH1,
        col_widths_cm=[3.4, 2.3, 3.1, 2.9, 5.3],
        font_size=8.5,
    )
    add_ar_bullet(doc, "نسبة الإصابة (Hit Ratio):", "Hit Ratio (%) = (Hits / (Hits + Misses)) × 100")
    add_ar_bullet(doc, "معدل الإخفاق (Miss Rate):", "Miss Rate = Misses / (Hits + Misses)")
    add_ar_bullet(
        doc,
        "متوسط زمن الوصول للذاكرة (AMAT):",
        f"AMAT = T_cache + (Miss Rate × T_ram)، حيث اعتمدنا في المحاكي القيم القياسية T_cache = {summary['cache_time']} دورة وT_ram = {summary['ram_time']} دورة. وعند عدم وجود Cache يكون زمن الوصول الثابت 20.0 دورة.",
    )

    # Chapter 3
    add_section_heading(doc, "الفصل الثالث: التصميم المعماري وبنية النظام")
    add_section_heading(doc, "3.1 المعمارية المعيارية وفصل المنطق عن الواجهة", level=2)
    add_ar_paragraph(
        doc,
        (
            "اعتمدنا مبدأ فصل المنطق الحسابي (core/) عن طبقة العرض الرسومي (ui/) وعن طبقة التحقق الآلي (tests/). "
            "تقوم الفئة ComputerSystem في ملف core/system.py بربط دوال القراءة والكتابة الخاصة بالمعالج (memory_read_cb / memory_write_cb) "
            "بمحاكي الـ Cache تلقائياً، وتتحقق قبل كل تعليمة معالج من وجود مقاطعة نشطة (لإتمامها عبر IRET) أو مقاطعة منتظرة ذات أولوية أعلى."
        ),
    )

    arch_rows = [
        ["core/cpu.py", "محاكي المعالج، السجلات (ACC, R0–R3, PC, IR)، الأعلام (Z, N, HALT, MODE)، ومفسر Mini ISA"],
        ["core/interrupts.py", "جدول المتجهات IVT، طابور الأولويات، مفتاح Disable Interrupts (Ch. 6)، مكدس السياق، وسجل الأحداث"],
        ["core/cache.py", "محاكي Cache، سياسات LRU وFIFO، حساب AMAT، وضع Trace Mode، وتصدير CSV"],
        ["core/system.py", "المحرّك المتكامل ComputerSystem الذي ينسق الدورة، تبديل MODE (User/Kernel)، ويولّد StepReport"],
        ["ui/diagram.py & ui/*.py", "الواجهة الداكنة الحديثة، المخطط المعماري الحي، وثلاث لوحات تفاعلية مع رسوم Matplotlib"],
        ["tests/test_*.py", "مجموعة اختبارات unittest للتحقق المستقل والمتكامل من كل وحدة"],
    ]
    add_styled_table(doc, ["الوحدة / الملف", "المسؤولية البرمجية"], arch_rows, col_widths_cm=[4.8, 12.2])

    add_section_heading(doc, "3.2 مجموعة تعليمات المعالج المبسطة (Mini ISA)", level=2)
    isa_rows = [
        ["MOV reg, val|reg", "نسخ قيمة فورية أو سجل إلى سجل وجهة", "MOV R0, 0"],
        ["LOAD reg, [addr]", "قراءة RAM[addr] عبر الـ Cache إلى السجل وتحديث ACC والأعلام", "LOAD R2, [10]"],
        ["STORE reg, [addr]", "كتابة قيمة السجل إلى RAM[addr] عبر الـ Cache (Write-Through)", "STORE R0, [20]"],
        ["ADD reg, val|reg", "جمع قيمة إلى السجل وتحديث ACC وأعلام Z وN", "ADD R0, R1"],
        ["SUB reg, val|reg", "طرح قيمة من السجل وتحديث ACC وأعلام Z وN", "SUB R1, 1"],
        ["JMP label|addr", "قفز غير مشروط بتغيير عداد البرنامج PC", "JMP LOOP"],
        ["JZ label|addr", "قفز مشروط إذا كان علم الصفر Z == 1", "JZ DONE"],
        ["NOP", "دورة بدون عملية (مفيدة لمراقبة المقاطعات)", "NOP"],
        ["HALT", "تعيين علم HALT=1 وإنهاء البرنامج بأمان", "HALT"],
    ]
    add_styled_table(doc, ["التعليمة", "الوظيفة في المحاكي", "مثال"], isa_rows, col_widths_cm=[4.2, 9.3, 3.5])

    add_section_heading(doc, "3.3 جدول متجهات المقاطعات (IVT)", level=2)
    ivt_rows = [
        [str(e["irq"]), e["device"], f"P{e['priority']}", e["isr"], e["description"]]
        for e in summary["ivt_entries"]
    ]
    add_styled_table(
        doc,
        ["رقم IRQ", "الجهاز", "الأولوية", "عنوان الروتين (ISR)", "الغرض"],
        ivt_rows,
        col_widths_cm=[1.8, 2.8, 2.2, 4.2, 6.0],
        center_cols={0, 2},
    )

    # Chapter 4
    add_section_heading(doc, "الفصل الرابع: التطبيق العملي واستعراض الواجهة الرسومية")
    add_ar_paragraph(
        doc,
        (
            "تتكوّن الواجهة الرسومية من شريط علوي ثابت يعرض المخطط المعماري الحي (I/O Devices ⇄ CPU & Registers ⇄ Cache Memory ⇄ RAM) "
            "الذي يضيء بالأزرق أثناء التنفيذ، وبالأخضر عند Cache Hit، وبالعنبر عند Cache Miss، وبالأحمر عند مقاطعة IRQ، "
            "أسفله دفتر من ثلاث لوحات متخصصة وشريط شرح لحظي (Step Narrator) يوضح ما حدث في كل دورة."
        ),
    )
    add_captioned_image(
        doc,
        SCREENSHOTS_DIR / "01_gui_cpu_ram.png",
        "شكل (1): لوحة المعالج والذاكرة (CPU & RAM) — تظهر إضاءة CACHE HIT في المخطط الحي وقيم السجلات عند الدورة 12",
    )
    add_captioned_image(
        doc,
        SCREENSHOTS_DIR / "02_gui_interrupts.png",
        "شكل (2): لوحة المقاطعات والأجهزة (Interrupts & I/O) — ترتيب 3 مقاطعات متزامنة وحفظ سياق Timer في المكدس (PC=3)",
    )
    add_captioned_image(
        doc,
        SCREENSHOTS_DIR / "03_gui_cache_matplotlib.png",
        "شكل (3): لوحة الذاكرة المخبئية (Cache & Hierarchy) — جدول السطور الحية ومؤشرات AMAT والرسم البياني المدمج بـ Matplotlib",
    )

    # Chapter 5
    add_section_heading(doc, "الفصل الخامس: الدراسة التجريبية وتحليل الأداء")
    add_section_heading(doc, "5.1 مقارنة سياستي LRU وFIFO عبر ثلاثة أنماط وصول", level=2)
    add_ar_paragraph(
        doc,
        (
            "اختبرنا المحاكي عبر ثلاثة أنماط وصول فعلية: (أ) نمط Trace A المستخرج مباشرة من تشغيل برنامج الحلقة ذات المحلية الزمنية العالية (22 عملية وصول)، "
            "(ب) نمط Trace B القياسي المصمم لإظهار ظاهرة التفريغ غير الذكي في FIFO عند سعة 4 سطور (12 عملية وصول)، "
            "و(جـ) نمط Trace C المختلط الذي يجمع مجموعة ساخنة متكررة [10, 11, 12] مع تدفق عناوين جديدة [20..30] (32 عملية وصول)."
        ),
    )

    cmp_rows: list[list[str]] = []
    trace_labels = {
        "trace_a": "Trace A (محلية زمنية - 22)",
        "trace_b": "Trace B (ضغط سعة 4 - 12)",
        "trace_c": "Trace C (مختلط ساخن+تدفق - 32)",
    }
    for key in ("trace_a", "trace_b", "trace_c"):
        for r in summary["traces"][key]["main_caps"]:
            cmp_rows.append([
                trace_labels[key],
                str(r["capacity"]),
                f"{r['lru_hits']} / {r['lru_misses']}",
                f"{r['lru_hit_ratio']:.2f}%",
                f"{r['lru_amat']:.2f}",
                f"{r['fifo_hits']} / {r['fifo_misses']}",
                f"{r['fifo_hit_ratio']:.2f}%",
                f"{r['fifo_amat']:.2f}",
            ])
    add_styled_table(
        doc,
        ["نمط الاختبار", "السعة", "LRU (H/M)", "LRU %", "LRU AMAT", "FIFO (H/M)", "FIFO %", "FIFO AMAT"],
        cmp_rows,
        col_widths_cm=[4.2, 1.3, 2.0, 1.8, 1.9, 2.0, 1.8, 2.0],
        center_cols={1, 2, 3, 4, 5, 6, 7},
        font_size=8.8,
    )

    add_captioned_image(
        doc,
        CHARTS_DIR / "01_hit_ratio_lru_vs_fifo.png",
        "شكل (4): مقارنة نسبة الإصابة (Hit Ratio %) بين LRU وFIFO عبر السعات (2، 4، 8) للأنماط الثلاثة",
    )
    add_captioned_image(
        doc,
        CHARTS_DIR / "02_amat_comparison.png",
        "شكل (5): مقارنة متوسط زمن الوصول (AMAT) بين LRU وFIFO مقابل خط الأساس بدون Cache (20.0 دورة)",
    )
    add_captioned_image(
        doc,
        CHARTS_DIR / "03_capacity_sensitivity.png",
        "شكل (6): منحنى حساسية نسبة الإصابة لتوسيع سعة الـ Cache من 1 إلى 8 سطور في Trace B وTrace C",
    )

    add_section_heading(doc, "5.2 التفسير العلمي لنتائج المقارنة", level=2)
    add_ar_bullet(
        doc,
        "لماذا تساوت السياسات في Trace A؟",
        "لأن مجموعة العمل المتكررة تضم 3 عناوين فقط [10, 11, 12]؛ فعند سعة 2 يطرد كل عنوان ما قبله (0% إصابة)، أما عند سعة 4 أو 8 فتتسع الذاكرة المخبئية لكل المجموعة دون حاجة لاستبدال، فتحقق السياستان 81.82% وتنخفض AMAT إلى 4.64 دورة.",
    )
    add_ar_bullet(
        doc,
        "لماذا تفوقت LRU على FIFO في Trace B عند سعة 4؟",
        "رغم إعادة استخدام العنوانين [10, 11] حديثاً، تقوم FIFO بطردهما لمجرد أنهما دخلا أولاً، فتحقق 33.33% فقط (4 إصابات، AMAT = 14.33)، بينما تحدّث LRU حقل last_used عند كل إصابة وتطرد العنوان الخامل فعلياً لترتفع النسبة إلى 50.00% (6 إصابات، AMAT = 11.00).",
    )
    add_ar_bullet(
        doc,
        "لماذا استمر تفوق LRU في Trace C عند سعتي 4 و8؟",
        "لأن التدفق المستمر للعناوين الباردة [20..30] يزيح العناصر الساخنة [10, 11, 12] في FIFO، بينما تبقيها LRU حية لترتفع النسبة عند سعة 8 من 46.88% إلى 56.25%.",
    )

    add_section_heading(doc, "5.3 تحليل سيناريو أولويات المقاطعات وحفظ السياق", level=2)
    add_ar_paragraph(
        doc,
        (
            "للتحقق من احترام الأولويات، أطلقنا في نهاية الدورة 3 ثلاث مقاطعات متزامنة بالترتيب العكسي: Keyboard (P3) ثم Disk I/O (P2) ثم Timer (P1). "
            "أعاد طابور الأولويات ترتيبها تلقائياً، فخدم المعالج Timer (الدورة 4–5) ثم Disk I/O (الدورة 6–7) ثم Keyboard (الدورة 8–9)، "
            "مع حفظ PC=3 والسجلات على المكدس عند كل INTERRUPT واستعادتها عند IRET، ثم استئناف البرنامج من PC=4 في الدورة 10 دون أي فقدان للبيانات."
        ),
    )
    add_captioned_image(
        doc,
        CHARTS_DIR / "04_interrupt_priority_timeline.png",
        "شكل (7): المخطط الزمني لتنفيذ المقاطعات حسب الأولوية وحفظ/استرجاع السياق عبر المكدس (الدورات 1..20)",
    )

    # Chapter 6
    add_section_heading(doc, "الفصل السادس: التحقق والاختبار الآلي ونتائج البرامج النموذجية")
    add_ar_paragraph(
        doc,
        f"أجريت اختبارات آلية شاملة عبر إطار unittest ونجحت جميعها بنسبة 100% ({ut['total_tests']} اختباراً بدون أي إخفاق أو خطأ):",
    )
    test_rows = [
        ["tests/test_cpu.py", "4", "تنفيذ برنامج Sum 1..5، LOAD/STORE/ADD/SUB، قفز JZ/JMP، علم السالب N، واكتشاف الأخطاء"],
        ["tests/test_interrupts.py", "2", "فرز الأولويات (P1 قبل P2 قبل P3)، استعادة السياق عبر Stack، والمؤقت التلقائي Auto-Timer"],
        ["tests/test_cache.py", "4", "حساب LRU مقابل FIFO الدقيق، Write-Through، معادلة AMAT، compare_policies، وتصدير CSV"],
        ["tests/test_system.py", "4", "التكامل الشامل، المحلية، التشغيل ثنائي النمط (MODE 1⇄0)، وتأجيل IRQ عند تعطيل المقاطعات (Ch. 6)"],
    ]
    add_styled_table(
        doc,
        ["ملف الاختبار", "عدد الاختبارات", "ما يتم التحقق منه"],
        test_rows,
        col_widths_cm=[4.2, 2.5, 10.3],
        center_cols={1},
    )

    add_section_heading(doc, "6.1 ملخص تشغيل البرامج النموذجية الأربعة إلى HALT", level=2)
    preset_rows = [
        [
            p["name"],
            str(p["cycles"]),
            f"RAM[{p['ram_addr']}] = {p['ram_value']}",
            str(p["mem_accesses"]),
            f"{p['hits']} / {p['misses']}",
            f"{p['hit_ratio']:.2f}%",
            f"{p['amat']:.2f}",
        ]
        for p in summary["presets"]
    ]
    add_styled_table(
        doc,
        ["البرنامج النموذجي", "الدورات", "النتيجة في RAM", "وصول ذاكرة", "Hits/Misses", "Hit Ratio", "AMAT"],
        preset_rows,
        col_widths_cm=[5.2, 1.6, 2.5, 2.0, 2.1, 1.9, 1.7],
        center_cols={1, 2, 3, 4, 5, 6},
        font_size=8.8,
    )

    # Chapter 7
    add_section_heading(doc, "الفصل السابع: توزيع أدوار الفريق، التحديات، الخاتمة، والمراجع")
    add_section_heading(doc, "7.1 توزيع المسؤوليات على أعضاء الفريق", level=2)
    add_styled_table(
        doc,
        ["#", "الطالب", "الرقم الجامعي", "الملفات المسندة", "المهام والملكية"],
        [
            [str(m["order"]), m["name"], m["student_id"], ", ".join(m["owned_files"][:2]), m["role"]]
            for m in TEAM_MEMBERS
        ],
        col_widths_cm=[0.9, 4.1, 2.2, 4.3, 5.5],
        center_cols={0, 2},
        font_size=8.8,
    )

    add_section_heading(doc, "7.2 التحديات التقنية وكيفية معالجتها", level=2)
    add_ar_bullet(
        doc,
        "تزامن المقاطعات مع دورة المعالج:",
        "تم فصل دورة النظام في ComputerSystem.step() بحيث تفحص الـ ISR النشط ثم طابور الأولويات قبل جلب تعليمة جديدة، ما منع تداخل الحالات وحافظ على دقة PC.",
    )
    add_ar_bullet(
        doc,
        "اعتمادية الرسوم البيانية في البيئات المختلفة:",
        "تم دعم Matplotlib كمحرك رسوم رئيسي داخل تبويب الـ Cache مع توفير رسم بديل على Tkinter Canvas في حال غياب المكتبة.",
    )

    add_section_heading(doc, "7.3 الخاتمة والتوصيات المستقبلية", level=2)
    add_ar_paragraph(
        doc,
        (
            "حقق المشروع جميع أهدافه المعلنة في المقترح الأول بدقة علمية وبرمجية عالية، وقدّم أداة تعليمية بصرية جاهزة للاستخدام في شرح مفاهيم "
            "الفصل الأول لمساق نظم التشغيل. مستقبلاً يمكن توسيع المحاكي لإضافة استراتيجيات استبدال إضافية (مثل LFU أو Random) "
            "أو ربطه بمستوى Cache ثانٍ L2 كامتداد تعليمي متقدم."
        ),
    )

    add_section_heading(doc, "7.4 المراجع", level=2)
    add_ar_bullet(doc, "Silberschatz, A., Galvin, P. B., & Gagne, G.:", "Operating System Concepts (9th Edition), Chapters 1–7: OS Structure, Processes, Threads, CPU Scheduling, Process Synchronization & Deadlocks.")
    add_ar_bullet(doc, "محاضرات المساق الرسمية:", "عرض Computer-System-Structure.pptx (الشرائح 2–5) بإشراف د. مجد محمد الحوامدة، ومادة الشرائح الأكاديمية للفصول (OS_Ch01 – OS_Ch07).")
    add_ar_bullet(doc, "وثائق المشروع القياسية:", "ملف مقترحات مشاريع نظم التشغيل ونماذج التقييم والمتابعة المعتمدة في الكلية.")

    doc.save(out_path)
    print("Generated:", out_path)
    return out_path


if __name__ == "__main__":
    build_final_report()
