"""Centralized course, team, and benchmark-data metadata for all project deliverables."""

from __future__ import annotations

import json
from pathlib import Path

SIM_ROOT = Path(__file__).resolve().parent.parent
CORE_DATA_ROOT = SIM_ROOT.parent
PROJECT_ROOT = CORE_DATA_ROOT.parent
SUBMISSION_DIR = PROJECT_ROOT / "01_Presentation_and_Submission"
ARCHIVE_DIR = PROJECT_ROOT / "03_Course_Templates_Archive"
OUTPUTS_DIR = CORE_DATA_ROOT / "outputs"
ASSETS_DIR = OUTPUTS_DIR / "assets"
DATA_DIR = OUTPUTS_DIR / "data"
CHARTS_DIR = OUTPUTS_DIR / "charts"
SCREENSHOTS_DIR = OUTPUTS_DIR / "screenshots"
WEB_SCREENSHOTS_DIR = SCREENSHOTS_DIR / "web"
SUMMARY_JSON = DATA_DIR / "benchmark_summary.json"
RENDER_URL = "https://os-organization-simulator.onrender.com"
QR_PATH = ASSETS_DIR / "render_qr.png"

UNIVERSITY_INFO = {
    "university_en": "Jerash University",
    "university_ar": "جامعة جرش",
    "faculty_en": "Faculty of Computer Science and Information Technology",
    "faculty_short_en": "Faculty of IT",
    "faculty_ar": "كلية تكنولوجيا المعلومات",
    "department_en": "Department of Computer Science",
    "department_short_en": "Computer Science",
    "department_ar": "قسم علم الحاسوب",
    "course_en": "10014102612: Operating Systems",
    "course_short_ar": "نظم التشغيل",
    "course_code": "10014102612",
    "instructor_en": "Dr. Majd Mohammad Al-Hawamdeh",
    "instructor_ar": "د. مجد محمد الحوامدة",
    "section_en": "2 (Blended)",
    "section_short_ar": "شعبة (2) (مدمج) / ح ث (9.3-11)",
    "semester_en": "First Semester",
    "semester_ar": "الفصل الأول",
    "academic_year": "2026 / 2027",
    "group_en": "Group #01 (Section 2)",
    "submission_date_en": "November 29, 2026",
    "submission_date_ar": "29 / 11 / 2026",
    "logo_path": ASSETS_DIR / "jerash_logo.png",
}

COURSE_INFO = {
    "course_name": "نظم التشغيل (Operating Systems)",
    "course_code": "10014102612",
    "instructor": "د. مجد محمد الحوامدة",
    "section": "شعبة (2) (مدمج) / ح ث (9.3-11)",
    "project_title_ar": "محاكي تفاعلي لتنظيم أنظمة الحاسوب: المعالج، نظام المقاطعات، والتسلسل الهرمي للذاكرة المخبئية",
    "project_title_en": "Computer System Organization Simulator (CPU, Interrupts & Cache Hierarchy)",
    "topic": "القسم الأول من مقترحات المشاريع: 1. تنظيم أنظمة الحاسوب (Computer System Organization)",
}

# IMPORTANT: Always keep Omar Ibrahim Mohammad Al-Otoom (#1) and Ali Hasan Mohammad Al-Otoom (#2) first!
TEAM_MEMBERS: list[dict] = [
    {
        "order": 1,
        "name": "عمر ابراهيم محمد العتوم",
        "name_en": "Omar Ibrahim Mohammad Al-Otoom",
        "initials": "O. Al-Otoom",
        "student_id": "232414",
        "card_filename": "01_عمر_ابراهيم_العتوم.docx",
        "role": "هندسة النظام والربط المتكامل + تنسيق المشروع والمراجعة النهائية",
        "role_en": "System Architecture, core/system.py & Team Coordination",
        "contribution_pct": 16,
        "owned_files": ["02_Core_Code_and_Data/os_org_simulator/core/system.py", "02_Core_Code_and_Data/os_org_simulator/main.py", "frontend/src/components/tabs/Tab1Architecture.tsx"],
        "key_symbols": "ComputerSystem, StepReport, step(), _on_memory_read(), _on_memory_write()",
        "slides": [2, 3],
        "slide_titles": [
            "المشكلة والأهداف والارتباط بالفصل الأول",
            "المعمارية الموحدة وطبقة الربط (core/system.py)",
        ],
    },
    {
        "order": 2,
        "name": "علي حسن محمد عتوم",
        "name_en": "Ali Hasan Mohammad Al-Otoom",
        "initials": "A. Al-Otoom",
        "student_id": "242038",
        "card_filename": "02_علي_حسن_عتوم.docx",
        "role": "محرك المعالج ودورة Fetch-Decode-Execute ومجموعة Mini ISA + البرامج النموذجية",
        "role_en": "CPU Engine (core/cpu.py), Mini ISA & Preset Programs",
        "contribution_pct": 14,
        "owned_files": ["02_Core_Code_and_Data/os_org_simulator/core/cpu.py", "frontend/src/components/tabs/Tab2Cpu.tsx"],
        "key_symbols": "CPU, Instruction, PRESET_PROGRAMS, load_program(), step(), snapshot_context(), restore_context()",
        "slides": [4, 5],
        "slide_titles": [
            "محاكي المعالج ودورة Fetch-Decode-Execute",
            "مجموعة تعليمات Mini ISA والبرامج النموذجية",
        ],
    },
    {
        "order": 3,
        "name": "عبدالرحمن منير محمد عضيبات",
        "name_en": "Abdulrahman Muneer Mohammad Odaibat",
        "initials": "A. Odaibat",
        "student_id": "230565",
        "card_filename": "03_عبدالرحمن_منير_عضيبات.docx",
        "role": "محرك المقاطعات وجدول IVT والأولويات وحفظ/استرجاع السياق عبر Stack",
        "role_en": "Interrupt Controller, IVT, Stack & Ch. 6 Mask (core/interrupts.py)",
        "contribution_pct": 14,
        "owned_files": ["02_Core_Code_and_Data/os_org_simulator/core/interrupts.py", "frontend/src/components/tabs/Tab3Interrupts.tsx"],
        "key_symbols": "InterruptController, InterruptRequest, IVT_ENTRIES, trigger(), accept_next(), finish_isr()",
        "slides": [6, 7],
        "slide_titles": [
            "نظام المقاطعات وجدول المتجهات (IVT) والأجهزة الافتراضية",
            "الأولويات وحفظ السياق عبر Stack وتسلسل التنفيذ",
        ],
    },
    {
        "order": 4,
        "name": "اسماعيل ابراهيم سليمان الكوز",
        "name_en": "Ismail Ibrahim Sulaiman Al-Kouz",
        "initials": "I. Al-Kouz",
        "student_id": "230606",
        "card_filename": "04_اسماعيل_ابراهيم_الكوز.docx",
        "role": "محاكي الذاكرة المخبئية (Cache) وسياستي LRU وFIFO وحساب Hit Ratio وAMAT",
        "role_en": "Cache Hierarchy, LRU vs FIFO & AMAT Engine (core/cache.py)",
        "contribution_pct": 14,
        "owned_files": ["02_Core_Code_and_Data/os_org_simulator/core/cache.py", "frontend/src/components/tabs/Tab4Cache.tsx"],
        "key_symbols": "CacheSimulator, CacheLine, CacheAccessResult, access(), run_trace(), compare_policies(), amat",
        "slides": [8, 9],
        "slide_titles": [
            "التسلسل الهرمي للتخزين ومحاكي الـ Cache (Write-Through)",
            "سياستا الاستبدال (LRU مقابل FIFO) ومعادلة AMAT",
        ],
    },
    {
        "order": 5,
        "name": "عباده عبدالله يوسف الراعوش",
        "name_en": "Obada Abdullah Yousef Al-Raoush",
        "initials": "O. Al-Raoush",
        "student_id": "230762",
        "card_filename": "05_عباده_عبدالله_الراعوش.docx",
        "role": "الواجهة الرسومية الرئيسية والمخطط المعماري الحي ولوحتي المعالج والمقاطعات",
        "role_en": "Tkinter Desktop GUI, Live Bus Diagram, CPU & Interrupts Tabs",
        "contribution_pct": 14,
        "owned_files": [
            "02_Core_Code_and_Data/os_org_simulator/ui/app.py",
            "02_Core_Code_and_Data/os_org_simulator/ui/diagram.py",
            "02_Core_Code_and_Data/os_org_simulator/ui/cpu_tab.py",
            "02_Core_Code_and_Data/os_org_simulator/ui/interrupts_tab.py",
            "frontend/src/components/tabs/Tab5Studio.tsx",
        ],
        "key_symbols": "OSSimulatorApp, ArchitectureDiagram, CPUTab, InterruptsTab, COLORS",
        "slides": [10, 11],
        "slide_titles": [
            "الواجهة الرسومية (Tkinter) والمخطط المعماري الحي",
            "استعراض لوحتي المعالج والذاكرة والمقاطعات والأجهزة",
        ],
    },
    {
        "order": 6,
        "name": "امين عبدالمنعم احمد عطيات",
        "name_en": "Ameen Abdulmonem Ahmad Attiyat",
        "initials": "A. Attiyat",
        "student_id": "240343",
        "card_filename": "06_امين_عبدالمنعم_عطيات.docx",
        "role": "لوحة الذاكرة المخبئية ورسوم Matplotlib وتصدير CSV + التقرير الفني",
        "role_en": "Cache UI Panel, Matplotlib Charts, CSV Export & Technical Report",
        "contribution_pct": 14,
        "owned_files": [
            "02_Core_Code_and_Data/os_org_simulator/ui/cache_tab.py",
            "frontend/src/components/tabs/Tab6TraceLab.tsx",
            "02_Core_Code_and_Data/os_org_simulator/generators/build_final_report.py",
        ],
        "key_symbols": "CacheTab, _draw_matplotlib_chart(), _on_export_csv(), _on_compare()",
        "slides": [12, 13],
        "slide_titles": [
            "لوحة الذاكرة المخبئية ورسوم Matplotlib وتصدير CSV",
            "تحليل زمن الوصول (AMAT) ومؤشرات الأداء في التقرير الفني",
        ],
    },
    {
        "order": 7,
        "name": "رسول ابراهيم محمد الخزاعله",
        "name_en": "Rasool Ibrahim Mohammad Al-Khazaaleh",
        "initials": "R. Al-Khazaaleh",
        "student_id": "242653",
        "card_filename": "07_رسول_ابراهيم_الخزاعله.docx",
        "role": "الاختبارات الآلية (tests/) + دراسة حالة مقارنة LRU مقابل FIFO + العرض التقديمي",
        "role_en": "Automated Test Suite (14/14), Benchmark Case Study & Slides",
        "contribution_pct": 14,
        "owned_files": [
            "02_Core_Code_and_Data/os_org_simulator/tests/test_cpu.py",
            "02_Core_Code_and_Data/os_org_simulator/tests/test_interrupts.py",
            "02_Core_Code_and_Data/os_org_simulator/tests/test_cache.py",
            "02_Core_Code_and_Data/os_org_simulator/tests/test_system.py",
            "02_Core_Code_and_Data/os_org_simulator/run_experiments.py",
            "frontend/src/components/tabs/Tab7CaseStudyTests.tsx",
        ],
        "key_symbols": "TestCPU, TestInterruptController, TestCacheSimulator, TestComputerSystem",
        "slides": [14, 15],
        "slide_titles": [
            "دراسة الحالة المقارنة: LRU مقابل FIFO عبر السعات (2، 4، 8)",
            "الاختبارات الآلية (unittest) والتحقق من جودة النظام",
        ],
    },
]

LECTURE_SLIDES_MAPPING: list[tuple[str, str, str]] = [
    (
        "الشريحة 2: Computer System Structure (Layer Model)",
        "توضيح دور نظام التشغيل كوسيط بين المستخدم/التطبيق والعتاد المادي.",
        "تمثيل واضح عبر تبويبات الواجهة (التطبيق) المتصلة بمحرك النظام والعتاد الافتراضي.",
    ),
    (
        "الشريحة 3: Computer System Organization (Common Bus & I/O)",
        "ربط المعالج ومتحكمات الأجهزة والذاكرة عبر ناقل مشترك وعملها بالتزامن.",
        "المخطط المعماري الحي (I/O ⇄ CPU ⇄ Cache ⇄ RAM) وجدول الأجهزة الافتراضية وIVT.",
    ),
    (
        "الشريحة 4: Storage Hierarchy",
        "تفاوت طبقات التخزين في السرعة والتكلفة والبقاء، وحفظ المحلية في Cache السريعة.",
        "دمج Cache المخبئية (T_cache=1) أمام RAM (T_ram=20) وحساب AMAT وHit Ratio.",
    ),
    (
        "الشريحة 5: How a Modern Computer Works",
        "دورة جلب التعليمات وتنفيذها في السجلات، تسريع الـ Cache، ومقاطعات الأجهزة.",
        "دورة Fetch-Decode-Execute في CPU، تمرير LOAD/STORE عبر Cache، ومقاطعات IRQ/IRET.",
    ),
]

SYLLABUS_CHAPTERS_MAPPING: list[tuple[str, str, str]] = [
    (
        "Ch. 1: Introduction (المحور الأساسي)",
        "الشرائح 8–9، 14–17، 21–27، 35–39: مكوّنات النظام الـ4، الناقل المشترك، جدول المقاطعات IVT، هرم التخزين (Registers/Cache/RAM)، والتشغيل ثنائي النمط mode_bit (0=Kernel, 1=User).",
        "نواة المحاكي كاملة: المخطط الحي (I/O⇄CPU⇄Cache⇄RAM)، جدول IVT، علم MODE (USER=1 / KERNEL=0) في CPU وSystem، ومعادلة AMAT (T_cache=1 مقابل T_ram=20).",
    ),
    (
        "Ch. 2: Operating-System Structures",
        "الشرائح 3–8، 12، 33–34، 40: خدمات النظام (GUI، تنفيذ البرامج، عمليات I/O، كشف الأخطاء، المحاسبة Accounting)، مزيج Assembly مع لغات عالية، والتصميم الطبقي Layered Approach.",
        "فصل الطبقات (core/ العتاد ← core/system.py المنسّق ← ui/ الواجهة)، مُجمّع Mini ISA بـ Assembly مع محاكي Python، كشف الأخطاء البرمجي، وتتبّع الدورات وStep Narrator.",
    ),
    (
        "Ch. 3: Processes",
        "الشرائح 3، 6–10، 12–13، 20: الفرق بين البرنامج الخامل والعملية النشطة، أقسام الذاكرة (Text/Data/Stack)، كتلة التحكم PCB وتبديل السياق Context Switch، وحالات العملية.",
        "تحويل نص المحرر الخامل إلى عملية نشطة في الذاكرة (instructions=Text، #DATA=Data، interrupts.stack=Stack)، وحفظ/استعادة السياق في snapshot_context() كما في PCB.",
    ),
    (
        "Ch. 4: Threads",
        "الشرائح 3–4، 8، 19: سياق الخيط (PC + Register Set + Stack)، استجابة الواجهة الرسومية UI Responsiveness، وروتينات النواة لإدارة الأجهزة والمقاطعات.",
        "حفظ السياق الدقيق (PC + Registers + FLAGS) على المكدس، واستخدام حلقة Tkinter غير الحاجزة after() لضمان عدم تجمّد الواجهة أثناء Run واستقبال المقاطعات.",
    ),
    (
        "Ch. 5: CPU Scheduling",
        "الشرائح 6، 13، 87: دورات CPU-I/O Burst، وظيفة الموزّع Dispatcher (تبديل السياق + العودة لنمط User Mode + القفز إلى PC)، واتفاقية الأولوية (الرقم الأصغر = الأعلى أولوية).",
        "دورة IRET تجسّد عمل Dispatcher بالعودة إلى MODE=1 (USER) وPC المحفوظ، كما يتطابق فرز المقاطعات (P1 Timer > P2 Disk > P3 Keyboard) مع قاعدة الأولوية الصغرى في الكتاب.",
    ),
    (
        "Ch. 6: Process Synchronization",
        "الشرائح 29–31، 38، 57–65: حالة السباق Race Condition وتفكك counter++ إلى LOAD→ADD→STORE، والحل العتادي للمقطع الحرج عبر تعطيل المقاطعات Disable Interrupts.",
        "تطبيق حل Disable Interrupts مباشرة عبر مفتاح 'Interrupts Enabled (Ch.6 Critical-Section Mask)' في لوحة المقاطعات وinterrupts_enabled لتأجيل IRQ بأمان حتى انتهاء المقطع الحرج.",
    ),
    (
        "Ch. 7: Deadlocks",
        "الشرائح 6–10، 47–48: الموارد القابلة لإعادة الاستخدام (CPU/RAM/Cache) مقابل المستهلكة (Interrupts/I/O)، قابلية الاستحواذ (Preemptable: السجلات)، وكسر الانتظار الدائري بالترتيب الكلي.",
        "دعم مقاطعة السجلات واستعادتها دون ضياع (Preemptable Resources)، واعتماد ترتيب أولويات صارم (P1 < P2 < P3) يضمن خلو خدمة المقاطعات من التوقف الدائري (Deadlock-Free).",
    ),
]

STORAGE_LEVELS_CH1: list[list[str]] = [
    ["1. Registers (السجلات)", "< 1 KB", "Custom Memory / SRAM", "0.25 – 0.5 ns", "Compiler / CPU (PC, IR, ACC, R0–R3)"],
    ["2. Cache (الذاكرة المخبئية)", "< 16 MB", "On-chip / Fast SRAM", "0.5 – 25 ns", "Hardware (محاكينا: T_cache = 1.0 دورة)"],
    ["3. Main Memory (RAM)", "< 64 GB", "DRAM", "80 – 250 ns", "Operating System (محاكينا: T_ram = 20.0 دورة)"],
    ["4. Solid-State Disk (SSD)", "< 1 TB", "Flash / Non-volatile", "25,000 – 50,000 ns", "Operating System (تخزين ثانوي غير متطاير)"],
    ["5. Magnetic Disk (HDD)", "< 10 TB", "Magnetic Disk", "5,000,000 ns", "Operating System (أبطأ وأكبر سعة)"],
]


def load_benchmark_summary() -> dict:
    if not SUMMARY_JSON.exists():
        raise FileNotFoundError(
            f"Benchmark summary not found at {SUMMARY_JSON}. Run run_experiments.py first."
        )
    return json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
