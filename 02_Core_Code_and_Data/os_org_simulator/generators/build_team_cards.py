"""Generate 01_Presentation_and_Submission/team_cards_word/ (Master Study Guide, Combined Roles Guide, and 7 Mobile-Formatted 6-Part Student Cards)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches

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
    COURSE_INFO,
    RENDER_URL,
    SUBMISSION_DIR,
    SYLLABUS_CHAPTERS_MAPPING,
    TEAM_MEMBERS,
    WEB_SCREENSHOTS_DIR,
    load_benchmark_summary,
)


def _student_specific_content(summary: dict) -> dict[int, dict]:
    t_a_4 = next(r for r in summary["traces"]["trace_a"]["main_caps"] if r["capacity"] == 4)
    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    t_c_8 = next(r for r in summary["traces"]["trace_c"]["main_caps"] if r["capacity"] == 8)
    ut_total = summary["unittest"]["total_tests"]

    return {
        1: {
            "tab_label": "Tab 01 — المعمارية الموحدة والناقل الحي",
            "screenshot": WEB_SCREENSHOTS_DIR / "01_tab1_architecture.png",
            "intro": {
                "def": "نواة الربط الموحّد (core/system.py) التي تدمج المعالج والمقاطعات والذاكرة المخبئية في مسار دورة واحد مع التشغيل ثنائي النمط.",
                "goal": "إظهار تفاعل مكونات الحاسوب الأربعة (I/O ⇄ CPU ⇄ Cache ⇄ RAM) لحظياً أمام الطالب.",
                "problem": "تعليم أجزاء الحاسوب بشكل منفصل دون إظهار انتقال إشارات التحكم والبيانات ونمط التشغيل.",
                "solution": "دالة step() مركزية تمرر LOAD/STORE عبر الكاش وتدير انتقال mode_bit بين USER(1) وKERNEL(0).",
                "tools": "Python (core/system.py) + TypeScript/Next.js (Tab1Architecture.tsx) + Render",
            },
            "demo_inputs": "افتح تبويبة (1. المعمارية) ← اضغط «خطوة (Step)» مرتين لمشاهدة إضاءة المسار ← اضغط «IRQ P1» ثم «خطوة» لمشاهدة تحوّل الشارة من USER(1) إلى KERNEL(0).",
            "demo_result": "يضيء مسار I/O ⇄ CPU باللون الوردي، يتحول نمط المعالج إلى KERNEL(0)، ويُحفظ PC داخل Stack.",
            "steps": [
                "عرّف المشروع في جملة واحدة: محاكي موحّد يدمج المعالج والمقاطعات والكاش وفق الفصل الأول.",
                "اشرح أولوية دالة step() الموحدة: IRET أولاً ← Auto-Timer ← قبول IRQ ← تنفيذ تعليمة المعالج.",
                "نفّذ خطوة واحدة ثم فعّل IRQ P1 لإثبات التحول الآمن إلى KERNEL(0).",
                "أوضح فصل الطبقات (core/ عن ui/) تطبيقاً للفصل الثاني.",
            ],
            "handoff": "«والآن ينتقل زميلي علي عتوم لشرح قلب المعالج ومجموعة تعليمات Mini ISA في التبويبة الثانية.»",
            "numbers": [
                "3 محاكيات مترابطة في دورة واحدة: CPU + Interrupts + Cache (ربط Ch. 1–7)",
                "التشغيل ثنائي النمط: USER = 1 أثناء البرنامج ← KERNEL = 0 داخل الـ ISR",
                f"{ut_total}/{ut_total} اختبارات unittest ناجحة بنسبة 100%",
            ],
            "script": (
                "السلام عليكم دكتورة مجد، أنا عمر ابراهيم العتوم، منسق الفريق ومطوّر طبقة الربط الموحّد في core/system.py. "
                "يوحّد مشروعنا المعالج والمقاطعات والـ Cache في دورة واحدة مع دعم نمط USER(1)/KERNEL(0) من الفصلين الأول والخامس."
            ),
            "qas": [
                ("كيف ربطتم الفصول 2–7 دون الخروج عن تنظيم الحاسوب؟", "بقينا في نطاق الفصل الأول (الناقل، IVT، الهرم التخزيني، mode_bit)، وأسقطنا معمارياً: التصميم الطبقي (Ch.2)، تحويل النص لعملية وPCB (Ch.3)، عدم تجمّد الواجهة (Ch.4)، أولوية P1>P2>P3 وDispatcher (Ch.5)، تعطيل المقاطعات (Ch.6)، ومنع الانتظار الدائري (Ch.7)."),
                ("كيف تضمن system.py العودة الآمنة إلى USER(1)؟", "لا يعود العلم إلى MODE=1 إلا بعد تنفيذ IRET واستعادة إطار السياق الكامل من المكدس."),
            ],
            "formula": {
                "title": "أولوية دورة النظام الموحدة (ComputerSystem.step)",
                "expr": "1. IRET  →  2. Auto-Timer  →  3. IRQ (if enabled)  →  4. CPU",
                "arabic": "في كل نبضة ساعة يُعطي المحرك أولوية لإنهاء المقاطعة النشطة واستعادة السياق، ثم يفحص المؤقت والمقاطعات المفعّلة، وإلا ينفّذ تعليمة معالج واحدة.",
                "symbols": [
                    ["MODE = 1", "نمط المستخدم (User Mode) لتنفيذ برنامج Mini ISA"],
                    ["MODE = 0", "نمط النواة (Kernel Mode) أثناء تنفيذ روتين المقاطعة ISR"],
                    ["IRET", "أمر العودة من المقاطعة وإفراغ أعلى إطار من المكدس"],
                    ["memory_cb", "ربط مباشر بين LOAD/STORE وطبقة الذاكرة المخبئية"],
                ],
                "example": "Cycle 4 (Timer IRQ): MODE 1 → 0، حُفظ PC=3، ثم Cycle 5 (IRET): MODE 0 → 1 واستُعيد PC=3.",
            },
        },
        2: {
            "tab_label": "Tab 02 — محاكي المعالج وMini ISA",
            "screenshot": WEB_SCREENSHOTS_DIR / "02_tab2_cpu.png",
            "intro": {
                "def": "محاكي وحدة المعالجة المركزية (core/cpu.py) الذي يجمّع وينفّذ لغة Mini ISA من 9 تعليمات دورة بدورة.",
                "goal": "توضيح حركة السجلات (PC, IR, ACC, R0–R3) والأعلام (Z, N, HALT, MODE) وذاكرة RAM (64 كلمة).",
                "problem": "صعوبة تخيّل الطالب كيف تتحول تعليمة نصية واحدة إلى تغييرات داخلية في السجلات والذاكرة.",
                "solution": "مجمّع تفاعلي مع 4 قوالب جاهزة وشبكة RAM ملوّنة تتحدث بعد كل دورة Fetch-Decode-Execute.",
                "tools": "Python (core/cpu.py) + TypeScript/Next.js (Tab2Cpu.tsx)",
            },
            "demo_inputs": "افتح تبويبة (2. المعالج) ← اختر قالب «Sum 1..5 (CPU Basics)» ← اضغط «تشغيل حتى HALT».",
            "demo_result": "يتوقف المعالج نظيفاً عند الدورة 23 وتظهر النتيجة R0 = 15 وRAM[20] = 15 مع HALT=1 وZ=1.",
            "steps": [
                "اذكر عدد تعليمات Mini ISA (9 تعليمات) والسجلات (ACC, R0–R3, PC, IR).",
                "شغّل قالب Sum 1..5 وأشر لتغيّر PC وتحديث RAM[20] بالقيمة 15.",
                "اشرح كيف يحوّل #DATA القسم النصي لعملية نشطة (Ch.3 Text & Data Segments).",
                "نبّه لكشف الأخطاء البرمجية الفوري عند كتابة تعليمة خاطئة.",
            ],
            "handoff": "«وهكذا ينفّذ المعالج التعليمات؛ أما عند وصول إشارة خارجية فيتولى زميلي عبدالرحمن عضيبات شرح نظام المقاطعات.»",
            "numbers": [
                "9 تعليمات: MOV, LOAD, STORE, ADD, SUB, JMP, JZ, NOP, HALT",
                "5 سجلات (ACC, R0–R3) + PC + IR + 4 أعلام (Z, N, HALT, MODE) + RAM (64 كلمة)",
                "برنامج Sum 1..5 ينتهي في 23 دورة بنتيجة R0 = RAM[20] = 15",
            ],
            "script": (
                "أنا علي حسن عتوم، مسؤول عن محاكي المعالج في core/cpu.py. ينفّذ المحاكي لغة Mini ISA من 9 تعليمات "
                "دورة بدورة مع تحديث الأعلام وRAM (64 كلمة) وتجسيد تقسيم ذاكرة العملية في الفصل الثالث."
            ),
            "qas": [
                ("ما علاقة snapshot_context() بالفصل الثالث؟", "تحاكي حفظ حالة العملية في كتلة PCB (PC والسجلات والأعلام) عند تبديل السياق."),
                ("ماذا لو أُدخل عنوان RAM خارج 0..63؟", "ترفع دالة _parse_mem_operand() خطأً واضحاً برقم السطر دون تعطل التطبيق."),
            ],
            "formula": {
                "title": "معادلة دورة Fetch → Decode → Execute",
                "expr": "IR = Text[PC];   PC = PC + 1;   Execute(IR)",
                "arabic": "يجلب المعالج التعليمة المخزّنة في العنوان PC إلى سجل IR، ثم يزيد PC بواحد للاستعداد للتعليمة التالية، ثم يفكّ تشفيرها وينفّذها.",
                "symbols": [
                    ["Z (Zero)", "يصبح 1 عندما تساوي نتيجة العملية الحسابية صفراً"],
                    ["N (Negative)", "يصبح 1 عندما تكون النتيجة سالبة"],
                    ["HALT", "يصبح 1 لإيقاف المعالج بأمان عند نهاية البرنامج"],
                    ["#DATA a=v", "تهيئة قسم البيانات في RAM قبل بدء التنفيذ"],
                ],
                "example": "Sum 1..5: تنفيذ ADD R0, R1 خمس مرات (5+4+3+2+1) ← R0=15 وRAM[20]=15 في 23 دورة.",
            },
        },
        3: {
            "tab_label": "Tab 03 — نظام المقاطعات وجدول IVT",
            "screenshot": WEB_SCREENSHOTS_DIR / "03_tab3_interrupts.png",
            "intro": {
                "def": "وحدة إدارة المقاطعات وجدول المتجهات IVT لثلاثة أجهزة افتراضية بأولويات مع مكدس حفظ السياق ومفتاح Ch.6.",
                "goal": "إثبات خدمة الأعلى أولوية أولاً وحماية المقطع الحرج بتعطيل المقاطعات مؤقتاً دون فقدان البيانات.",
                "problem": "غموض كيفية توقّف البرنامج والعودة لنفس السطر عند تزامن عدة مقاطعات.",
                "solution": "طابور أولويات (P1 > P2 > P3) + مكدس LIFO + خيار Disable Interrupts (Ch. 6).",
                "tools": "Python (core/interrupts.py) + TypeScript/Next.js (Tab3Interrupts.tsx)",
            },
            "demo_inputs": "افتح تبويبة (3. المقاطعات) ← اضغط زر «اختبار عكسي: Keyboard ← Disk ← Timer معاً» ← اضغط «نفّذ دورة» مرتين.",
            "demo_result": "رغم الإطلاق العكسي يرتّب الطابور Timer (P1) أولاً ثم Disk (P2) ثم Keyboard (P3)، ويُحفظ PC في Stack.",
            "steps": [
                "اعرض جدول IVT وقاعدة الكتاب: الرقم الأصغر يعني أولوية أعلى (P1 < P2 < P3).",
                "اضغط زر الاختبار العكسي لإثبات عدم اعتماد الخدمة على ترتيب الوصول فقط.",
                "جرّب إزالة علامة الصح عن «تفعيل المقاطعات» لإثبات تأجيل IRQ لحماية المقطع الحرج (Ch.6).",
                "اذكر منع الانتظار الدائري (Deadlock-Free) في الفصل السابع.",
            ],
            "handoff": "«بعد استقرار التحكم بالمقاطعات، يشرح زميلي اسماعيل الكوز الذاكرة المخبئية وسياسات LRU وFIFO.»",
            "numbers": [
                "IVT: Timer (IRQ 0, P1) — Disk I/O (IRQ 1, P2) — Keyboard (IRQ 2, P3)",
                "مفتاح Disable Interrupts (Ch. 6) يؤجل المقاطعات حتى انتهاء المقطع الحرج",
                "سيناريو التحقق: حفظ PC=3 واسترجاع PC=4 بعد خدمة الأجهزة الثلاثة بترتيب الأولوية",
            ],
            "script": (
                "أنا عبدالرحمن منير عضيبات، مسؤول عن نظام المقاطعات في core/interrupts.py. "
                "ندعم جدول IVT لثلاثة أجهزة بترتيب أولوية P1>P2>P3 وحفظ السياق عبر Stack وخيار تعطيل المقاطعات من الفصل السادس."
            ),
            "qas": [
                ("كيف يحمي Disable Interrupts المقطع الحرج؟", "في المعالج الأحادي يمنع التبديل القسري أثناء تعديل بيانات مشتركة؛ تبقى طلبات IRQ في طابور pending وتُخدم فور إعادة التفعيل."),
                ("ما علاقة النظام بالفصل السابع (Deadlocks)؟", "الترتيب الكلي الصارم P1 < P2 < P3 يكسر شرط الانتظار الدائري، والسجلات موارد قابلة للاستحواذ."),
            ],
            "formula": {
                "title": "مفتاح فرز طابور الأولويات وحماية المقطع الحرج",
                "expr": "SortKey = (priority, arrival_cycle, seq)   |   P1 < P2 < P3",
                "arabic": "تُرتَّب جميع المقاطعات المنتظرة حسب رقم الأولوية الأصغر أولاً، وعند التساوي حسب دورة الوصول ثم الرقم التسلسلي لضمان العدالة.",
                "symbols": [
                    ["P1 (Timer)", "أعلى أولوية (0xF0: ISR_TIMER)"],
                    ["P2 (Disk I/O)", "أولوية متوسطة (0xF1: ISR_DISK)"],
                    ["P3 (Keyboard)", "أولوية أدنى (0xF2: ISR_KEYBOARD)"],
                    ["Ch.6 Mask", "تأجيل الخدمة مؤقتاً طالما interrupts_enabled = false"],
                ],
                "example": "إطلاق (P3, P2, P1) عند الدورة 3 ← تُخدم: Timer (4–5) ← Disk (6–7) ← Keyboard (8–9).",
            },
        },
        4: {
            "tab_label": "Tab 04 — الكاش وLRU مقابل FIFO",
            "screenshot": WEB_SCREENSHOTS_DIR / "04_tab4_cache.png",
            "intro": {
                "def": "محاكي الذاكرة المخبئية (core/cache.py) بسياسة Write-Through ومقارنة LRU مقابل FIFO وحساب AMAT.",
                "goal": "إثبات كيف تقلّص الذاكرة المخبئية الفجوة الزمنية بين المعالج وRAM بالأرقام الحية.",
                "problem": "عدم إدراك الفرق العملي بين حقل last_used في LRU وحقل inserted_at في FIFO.",
                "solution": "جدول حيّ لأسطر الكاش + منزلقات T_cache وT_ram + عداد دائري لنسبة الإصابة وقانون AMAT.",
                "tools": "Python (core/cache.py) + TypeScript/Next.js (Tab4Cache.tsx)",
            },
            "demo_inputs": "افتح تبويبة (4. الذاكرة المخبئية) ← اضغط «نفّذ 10 دورات» مرتين ← غيّر منزلق T_ram من 20 إلى 40 لملاحظة تغيّر AMAT فوراً.",
            "demo_result": "ترتفع نسبة الإصابة مع تكرار العناوين [10, 11, 12]، وتظهر قيم last_used وinserted_at لكل سطر.",
            "steps": [
                "اعرض جدول الأسطر ووضّح أن Write-Through تحدّث الكاش وRAM معاً.",
                "اشرح الفرق بين LRU (تحدّث last_used عند Hit) وFIFO (لا تغيّر inserted_at).",
                "حرّك منزلق T_ram لإظهار أثر عقوبة الإخفاق على AMAT مباشرةً.",
                "اذكر نتيجة Trace B (سعة 4): 50.00% لـ LRU مقابل 33.33% لـ FIFO.",
            ],
            "handoff": "«لتجربة كل هذه المكونات دون تجمّد الواجهة، يشرح زميلي عباده الراعوش استوديو التشغيل الحيّ.»",
            "numbers": [
                f"الثوابت الافتراضية: T_cache = {summary['cache_time']} دورة | T_ram = {summary['ram_time']} دورة",
                f"Trace A (سعة 4): {t_a_4['lru_hit_ratio']:.2f}% (AMAT = {t_a_4['lru_amat']:.2f} دورة)",
                f"Trace B (سعة 4): LRU {t_b_4['lru_hit_ratio']:.2f}% مقابل FIFO {t_b_4['fifo_hit_ratio']:.2f}%",
            ],
            "script": (
                "أنا اسماعيل ابراهيم الكوز، مسؤول عن محاكي الـ Cache في core/cache.py. "
                "نطبق Write-Through ونقارن LRU مقابل FIFO، ونحسب AMAT مباشرة مع منزلقات تفاعلية لزمن الكاش وRAM."
            ),
            "qas": [
                ("ما الفرق البرمجي الدقيق بين LRU وFIFO؟", "عند Cache Hit تحدّث LRU قيمة line.last_used = tick، بينما تُبقي FIFO قيمة inserted_at ثابتة وتطرد الأقدم دخولاً."),
                ("لماذا اخترتم Write-Through؟", "لإبقاء جدول RAM في تبويب المعالج مطابقاً تماماً لقيم أسطر الكاش طوال الشرح."),
            ],
            "formula": {
                "title": "معادلة متوسط زمن الوصول للذاكرة (AMAT)",
                "expr": "AMAT = T_cache + (Miss Rate × T_ram)",
                "arabic": "متوسط الزمن اللازم لقراءة أو كتابة كلمة في الذاكرة يساوي زمن الكاش مضافاً إليه احتمال الإخفاق مضروباً في عقوبة الوصول إلى RAM.",
                "symbols": [
                    ["T_cache", "زمن الوصول للكاش السريع (افتراضي: 1.0 دورة)"],
                    ["Miss Rate", "نسبة الإخفاق = Misses ÷ (Hits + Misses)"],
                    ["T_ram", "زمن عقوبة الإخفاق للرجوع إلى RAM (افتراضي: 20.0 دورة)"],
                    ["Write-Through", "تحديث متزامن للكاش وRAM معاً عند كل STORE"],
                ],
                "example": "Trace A (سعة 4): 1.0 + (4/22 × 20.0) = 1.0 + 3.64 = 4.64 دورة (بدل 20.0 دورة!).",
            },
        },
        5: {
            "tab_label": "Tab 05 — استوديو التشغيل وسارد الخطوات",
            "screenshot": WEB_SCREENSHOTS_DIR / "05_tab5_studio.png",
            "intro": {
                "def": "لوحة التشغيل التفاعلي الحيّ (ui/app.py وTab5Studio.tsx) مع منزلق السرعة وسارد الخطوات الملوّن.",
                "goal": "ضمان استجابة الواجهة (Ch.4 UI Responsiveness) أثناء التشغيل التلقائي وشرح كل دورة بالعربي.",
                "problem": "استخدام حلقات while الحاجزة يجمّد الواجهة ويمنع الطالب من إطلاق مقاطعات أثناء التشغيل.",
                "solution": "جدولة غير حاجزة (after() في Tkinter وsetInterval() في React) + شريط Step Narrator.",
                "tools": "Tkinter (ui/app.py) + React/Next.js (Tab5Studio.tsx)",
            },
            "demo_inputs": "افتح تبويبة (5. استوديو التشغيل) ← اضبط السرعة على 420ms ← اضغط «تشغيل تلقائي» ← وأثناء التشغيل اضغط زر «P1».",
            "demo_result": "يتوقف البرنامج مؤقتاً لخدمة مقاطعة Timer فوراً دون أي تجمّد في الشاشة ويُضاف سطر أحمر للسارد.",
            "steps": [
                "وضّح كيف يعطي كل نوع حدث لوناً مميزاً بالسارد (أزرق تنفيذ / وردي مقاطعة / أخضر IRET).",
                "شغّل النمط التلقائي وأطلق مقاطعة أثناء الحركة لإثبات عدم تجمّد الواجهة.",
                "قارن between after() في Tkinter وsetInterval() في المتصفح.",
                "أوضح مركزية StepReport لتحديث الشاشة كاملة بنفس اللحظة.",
            ],
            "handoff": "«ولتحليل سلاسل العناوين وتصدير الرسوم التفاعلية، يتابع زميلي أمين عطيات في التبويبة السادسة.»",
            "numbers": [
                "سرعة تشغيل مرنة من 100 إلى 1200 مللي ثانية",
                "تغطية كاملة لـ Ch. 4 UI Responsiveness عبر جدولة غير حاجزة",
                "واجهة داكنة متجاوبة على الكمبيوتر والموبايل بدون VPN",
            ],
            "script": (
                "أنا عباده عبدالله الراعوش، مسؤول عن الواجهة الرئيسية وسارد الخطوات الحيّ. "
                "تعتمد لوحتي على جدولة غير حاجزة (Ch.4) فتظل أزرار المقاطعات والسرعة فعالة لحظياً أثناء التشغيل التلقائي."
            ),
            "qas": [
                ("كيف تمنعون تجمّد الشاشة أثناء Run؟", "لا نستخدم while حاجزة؛ نستخدم after() في Tkinter وsetInterval() النظيف في React."),
                ("كيف تتزامن جميع البطاقات بعد كل دورة؟", "عبر كائن موحّد StepReport وحالة مركزية (refresh_all / useSimulatorState)."),
            ],
            "formula": {
                "title": "مبدأ الاستجابة غير الحاجزة (UI Responsiveness)",
                "expr": "RunLoop = NonBlockingSchedule(step(), interval_ms)",
                "arabic": "تقسيم التنفيذ لدورة واحدة في كل فاصل زمني يترك خيط الواجهة حراً لمعالجة نقرات المستخدم وتحديث الرسوم لحظياً.",
                "symbols": [
                    ["after(ms)", "جدولة غير حاجزة في النسخة المكتبية Tkinter"],
                    ["setInterval()", "جدولة غير حاجزة في واجهة React التفاعلية"],
                    ["StepReport", "بنية موحّدة تغذي السارد والألوان والجدول معاً"],
                    ["activePaths", "تحديد الأسلاك المتوهّجة في المخطط المعماري"],
                ],
                "example": "عند interval=420ms يتنفّذ 2.38 دورة/ثانية مع استجابة فورية لنقر IRQ P1.",
            },
        },
        6: {
            "tab_label": "Tab 06 — مختبر التتبع وRecharts وCSV",
            "screenshot": WEB_SCREENSHOTS_DIR / "06_tab6_tracelab.png",
            "intro": {
                "def": "مختبر مقارنة سلاسل العناوين المخصّصة (Trace Mode) مع رسوم Recharts التفاعلية ورفع/تنزيل CSV.",
                "goal": "تحويل أرقام الكاش إلى مقارنة بصرية قابلة للتجربة المباشرة وتصديرها للتحليل في Excel.",
                "problem": "صعوبة قراءة جداول المقارنة النصية واختبار سلاسل طويلة يدوياً.",
                "solution": "مخططا أعمدة تفاعليان بـ Tooltip زجاجي عربي + دعم /api/benchmarks مع بديل محلي فوري.",
                "tools": "Recharts + Next.js API + CSV (Tab6TraceLab.tsx & ui/cache_tab.py)",
            },
            "demo_inputs": "افتح تبويبة (6. مختبر التتبع) ← اضغط «Trace B (Thrashing 12)» ← ثم اضغط «شغّل المقارنة» و«تنزيل CSV».",
            "demo_result": "تظهر أعمدة LRU (50%) مقابل FIFO (33.33%) عند السعة 4، مع AMAT (11.0 مقابل 14.33) وتنزيل CSV سليم.",
            "steps": [
                "اضغط القوالب السريعة (Trace A ثم Trace B ثم Trace C) وقارن الارتفاعات.",
                "مرّر المؤشر فوق العمود لإظهار الـ Tooltip الزجاجي العربي.",
                "جرّب رفع ملف CSV أو تنزيل النتيجة لإثبات التكامل العملي.",
                "اذكر آلية الحماية من Failed to fetch بالمحرك المحلي الاحتياطي.",
            ],
            "handoff": "«ولإثبات موثوقية كل هذه النتائج بالأرقام والاختبارات الآلية، يختتم زميلي رسول الخزاعله بالتبويبة السابعة.»",
            "numbers": [
                f"Trace A (سعة 4): Hit Ratio = {t_a_4['lru_hit_ratio']:.2f}% وAMAT = {t_a_4['lru_amat']:.2f} دورة",
                "مقارنة تلقائية عبر السعات (2، 4، 8) وتصدير CSV بترميز UTF-8-SIG",
                "اتصال Same-Origin مع /api/benchmarks وبديل محلي فوري عند انقطاع الشبكة",
            ],
            "script": (
                "أنا امين عبدالمنعم عطيات، مسؤول عن مختبر Trace Mode والرسوم التفاعلية وتصدير CSV. "
                "يمكن لأي مستخدم إدخال سلسلته أو رفع ملف CSV ومقارنة LRU وFIFO فوراً مع رسوم Recharts."
            ),
            "qas": [
                ("كيف تمنعون خطأ Failed to fetch أثناء المناقشة؟", "نعتمد Same-Origin /api/benchmarks مع إعادة محاولة تلقائية وبديل محلي فوري بنفس محرك TypeScript."),
                ("ما فائدة UTF-8-SIG عند تصدير CSV؟", "يضمن فتح الملف مباشرةً داخل Excel مع عرض النصوص والأرقام بشكل سليم."),
            ],
            "formula": {
                "title": "معادلة نسبة الإصابة في الذاكرة المخبئية",
                "expr": "Hit Ratio (%) = (Hits ÷ (Hits + Misses)) × 100",
                "arabic": "تقيس نسبة العمليات التي وجدت بياناتها فوراً داخل الكاش السريع دون الحاجة للرجوع للذاكرة الرئيسية.",
                "symbols": [
                    ["Hits", "عدد مرات العثور على العنوان المطلوب داخل الكاش"],
                    ["Misses", "عدد مرات الإخفاق والاضطرار للجلب من RAM"],
                    ["CSV BOM", "علامة \\uFEFF لضمان قراءة عربية سليمة في Excel"],
                    ["Fallback", "حساب محلي فوري إذا تأخر أو انقطع الخادم"],
                ],
                "example": "Trace B (Cap 4): LRU = 6/12 = 50.00% | FIFO = 4/12 = 33.33%.",
            },
        },
        7: {
            "tab_label": "Tab 07 — دراسة الحالة والاختبارات والمنهج",
            "screenshot": WEB_SCREENSHOTS_DIR / "07_tab7_tests_syllabus.png",
            "intro": {
                "def": "مركز التحقق العلمي الذي يجمع نتائج Trace A/B/C المعتمدة وحزمة 14 اختباراً آلياً وربط الفصول (Ch. 1–7).",
                "goal": "إثبات صحة كل رقم في التقارير والعرض بدليل برمجي قابل لإعادة التشغيل.",
                "problem": "احتمال ظهور تناقض بين الأرقام النظرية والمخرجات الفعلية للكود.",
                "solution": "مصدر حقيقة واحد (benchmark_summary.json) + 14 اختبار unittest ناجحة 100%.",
                "tools": "Python unittest + run_experiments.py + Tab7CaseStudyTests.tsx",
            },
            "demo_inputs": "افتح تبويبة (7. الاختبارات والمنهج) ← بدّل بين Trace A وB وC ← افتح قائمة Ch. 1–7 أسفل الشاشة.",
            "demo_result": "تظهر مصفوفة 14/14 اختباراً ناجحاً باللون الأخضر مع تطابق أرقام Trace A/B/C وتغطية الفصول 1–7.",
            "steps": [
                "اعرض عداد 14/14 اختباراً آلياً ناجحاً (CPU، Interrupts، Cache، System).",
                "قارن Trace A (81.82% متساويتان) مع Trace B (50.00% مقابل 33.33%) وTrace C (56.25% مقابل 46.88%).",
                "افتح فصلين من قائمة Ch. 1–7 (مثلاً Ch. 1 وCh. 6) لإظهار العمق المنهجي.",
                "اختم بالانتقال للشريحة 16 لعرض رمز QR للرابط الحي.",
            ],
            "handoff": "«بهذا نكون قد أنهينا عرض أجزاء المشروع السبعة، ونترك المجال لأسئلتكم وتجربة المحاكي عبر رمز QR في الشريحة الأخيرة.»",
            "numbers": [
                f"{ut_total}/{ut_total} اختبارات unittest ناجحة بنسبة 100%",
                f"Trace B (سعة 4): LRU = {t_b_4['lru_hit_ratio']:.2f}% مقابل FIFO = {t_b_4['fifo_hit_ratio']:.2f}%",
                f"Trace C (سعة 8): LRU = {t_c_8['lru_hit_ratio']:.2f}% مقابل FIFO = {t_c_8['fifo_hit_ratio']:.2f}%",
            ],
            "script": (
                f"أنا رسول ابراهيم الخزاعله، مسؤول عن الاختبارات الآلية ({ut_total}/{ut_total} ناجحة) ودراسة الحالة المقارنة وربط الفصول 1–7. "
                "جميع الأرقام في الموقع والتقرير والعرض مولّدة مباشرةً من الكود الفعلي."
            ),
            "qas": [
                ("لماذا تساوت LRU وFIFO في Trace A؟", "لأن مجموعة العمل 3 عناوين فقط [10, 11, 12] فتتسع لها 4 سطور بدون طرد، فتحقق السياستان 81.82%."),
                ("كيف تضمنون عدم فبركة أي رقم؟", "ملف benchmark_summary.json يُولَّد برمجياً عبر run_experiments.py وتقرأه كل التقارير والعروض."),
            ],
            "formula": {
                "title": "معامل التسريع الناتج عن الذاكرة المخبئية (Speedup)",
                "expr": "Speedup = T_ram ÷ AMAT_cache",
                "arabic": "يقيس كم مرة أصبح الوصول المتوسط إلى الذاكرة أسرع بعد إضافة طبقة الذاكرة المخبئية مقارنة بالوصول المباشر لـ RAM.",
                "symbols": [
                    ["T_ram", "زمن الوصول الأساسي بدون كاش (20.0 دورة)"],
                    ["AMAT_cache", "متوسط زمن الوصول الفعلي بوجود الكاش"],
                    ["14 / 14", "عدد الاختبارات الآلية الناجحة في مجلد tests/"],
                    ["Ch. 1–7", "عدد الفصول الدراسية المرتبطة فعلياً داخل الكود"],
                ],
                "example": "Trace A (سعة 4): Speedup = 20.0 ÷ 4.64 = 4.31× أسرع من RAM.",
            },
        },
    }


def _build_master_guide(summary: dict, out_dir: Path) -> Path:
    path = out_dir / "00_الملخص_الشامل_للمشروع_للدراسة_لكل_الفريق.docx"
    doc = create_rtl_document(header_title="الملخص الشامل للدراسة والمناقشة — لجميع أعضاء الفريق السبعة")

    p_t = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
    add_rtl_run(p_t, "الملخص الشامل للمشروع للدراسة لكل الفريق", bold=True, size=17, color=NAVY)
    p_s = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
    add_rtl_run(p_s, f"{COURSE_INFO['course_name']} ({COURSE_INFO['course_code']}) — إشراف {COURSE_INFO['instructor']}", bold=True, size=11, color=SLATE_MUTED)

    add_callout_box(
        doc,
        "1. فكرة المشروع والتقنيات (3 أدوات فقط):",
        (
            "«مشروعنا محاكي تفاعلي لتنظيم أنظمة الحاسوب يدمج المعالج (Mini ISA من 9 تعليمات)، المقاطعات (IVT وأولويات P1>P2>P3 ومفتاح Ch.6)، "
            "والكاش (Write-Through، LRU مقابل FIFO، وAMAT).»\n"
            f"التقنيات المعتمدة: (1) نواة Python + TypeScript، (2) واجهة Next.js + React + Tailwind + Recharts، (3) استضافة Render بدون VPN:\n{RENDER_URL}"
        ),
    )

    t_a_4 = next(r for r in summary["traces"]["trace_a"]["main_caps"] if r["capacity"] == 4)
    t_b_4 = next(r for r in summary["traces"]["trace_b"]["main_caps"] if r["capacity"] == 4)
    t_c_8 = next(r for r in summary["traces"]["trace_c"]["main_caps"] if r["capacity"] == 8)
    ut_total = summary["unittest"]["total_tests"]

    add_section_heading(doc, "2. جدول أهم الأرقام والمفاهيم الأساسية للحفظ")
    key_rows = [
        ["تعليمات Mini ISA وRAM", "9 تعليمات (MOV, LOAD, STORE, ADD, SUB, JMP, JZ, NOP, HALT) + 64 عنوان RAM"],
        ["السجلات والأعلام + النمط", "ACC, R0–R3, PC, IR + أعلام Z، N، HALT، وعلم النمط MODE (1=User, 0=Kernel — Ch.1)"],
        ["الأولويات في جدول IVT", "Timer (IRQ 0, P1 الأعلى) ← Disk I/O (IRQ 1, P2) ← Keyboard (IRQ 2, P3)"],
        ["تعطيل المقاطعات (Ch.6)", "مفتاح Interrupts Enabled لتأجيل IRQs أثناء المقطع الحرج"],
        ["ثوابت الزمن لحساب AMAT", f"T_cache = {summary['cache_time']} دورة | T_ram = {summary['ram_time']} دورة"],
        ["نتيجة Trace A (سعة 4)", f"Hit Ratio = {t_a_4['lru_hit_ratio']:.2f}% (18/22) | AMAT = {t_a_4['lru_amat']:.2f} دورة (تسريع 4.31×)"],
        ["نتيجة Trace B (سعة 4)", f"LRU = {t_b_4['lru_hit_ratio']:.2f}% (AMAT {t_b_4['lru_amat']:.2f}) مقابل FIFO = {t_b_4['fifo_hit_ratio']:.2f}% (AMAT {t_b_4['fifo_amat']:.2f})"],
        ["نتيجة Trace C (سعة 8)", f"LRU = {t_c_8['lru_hit_ratio']:.2f}% (AMAT {t_c_8['lru_amat']:.2f}) مقابل FIFO = {t_c_8['fifo_hit_ratio']:.2f}% (AMAT {t_c_8['fifo_amat']:.2f})"],
        ["الاختبارات الآلية (unittest)", f"نجاح {ut_total}/{ut_total} اختباراً بنسبة 100%"],
    ]
    add_styled_table(doc, ["المفهوم / المؤشر", "القيمة الدقيقة المعتمدة"], key_rows, col_widths_cm=[5.5, 11.5])

    add_section_heading(doc, "3. ربط فصول المنهج السبعة (Chapters 1–7)")
    add_styled_table(
        doc,
        ["الفصل الدراسي", "الفكرة الأساسية في الشرائح", "التجسيد داخل مشروعنا"],
        [[ch, concept, impl] for ch, concept, impl in SYLLABUS_CHAPTERS_MAPPING],
        col_widths_cm=[3.8, 6.4, 6.8],
        font_size=8.4,
    )

    add_section_heading(doc, "4. ترتيب الفريق والتبويبات (1 ← 7)")
    add_styled_table(
        doc,
        ["#", "الطالب", "الرقم الجامعي", "الشرائح", "ملف الكود الرئيسي", "المسؤولية"],
        [[str(m["order"]), m["name"], m["student_id"], f"{m['slides'][0]}–{m['slides'][1]}", m["owned_files"][0], m["role"]] for m in TEAM_MEMBERS],
        col_widths_cm=[0.8, 3.8, 2.0, 1.5, 4.1, 4.8],
        center_cols={0, 2, 3},
        font_size=8.3,
    )

    doc.save(path)
    print("Generated:", path)
    return path


def _build_combined_roles_guide(specifics: dict[int, dict], out_dir: Path) -> Path:
    path = out_dir / "دليل_أدوار_المناقشة_الكامل_للفريق.docx"
    doc = create_rtl_document(header_title="دليل أدوار المناقشة الكامل للفريق — نظم التشغيل")

    p_t = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    add_rtl_run(p_t, "دليل أدوار المناقشة الكامل لجميع أعضاء الفريق (1 ← 7)", bold=True, size=17, color=NAVY)

    for m in TEAM_MEMBERS:
        sp = specifics[m["order"]]
        add_section_heading(doc, f"{m['order']}. {m['name']} ({m['student_id']}) — {sp['tab_label']}")
        add_ar_bullet(doc, "الشرائح المسندة:", f"شريحة {m['slides'][0]} و{m['slides'][1]}")
        add_ar_bullet(doc, "التطبيق العملي:", sp["demo_inputs"])
        add_callout_box(doc, "نص العرض السريع:", sp["script"])
        add_ar_bullet(doc, "جملة التسليم:", sp["handoff"])

    doc.save(path)
    print("Generated:", path)
    return path


def _build_single_student_card(member: dict, sp: dict, out_dir: Path) -> Path:
    """Mobile-optimized 6-part RTL defense card aligned strictly with Tab 1..7."""
    path = out_dir / member["card_filename"]
    doc = create_rtl_document(header_title=f"بطاقة موبايل: {member['name']} — {sp['tab_label']}")

    # Header Banner
    p_t = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_rtl_run(p_t, sp["tab_label"], bold=True, size=15, color=CYAN_DARK)
    p_name = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_rtl_run(p_name, f"{member['name']}  |  {member['student_id']}  |  شرائح {member['slides'][0]}–{member['slides'][1]}", bold=True, size=12, color=NAVY)

    # 1. Intro & Definition Table
    add_section_heading(doc, "1. مقدمة وتعريف الجزئية")
    intro = sp["intro"]
    add_styled_table(
        doc,
        ["البند", "الشرح المختصر"],
        [
            ["تعريف الجزئية", intro["def"]],
            ["الهدف", intro["goal"]],
            ["المشكلة", intro["problem"]],
            ["الحل", intro["solution"]],
            ["ماذا نستخدم", intro["tools"]],
        ],
        col_widths_cm=[4.0, 13.0],
        font_size=9.5,
    )

    # 2. Real Web Screenshot
    add_section_heading(doc, "2. صورة شاشتك الحقيقية من الموقع")
    shot: Path = sp["screenshot"]
    if shot.exists():
        add_captioned_image(doc, shot, f"واجهة {sp['tab_label']} في منصة Obsidian Dark Glass", width_inches=6.3)
    else:
        add_callout_box(doc, "ملاحظة:", f"لم يتم العثور على الصورة {shot.name} — افتح الرابط الحي: {RENDER_URL}")

    # 3. Interactive Practical Demo Box
    add_section_heading(doc, "3. صندوق التطبيق العملي التفاعلي أمام الدكتورة")
    add_callout_box(
        doc,
        "المدخلات الدقيقة والنتيجة الفورية:",
        f"• ماذا تفعل: {sp['demo_inputs']}\n• النتيجة المتوقعة فوراً: {sp['demo_result']}",
        bg_hex="ECFDF5",
        border_hex="059669",
    )

    # 4. Step-by-Step + Handoff Sentence
    add_section_heading(doc, "4. خطوات الشرح (Step-by-Step) وجملة التسليم")
    for i, step_txt in enumerate(sp["steps"], 1):
        add_ar_bullet(doc, f"الخطوة {i}:", step_txt, size=10)
    add_callout_box(doc, "جملة التسليم للزميل التالي:", sp["handoff"], bg_hex="EFF6FF", border_hex="1D4ED8")

    # 5. Expected Q&A
    add_section_heading(doc, "5. أسئلة متوقعة وإجاباتها القصيرة")
    for idx, (q, a) in enumerate(sp["qas"], 1):
        add_callout_box(doc, f"س{idx}: {q}", f"ج: {a}", bg_hex="F8FAFC", border_hex="334155")

    # 6. Dedicated Enlarged Formula / Concept Page
    p_brk = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    p_brk.paragraph_format.page_break_before = True
    fm = sp["formula"]
    add_rtl_run(p_brk, "6. الصفحة المستقلة للقانون / المفهوم الأساسي", bold=True, size=15, color=CYAN_DARK)

    p_ft = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=10)
    add_rtl_run(p_ft, fm["title"], bold=True, size=14, color=NAVY)

    add_callout_box(doc, "الصيغة العامة:", fm["expr"], bg_hex="FEF3C7", border_hex="D97706")

    p_ar = add_ar_paragraph(doc, "", space_before=8, space_after=8)
    add_rtl_run(p_ar, "التعريب والشرح المبسط: ", bold=True, size=11.5, color=NAVY)
    add_rtl_run(p_ar, fm["arabic"], size=11.5, color=SLATE_DARK)

    add_section_heading(doc, "جدول دلالات الرموز")
    add_styled_table(
        doc,
        ["الرمز", "المعنى في المشروع"],
        fm["symbols"],
        col_widths_cm=[4.5, 12.5],
        font_size=10.5,
    )

    add_callout_box(doc, "مثال عملي بالأرقام المعتمدة:", fm["example"], bg_hex="ECFDF5", border_hex="059669")

    p_foot = add_ar_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=14)
    add_rtl_run(p_foot, f"ملف الكود الرئيسي: {', '.join(member['owned_files'])}", bold=False, size=9, color=SLATE_MUTED)

    doc.save(path)
    print("Generated:", path)
    return path


def build_team_cards() -> list[Path]:
    summary = load_benchmark_summary()
    out_dir = SUBMISSION_DIR / "team_cards_word"
    out_dir.mkdir(parents=True, exist_ok=True)
    specifics = _student_specific_content(summary)

    paths: list[Path] = []
    paths.append(_build_master_guide(summary, out_dir))
    paths.append(_build_combined_roles_guide(specifics, out_dir))
    for member in TEAM_MEMBERS:
        paths.append(_build_single_student_card(member, specifics[member["order"]], out_dir))
    return paths


if __name__ == "__main__":
    build_team_cards()
