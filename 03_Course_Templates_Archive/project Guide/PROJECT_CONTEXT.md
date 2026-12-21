# سياق المشروع وحالة الإنجاز — مشروع مادة نظم التشغيل

> **حالة المشروع:** مكتمل وجاهز للتسليم النهائي والمناقشة أمام د. مجد محمد الحوامدة (نسخة الويب والموبايل **Obsidian Dark Glass SaaS** + النسخة المكتبية الاحتياطية).

---

## 1. بيانات المساق والفريق (ترتيب التبويبات 1 ← 7)
- **اسم المساق:** نظم التشغيل (`10014102612`) — جامعة جرش، كلية تكنولوجيا المعلومات، **قسم علم الحاسوب**
- **مدرسة المساق:** د. مجد محمد الحوامدة
- **الشعبة والفصل:** شعبة (2) (مدمج) / ح ث (9.3-11) — الفصل الأول `2026 / 2027`
- **أعضاء الفريق (مهم: إبقاء العتوم أول اسمين دائماً):**
  1. **عمر ابراهيم محمد العتوم** — `232414` (`16%`, Cyan `#38bdf8`) — Tab 1: المعمارية الموحدة والناقل الحي (`core/system.py` + `Tab1Architecture.tsx`)
  2. **علي حسن محمد عتوم** — `242038` (`14%`, Emerald `#34d399`) — Tab 2: محاكي المعالج وMini ISA (`core/cpu.py` + `Tab2Cpu.tsx`)
  3. **عبدالرحمن منير محمد عضيبات** — `230565` (`14%`, Rose `#fb7185`) — Tab 3: نظام المقاطعات وIVT وقفل Ch.6 (`core/interrupts.py` + `Tab3Interrupts.tsx`)
  4. **اسماعيل ابراهيم سليمان الكوز** — `230606` (`14%`, Amber `#fbbf24`) — Tab 4: الذاكرة المخبئية وLRU/FIFO وAMAT (`core/cache.py` + `Tab4Cache.tsx`)
  5. **عباده عبدالله يوسف الراعوش** — `230762` (`14%`, Violet `#a78bfa`) — Tab 5: استوديو التشغيل وسارد الخطوات (`ui/app.py` + `Tab5Studio.tsx`)
  6. **امين عبدالمنعم احمد عطيات** — `240343` (`14%`, Teal `#2dd4bf`) — Tab 6: مختبر Trace Mode وRecharts وCSV (`ui/cache_tab.py` + `Tab6TraceLab.tsx`)
  7. **رسول ابراهيم محمد الخزاعله** — `242653` (`14%`, Indigo `#818cf8`) — Tab 7: دراسة الحالة و14 اختباراً والمنهج (`tests/` + `Tab7CaseStudyTests.tsx`)

---

## 2. التقنيات المعتمدة (3 مجموعات فقط — بدون قواعد بيانات أو خوادم غير مستخدمة)
1. **نواة المحاكاة (Core Engine):** `Python 3.15` (النسخة المكتبية `Tkinter` + اختبارات `unittest 14/14`) + محرك مطابق `1:1` بلغة `TypeScript` (`frontend/src/engine/`).
2. **الواجهة التفاعلية والـ APIs (Same-Origin):** `Next.js 15` + `React 18` + `Tailwind CSS 3` + `Recharts` + `Framer Motion` بنظام تصميم **Obsidian Dark Glass (`#0F1117`, قاعدة 98% / 2%)** مع نقاط `/api/health`, `/api/ping`, `/api/benchmarks` وبديل محلي فوري.
3. **الاستضافة السحابية 24/7 (بدون VPN):** **Render** (`https://os-organization-simulator.onrender.com`) عبر `render.yaml` مع مراقبة UptimeRobot كل 5 دقائق على `/health` و`/ping`.

---

## 3. هيكل المجلدات النهائي (4 مجلدات رئيسية + ملفا الجذر)
- `01_Presentation_and_Submission/`:
  - `Course_Project_Report_OS_10014102612.docx` (التقرير الرسمي على قالب جامعة جرش).
  - `التقرير_الفني_النهائي_نظم_التشغيل.docx` (النسخة العربية التفصيلية).
  - `نموذج_1ب_مقترح_مشروع_PBL.docx`، `نموذج_2ب_متابعة_تقدم_مشروع_PBL.docx`، `نماذج_التقييم_الرسمية_3ب_و_4ب_للمدرس.docx`.
  - `OS_Project_Presentation.pptx` (16 شريحة **Obsidian Dark Glass** بالإنجليزية مع ملاحظات المتحدث ورمز QR للرابط الحي في الشريحة 16).
  - `CODE_GUIDE_FOR_DOCTOR.md` (دليل «إذا سألتك الدكتورة عن X ← افتح ملف Y» + خطوات Render/UptimeRobot).
  - `team_cards_word/` (الملخص الشامل + دليل الأدوار المجمّع + 7 بطاقات Word RTL منسّقة للموبايل من 6 أقسام مع صور حقيقية من الموقع).
- `02_Core_Code_and_Data/`:
  - `os_org_simulator/` (النواة البرمجية Python + واجهة Tkinter الاحتياطية `run.bat` + `tests/` + `generators/`).
  - `outputs/` (`assets/render_qr.png`, `assets/jerash_logo.png`, `data/benchmark_summary.json`, `charts/`, `screenshots/web/`).
- `frontend/`: تطبيق **Next.js App Router** الموحّد للويب والموبايل.
- `03_Course_Templates_Archive/`: القوالب الرسمية الأصلية، ملفات `project Guide/`، و`legacy_drafts/`.
- `OS_Simulator_Project.code-workspace`: مساحة عمل VS Code بأقسام ملوّنة بالإيموجيات وإضافات موصى بها.
- `render.yaml`: مخطط النشر المجاني على Render.

---

## 4. التحقق والاختبارات المعتمدة
```powershell
# اختبارات الوحدة والتكامل (14/14 OK)
python -m unittest discover -s 02_Core_Code_and_Data/os_org_simulator/tests -t 02_Core_Code_and_Data/os_org_simulator -v

# فحص وبناء الواجهة
cd frontend; npx tsc --noEmit; npm run build
```
- تطابق 100% بين محرك Python ومحرك TypeScript/API (`Trace B Cap 4`: `LRU 50.00% / AMAT 11.00` مقابل `FIFO 33.33% / AMAT 14.33`).
