// * =========================================================================
// * Project Metadata, Team Roster (STRICT #1 Omar, #2 Ali), Tabs & Syllabus
// * البيانات الرسمية الموحدة للمشروع والفريق والتبويبات الـ 7 المتسلسلة (1 ← 7)
// * =========================================================================

import type { PolicyComparisonRow } from "./cache";

export const RENDER_URL = "https://os-organization-simulator.onrender.com";

export const COURSE_META = {
  universityAr: "جامعة جرش",
  universityEn: "Jerash University",
  facultyAr: "كلية تكنولوجيا المعلومات — قسم علم الحاسوب",
  facultyEn: "Faculty of Computer Science & IT — Department of Computer Science",
  courseAr: "نظم التشغيل",
  courseEn: "Operating Systems",
  courseCode: "10014102612",
  sectionAr: "شعبة (2) — مدمج",
  semesterAr: "الفصل الأول 2026 / 2027",
  instructorAr: "د. مجد محمد الحوامدة",
  instructorEn: "Dr. Majd Mohammad Al-Hawamdeh",
  projectTitleAr: "محاكي تنظيم أنظمة الحاسوب",
  projectSubtitleAr: "المعالج • نظام المقاطعات • التسلسل الهرمي للذاكرة المخبئية",
};

export interface TeamTabItem {
  id: string;
  order: number;
  accent: string;
  shortTitleAr: string;
  sectionTitleAr: string;
  sectionTitleEn: string;
  nameAr: string;
  nameEn: string;
  studentId: string;
  contributionPct: number;
  iconName:
    | "Network"
    | "Cpu"
    | "Zap"
    | "Layers"
    | "PlayCircle"
    | "LineChart"
    | "FlaskConical";
  summaryAr: string;
  ownedFile: string;
}

// * STRICT ORDER: #1 Omar Ibrahim Mohammad Al-Otoom, #2 Ali Hasan Mohammad Al-Otoom
export const TEAM_TABS: TeamTabItem[] = [
  {
    id: "tab1",
    order: 1,
    accent: "#38bdf8", // Cyan
    shortTitleAr: "المعمارية",
    sectionTitleAr: "المعمارية الموحدة والناقل الحي",
    sectionTitleEn: "System Architecture & Dual-Mode",
    nameAr: "عمر ابراهيم محمد العتوم",
    nameEn: "Omar Ibrahim Mohammad Al-Otoom",
    studentId: "232414",
    contributionPct: 16,
    iconName: "Network",
    summaryAr: "الناقل المشترك الحي (I/O ⇄ CPU ⇄ Cache ⇄ RAM) والتحكم بالنظام وثنائية النمط (USER=1 / KERNEL=0).",
    ownedFile: "core/system.py",
  },
  {
    id: "tab2",
    order: 2,
    accent: "#34d399", // Emerald
    shortTitleAr: "المعالج",
    sectionTitleAr: "محاكي المعالج وMini ISA",
    sectionTitleEn: "CPU Engine, Mini ISA & RAM",
    nameAr: "علي حسن محمد عتوم",
    nameEn: "Ali Hasan Mohammad Al-Otoom",
    studentId: "242038",
    contributionPct: 14,
    iconName: "Cpu",
    summaryAr: "محرر لغة التجميع (9 تعليمات)، 4 برامج نموذجية، السجلات والأعلام وذاكرة RAM (64 كلمة).",
    ownedFile: "core/cpu.py",
  },
  {
    id: "tab3",
    order: 3,
    accent: "#fb7185", // Rose
    shortTitleAr: "المقاطعات",
    sectionTitleAr: "نظام المقاطعات وجدول IVT",
    sectionTitleEn: "Interrupts, IVT, Stack & Mask",
    nameAr: "عبدالرحمن منير محمد عضيبات",
    nameEn: "Abdulrahman Muneer Mohammad Odaibat",
    studentId: "230565",
    contributionPct: 14,
    iconName: "Zap",
    summaryAr: "إطلاق IRQ لأجهزة Timer / Disk / Keyboard، طابور الأولويات، المكدس وقفل المقطع الحرج (Ch.6).",
    ownedFile: "core/interrupts.py",
  },
  {
    id: "tab4",
    order: 4,
    accent: "#fbbf24", // Amber
    shortTitleAr: "الذاكرة المخبئية",
    sectionTitleAr: "الكاش وLRU مقابل FIFO",
    sectionTitleEn: "Cache Hierarchy & AMAT Formula",
    nameAr: "اسماعيل ابراهيم سليمان الكوز",
    nameEn: "Ismail Ibrahim Sulaiman Al-Kouz",
    studentId: "230606",
    contributionPct: 14,
    iconName: "Layers",
    summaryAr: "جدول أسطر الكاش (Write-Through)، سياسات الاستبدال، منزلقات T_cache/T_ram وقانون AMAT الحي.",
    ownedFile: "core/cache.py",
  },
  {
    id: "tab5",
    order: 5,
    accent: "#a78bfa", // Violet
    shortTitleAr: "استوديو التشغيل",
    sectionTitleAr: "الاستوديو الحي وسارد الخطوات",
    sectionTitleEn: "Execution Studio & Step Narrator",
    nameAr: "عباده عبدالله يوسف الراعوش",
    nameEn: "Obada Abdullah Yousef Al-Raoush",
    studentId: "230762",
    contributionPct: 14,
    iconName: "PlayCircle",
    summaryAr: "تشغيل تفاعلي غير حاجز (Ch.4)، منزلق السرعة، سارد الخطوات بالعربي والإنجليزي والخط الزمني.",
    ownedFile: "ui/app.py",
  },
  {
    id: "tab6",
    order: 6,
    accent: "#2dd4bf", // Teal
    shortTitleAr: "مختبر التتبع",
    sectionTitleAr: "Trace Mode والرسوم وCSV",
    sectionTitleEn: "Trace Lab, Recharts & CSV",
    nameAr: "امين عبدالمنعم احمد عطيات",
    nameEn: "Ameen Abdulmonem Ahmad Attiyat",
    studentId: "240343",
    contributionPct: 14,
    iconName: "LineChart",
    summaryAr: "اختبار سلاسل العناوين المخصّصة، رسوم Recharts التفاعلية، ورفع/تنزيل ملفات CSV الحقيقية.",
    ownedFile: "ui/cache_tab.py",
  },
  {
    id: "tab7",
    order: 7,
    accent: "#818cf8", // Indigo
    shortTitleAr: "الاختبارات والمنهج",
    sectionTitleAr: "دراسة الحالة و14 اختباراً والمنهج",
    sectionTitleEn: "Case Study, 14/14 Tests & Ch.1–7",
    nameAr: "رسول ابراهيم محمد الخزاعله",
    nameEn: "Rasool Ibrahim Mohammad Al-Khazaaleh",
    studentId: "242653",
    contributionPct: 14,
    iconName: "FlaskConical",
    summaryAr: "مقارنة Trace A/B/C المعتمدة، مصفوفة 14 اختباراً آلياً ناجحاً، وربط فصول الكتاب (Ch. 1–7).",
    ownedFile: "tests/ & run_experiments.py",
  },
];

// * Canonical Traces matching 02_Core_Code_and_Data/os_org_simulator/run_experiments.py
export const TRACE_A_LOCALITY = [
  10, 11, 12, 10, 11, 12, 10, 11, 12, 10, 11, 12, 10, 11, 12, 10, 11, 12, 10, 11, 12, 20,
];
export const TRACE_B_THRASHING = [10, 11, 12, 13, 10, 11, 14, 10, 11, 15, 10, 11];
export const TRACE_C_MIXED = [
  10, 11, 12, 20, 10, 11, 21, 12, 10, 22, 11, 12, 23, 10, 11, 24, 12, 10, 25, 11, 12, 26, 10, 11,
  27, 12, 10, 28, 11, 12, 29, 30,
];

export const VERIFIED_BENCHMARKS: {
  cacheTime: number;
  ramTime: number;
  traceA: PolicyComparisonRow[];
  traceB: PolicyComparisonRow[];
  traceC: PolicyComparisonRow[];
} = {
  cacheTime: 1.0,
  ramTime: 20.0,
  traceA: [
    { capacity: 2, lru_hits: 0, lru_misses: 22, lru_hit_ratio: 0, lru_amat: 21, fifo_hits: 0, fifo_misses: 22, fifo_hit_ratio: 0, fifo_amat: 21 },
    { capacity: 4, lru_hits: 18, lru_misses: 4, lru_hit_ratio: 81.82, lru_amat: 4.64, fifo_hits: 18, fifo_misses: 4, fifo_hit_ratio: 81.82, fifo_amat: 4.64 },
    { capacity: 8, lru_hits: 18, lru_misses: 4, lru_hit_ratio: 81.82, lru_amat: 4.64, fifo_hits: 18, fifo_misses: 4, fifo_hit_ratio: 81.82, fifo_amat: 4.64 },
  ],
  traceB: [
    { capacity: 2, lru_hits: 0, lru_misses: 12, lru_hit_ratio: 0, lru_amat: 21, fifo_hits: 0, fifo_misses: 12, fifo_hit_ratio: 0, fifo_amat: 21 },
    { capacity: 4, lru_hits: 6, lru_misses: 6, lru_hit_ratio: 50, lru_amat: 11, fifo_hits: 4, fifo_misses: 8, fifo_hit_ratio: 33.33, fifo_amat: 14.33 },
    { capacity: 8, lru_hits: 6, lru_misses: 6, lru_hit_ratio: 50, lru_amat: 11, fifo_hits: 6, fifo_misses: 6, fifo_hit_ratio: 50, fifo_amat: 11 },
  ],
  traceC: [
    { capacity: 2, lru_hits: 0, lru_misses: 32, lru_hit_ratio: 0, lru_amat: 21, fifo_hits: 0, fifo_misses: 32, fifo_hit_ratio: 0, fifo_amat: 21 },
    { capacity: 4, lru_hits: 10, lru_misses: 22, lru_hit_ratio: 31.25, lru_amat: 14.75, fifo_hits: 9, fifo_misses: 23, fifo_hit_ratio: 28.12, fifo_amat: 15.38 },
    { capacity: 8, lru_hits: 18, lru_misses: 14, lru_hit_ratio: 56.25, lru_amat: 9.75, fifo_hits: 15, fifo_misses: 17, fifo_hit_ratio: 46.88, fifo_amat: 11.62 },
  ],
};

export const UNIT_TESTS_MATRIX = [
  { file: "test_cpu.py", name: "test_sum_preset_executes_to_halt", focusAr: "تنفيذ برنامج الجمع 1..5 وتخزين 15 في RAM[20]" },
  { file: "test_cpu.py", name: "test_load_store_add_sub_flags", focusAr: "تعليمات القراءة والكتابة والجمع والطرح والأعلام" },
  { file: "test_cpu.py", name: "test_jz_not_taken_jmp_nop_and_negative_flag", focusAr: "القفز المشروط/غير المشروط وعلم السالب N" },
  { file: "test_cpu.py", name: "test_invalid_instruction_raises", focusAr: "كشف الأخطاء البرمجية ورفض التعليمات غير الصالحة" },
  { file: "test_interrupts.py", name: "test_priority_ordering_higher_priority_first", focusAr: "فرز المقاطعات العكسية P1 > P2 > P3" },
  { file: "test_interrupts.py", name: "test_auto_timer_and_multi_irq_system_context_preservation", focusAr: "المؤقت التلقائي وحفظ واستعادة السياق" },
  { file: "test_cache.py", name: "test_lru_vs_fifo_exact_counts", focusAr: "تطابق عدّادات الإصابة والإخفاق في LRU وFIFO" },
  { file: "test_cache.py", name: "test_write_through_updates_ram_and_cache", focusAr: "سياسة الكتابة المتزامنة Write-Through" },
  { file: "test_cache.py", name: "test_amat_equation_compare_policies_and_bounds", focusAr: "صحة معادلة AMAT وحدود السعات" },
  { file: "test_cache.py", name: "test_export_csv", focusAr: "تصدير جداول المقارنة إلى ملف CSV" },
  { file: "test_system.py", name: "test_integrated_cpu_cache_and_interrupt_flow", focusAr: "تكامل المعالج والكاش والمقاطعات بدورة واحدة" },
  { file: "test_system.py", name: "test_locality_preset_high_hit_ratio", focusAr: "تحقيق 81.82% إصابة في حلقة المحلية الزمنية" },
  { file: "test_system.py", name: "test_dual_mode_bit_transitions_user_kernel", focusAr: "انتقال mode_bit بين USER(1) وKERNEL(0)" },
  { file: "test_system.py", name: "test_disable_interrupts_defers_irq_until_reenabled", focusAr: "تأجيل المقاطعات لحماية المقطع الحرج (Ch. 6)" },
];

export const SYLLABUS_CHAPTERS = [
  {
    id: "ch1",
    chapter: "Ch. 1: Introduction (المحور الأساسي)",
    theoryAr: "مكوّنات النظام الـ4، الناقل المشترك، جدول المقاطعات IVT، الهرم التخزيني، والتشغيل ثنائي النمط mode_bit (0=Kernel, 1=User).",
    implAr: "المخطط المعماري الحي (I/O⇄CPU⇄Cache⇄RAM)، جدول IVT، علم MODE في المعالج، وحساب AMAT حيّاً.",
  },
  {
    id: "ch2",
    chapter: "Ch. 2: Operating-System Structures",
    theoryAr: "خدمات النظام (الواجهة، كشف الأخطاء، المحاسبة Accounting)، مزيج Assembly مع لغات عالية، والتصميم الطبقي.",
    implAr: "فصل الطبقات (engine/ ← lib/ ← components/)، مجمّع Mini ISA مع TypeScript/Python، وسارد الخطوات.",
  },
  {
    id: "ch3",
    chapter: "Ch. 3: Processes",
    theoryAr: "تحوّل البرنامج الخامل إلى عملية نشطة بأقسام Text / Data / Stack، وكتلة التحكم PCB وتبديل السياق Context Switch.",
    implAr: "تحليل #DATA والنص البرمجي إلى Text/RAM، ومكدس حفظ واستعادة السجلات عبر snapshotContext().",
  },
  {
    id: "ch4",
    chapter: "Ch. 4: Threads",
    theoryAr: "سياق الخيط (PC + Register Set + Stack)، واستجابة الواجهة الرسومية UI Responsiveness دون تجمّد.",
    implAr: "تشغيل تلقائي غير حاجز في المتصفح (setInterval النظيف) وTkinter (after()) لاستقبال المقاطعات فوراً.",
  },
  {
    id: "ch5",
    chapter: "Ch. 5: CPU Scheduling",
    theoryAr: "وظيفة الموزّع Dispatcher (استعادة السياق + العودة إلى USER Mode + القفز إلى PC)، واتفاقية الرقم الأصغر = الأعلى أولوية.",
    implAr: "دورة IRET تعيد MODE=1 وPC المحفوظ، وترتيب Timer (P1) > Disk (P2) > Keyboard (P3).",
  },
  {
    id: "ch6",
    chapter: "Ch. 6: Process Synchronization",
    theoryAr: "حالة السباق (Race Condition) وتفكك counter++ إلى LOAD→ADD→STORE، وحماية المقطع الحرج بتعطيل المقاطعات.",
    implAr: "مفتاح «تفعيل المقاطعات (Ch. 6 Mask)» في تبويب المقاطعات يؤجل كل IRQ حتى إعادة التفعيل.",
  },
  {
    id: "ch7",
    chapter: "Ch. 7: Deadlocks",
    theoryAr: "الموارد المستهلكة (Interrupts) مقابل القابلة للاستحواذ (السجلات)، وكسر الانتظار الدائري بالترتيب الكلي.",
    implAr: "استعادة السجلات كاملة عند IRET وترتيب أولويات صارم (P1 < P2 < P3) يضمن خدمة خالية من Deadlock.",
  },
];

export const STORAGE_HIERARCHY = [
  { level: "Registers (السجلات)", size: "< 1 KB", tech: "Custom SRAM", time: "0.25 – 0.5 ns", roleAr: "PC, IR, ACC, R0–R3 داخل المعالج" },
  { level: "Cache (المخبئية)", size: "< 16 MB", tech: "Fast On-Chip SRAM", time: "0.5 – 25 ns", roleAr: "محاكينا: T_cache = 1.0 دورة (افتراضي)" },
  { level: "Main Memory (RAM)", size: "< 64 GB", tech: "DRAM", time: "80 – 250 ns", roleAr: "محاكينا: T_ram = 20.0 دورة (64 عنواناً)" },
  { level: "SSD / Flash", size: "< 1 TB", tech: "NAND Flash", time: "25,000 – 50,000 ns", roleAr: "تخزين ثانوي سريع غير متطاير" },
  { level: "Magnetic Disk (HDD)", size: "< 10 TB", tech: "Magnetic Platter", time: "5,000,000 ns", roleAr: "أكبر سعة وأبطأ زمن وصول" },
];
