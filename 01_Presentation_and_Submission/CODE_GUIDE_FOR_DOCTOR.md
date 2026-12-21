# 🧭 دليل شرح الكود أمام الدكتورة (CODE GUIDE FOR DOCTOR)

> **نصيحة سريعة:** افتح هذا الملف في VS Code واضغط **`Ctrl + K` ثم `V`** لعرضه بوضوح بجانب الكود أثناء المناقشة.

---

## 🎯 التقنيات المعتمدة (3 مجموعات فقط — بدون تعقيد أو قواعد بيانات غير مستخدمة)
1. **نواة المحاكاة (Core Simulation):** `Python 3` (النسخة المكتبية الاحتياطية `Tkinter` + اختبارات `unittest`) مع نسخة مطابقة `1:1` بلغة `TypeScript` للعمل الفوري داخل المتصفح والموبايل.
2. **الواجهة التفاعلية (Frontend + Same-Origin API):** `Next.js` + `React` + `Tailwind CSS` + `Recharts` (نقاط `/api/health`, `/api/ping`, `/api/benchmarks` داخل نفس التطبيق).
3. **الاستضافة السحابية (Hosting 24/7):** **Render** (`https://os-organization-simulator.onrender.com`) — تعمل على Android وiOS مباشرةً بدون VPN.

---

## ⚡ جدول «إذا سألتك الدكتورة عن X ← افتح ملف Y»

| # | سؤال الدكتورة المتوقّع | الطالب المسؤول | الملف الذي تفتحه فوراً (VS Code) |
|---|---|---|---|
| 1 | أين تربط المعالج بالكاش والمقاطعات في دورة واحدة؟ | #1 عمر العتوم (`232414`) | `02_Core_Code_and_Data/os_org_simulator/core/system.py` و `frontend/src/engine/system.ts` (`step()`) |
| 2 | أين علم النمط الثنائي (`USER=1` / `KERNEL=0`)؟ | #1 عمر العتوم (`232414`) | `core/system.py` (الانتقال عند `INTERRUPT` و`IRET`) + `frontend/src/components/tabs/Tab1Architecture.tsx` |
| 3 | كيف تفكّون تشفير تعليمات `Mini ISA` (9 تعليمات)؟ | #2 علي عتوم (`242038`) | `02_Core_Code_and_Data/os_org_simulator/core/cpu.py` و `frontend/src/components/tabs/Tab2Cpu.tsx` |
| 4 | أين البرامج النموذجية الأربعة وذاكرة `RAM` (64 كلمة)؟ | #2 علي عتوم (`242038`) | `core/cpu.py` (`PRESET_PROGRAMS`, `ram_size=64`) |
| 5 | كيف تفرزون المقاطعات عند وصولها بنفس اللحظة؟ | #3 عبدالرحمن عضيبات (`230565`) | `core/interrupts.py` (`IVT_ENTRIES`, `trigger()` sort key) + `Tab3Interrupts.tsx` |
| 6 | أين تطبيق تعطيل المقاطعات لحماية المقطع الحرج (Ch. 6)؟ | #3 عبدالرحمن عضيبات (`230565`) | `core/interrupts.py` (`interrupts_enabled`) + `core/system.py` |
| 7 | كيف تعمل `Write-Through` والفرق بين `LRU` و`FIFO`؟ | #4 اسماعيل الكوز (`230606`) | `core/cache.py` (`access()`) + `frontend/src/components/tabs/Tab4Cache.tsx` |
| 8 | أين معادلة `AMAT` وكيف تحسبونها ديناميكياً؟ | #4 اسماعيل الكوز (`230606`) | `core/cache.py` (`amat` property) + `FormulaCard` في `Tab4Cache.tsx` |
| 9 | كيف تمنعون تجمّد الواجهة أثناء التشغيل التلقائي (Ch. 4)؟ | #5 عباده الراعوش (`230762`) | `ui/app.py` (`after()`) + `frontend/src/hooks/useSimulatorState.ts` (`setInterval()`) |
| 10 | أين سارد الخطوات الحيّ وتلوين المسارات؟ | #5 عباده الراعوش (`230762`) | `frontend/src/components/tabs/Tab5Studio.tsx` |
| 11 | كيف ترسمون `Recharts` وترفعون/تصدّرون `CSV`؟ | #6 أمين عطيات (`240343`) | `frontend/src/components/tabs/Tab6TraceLab.tsx` + `ui/cache_tab.py` |
| 12 | أين نقطة الـ API وتفادي خطأ `Failed to fetch`؟ | #6 أمين عطيات (`240343`) | `frontend/src/app/api/benchmarks/route.ts` + `frontend/src/lib/api.ts` |
| 13 | أين الاختبارات الآلية الـ 14 وكيف نشغّلها؟ | #7 رسول الخزاعله (`242653`) | `02_Core_Code_and_Data/os_org_simulator/tests/` + `Tab7CaseStudyTests.tsx` |
| 14 | أين أرقام دراسة الحالة (`Trace A / B / C`) المعتمدة؟ | #7 رسول الخزاعله (`242653`) | `02_Core_Code_and_Data/outputs/data/benchmark_summary.json` |

---

## 🛠️ أوامر التشغيل السريع والتحقق
```powershell
# 1) تشغيل الاختبارات الآلية (14/14 OK)
python -m unittest discover -s 02_Core_Code_and_Data/os_org_simulator/tests -t 02_Core_Code_and_Data/os_org_simulator -v

# 2) تشغيل النسخة المكتبية الاحتياطية بدون إنترنت
.\02_Core_Code_and_Data\os_org_simulator\run.bat

# 3) تشغيل موقع الويب التفاعلي محلياً
cd frontend
npm run dev
```

---

## ☁️ تفعيل العمل 24/7 على Render + UptimeRobot (خطوات 5 دقائق)
1. ارفع المشروع إلى مستودع GitHub وافتح **Render.com ← New ← Blueprint** واختر المستودع؛ سيقرأ `render.yaml` تلقائياً ويبني خدمة `os-organization-simulator`.
2. بعد النشر، افتح **UptimeRobot.com** (خطة مجانية) وأضف مراقبين (HTTP(s) Monitors) كل **5 دقائق**:
   - `https://os-organization-simulator.onrender.com/health`
   - `https://os-organization-simulator.onrender.com/ping`
3. هكذا يبقى الخادم مستيقظاً وسريع الاستجابة على الهواتف (Android وiOS) بدون VPN.
