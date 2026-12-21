# محاكي تنظيم أنظمة الحاسوب (OS Organization Simulator)

تطبيق تفاعلي بلغة **Python** يحاكي موضوعات **الفصل الأول (تنظيم أنظمة الحاسوب)** عبر دمج ثلاثة محاكيات مترابطة في نافذة واحدة:
1. **محاكي المعالج (CPU Simulator):** دورة `Fetch – Decode – Execute`، السجلات (`PC`, `IR`, `ACC`, `R0–R3`, `FLAGS`)، الذاكرة الرئيسية (`RAM 0..63`)، ولغة أسمبلي مبسطة (`Mini ISA`).
2. **محاكي المقاطعات (Interrupts Simulator):** جدول متجهات المقاطعات (`IVT`)، أجهزة افتراضية (`Timer` أولوية 1، `Disk I/O` أولوية 2، `Keyboard` أولوية 3)، حفظ واسترجاع السياق عبر `Stack`، وسجل الأحداث الزمني.
3. **محاكي الذاكرة المخبئية (Cache Simulator):** مقارنة سياستي **`LRU`** و**`FIFO`**، حساب `Hits`، `Misses`، `Hit Ratio %`، و`AMAT`، مع رسم بياني مقارن وتصدير `CSV`.

---

## طريقة التشغيل (Quick Start)

- **الطريقة الأسهل (Windows):** افتح ملف `run.bat` بنقرتين.
- **من الطرفية (Terminal):**
  ```bash
  cd os_org_simulator
  python main.py
  ```
*(يعمل مباشرة باستخدام مكتبات Python القياسية دون الحاجة لتنصيب مكتبات خارجية).*

---

## سيناريوهات جاهزة للعرض أمام الدكتورة

1. **Sum 1..5 (CPU Basics):** اضغط `Step` لعرض دورة `Fetch-Decode-Execute` وتغير `PC` و`R0/R1` والقفز الشرطي `JZ` وتخزين النتيجة `15` في `RAM[20]`.
2. **Cache Locality Loop (High Hit Ratio):** شغّله ثم افتح تبويب `3. Cache & Hierarchy` لمشاهدة ارتفاع `Hit Ratio` إلى أكثر من `75%`.
3. **Cache Thrashing Demo (LRU vs FIFO):** شغّله أو اضغط `Compare LRU vs FIFO` في تبويب الكاش لمقارنة تفوّق `LRU` (`50%`) على `FIFO` (`33.3%`) عند سعة 4 أسطر.
4. **Interrupts & Priority Loop:** شغّله أو فعّل `Auto-Timer` أو اضغط أزرار المقاطعات في تبويب `2. Interrupts & I/O` لمشاهدة حفظ السياق في الـ `Stack` والعودة بـ `IRET`.

---

## تشغيل الاختبارات (Tests)

```bash
python -m unittest discover -s os_org_simulator/tests -t os_org_simulator -v
```
