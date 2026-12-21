"use client";

import React from "react";
import { ShieldAlert, SkipForward, Zap } from "lucide-react";
import { IVT_ENTRIES } from "@/engine/interrupts";
import { TEAM_TABS } from "@/engine/projectData";
import type { SimulatorSnapshot } from "@/hooks/useSimulatorState";
import { SpotlightCard } from "../ui/SpotlightCard";
import { SpecularButton } from "../ui/SpecularButton";
import { GlassCheckbox, GlassSlider } from "../ui/GlassControls";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[2].accent; // #fb7185 Rose

// * Tab 3 — Abdulrahman Muneer Mohammad Odaibat (230565): Interrupts, IVT, Stack & Ch. 6 Mask
export function Tab3Interrupts({
  snap,
  onTriggerIrq,
  onTriggerAllReverse,
  onSetInterruptsEnabled,
  onSetAutoTimer,
  onStep,
}: {
  snap: SimulatorSnapshot;
  onTriggerIrq: (dev: "Timer" | "Disk I/O" | "Keyboard") => void;
  onTriggerAllReverse: () => void;
  onSetInterruptsEnabled: (enabled: boolean) => void;
  onSetAutoTimer: (enabled: boolean, interval?: number) => void;
  onStep: () => void;
}) {
  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 03 • {TEAM_TABS[2].nameEn} ({TEAM_TABS[2].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              نظام المقاطعات وجدول IVT والأولويات والمكدس
            </h2>
          </div>
          <SpecularButton accent={ACCENT} onClick={onStep}>
            <SkipForward className="h-4 w-4" /> نفّذ دورة (Step)
          </SpecularButton>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          {/* * Virtual I/O Device Triggers + Ch.6 Mask */}
          <div className="lg:col-span-5 space-y-3">
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 space-y-2.5">
              <div className="flex items-center gap-2 text-sm font-bold text-white">
                <Zap className="h-4 w-4 text-rose-300" /> إطلاق مقاطعات الأجهزة الافتراضية
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                <SpecularButton accent="#fb7185" onClick={() => onTriggerIrq("Timer")} className="text-xs px-2">
                  Timer (P1)
                </SpecularButton>
                <SpecularButton variant="ghost" onClick={() => onTriggerIrq("Disk I/O")} className="text-xs px-2">
                  Disk (P2)
                </SpecularButton>
                <SpecularButton variant="ghost" onClick={() => onTriggerIrq("Keyboard")} className="text-xs px-2">
                  Keyboard (P3)
                </SpecularButton>
              </div>
              <SpecularButton variant="ghost" onClick={onTriggerAllReverse} className="w-full text-xs">
                اختبار عكسي: Keyboard ← Disk ← Timer معاً
              </SpecularButton>
            </div>

            <GlassCheckbox
              accent={ACCENT}
              checked={snap.interruptsEnabled}
              onChange={onSetInterruptsEnabled}
              label="تفعيل المقاطعات (Ch. 6 Critical-Section Mask)"
              sublabel="عند إلغاء التفعيل تُؤجَّل كل IRQ لحماية المقطع الحرج حتى إعادة التفعيل."
            />

            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-3 space-y-3">
              <GlassCheckbox
                accent={ACCENT}
                checked={snap.autoTimerEnabled}
                onChange={(val) => onSetAutoTimer(val)}
                label="المؤقت التلقائي الدوري (Auto-Timer)"
              />
              <GlassSlider
                label="الفاصل بين نبضات المؤقت"
                value={snap.autoTimerInterval}
                min={2}
                max={12}
                unit="cyc"
                accent={ACCENT}
                onChange={(val) => onSetAutoTimer(snap.autoTimerEnabled, val)}
              />
            </div>
          </div>

          {/* * IVT Table + Pending Queue + Context Stack */}
          <div className="lg:col-span-7 space-y-4">
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4">
              <h3 className="text-sm font-bold text-white mb-2">جدول متجهات المقاطعات (IVT)</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-right">
                  <thead>
                    <tr className="border-b border-white/12 text-zinc-300">
                      <th className="pb-2 pl-2">IRQ</th>
                      <th className="pb-2 pl-2">الجهاز</th>
                      <th className="pb-2 pl-2">الأولوية</th>
                      <th className="pb-2 pl-2">عنوان الروتين ISR</th>
                      <th className="pb-2">الوصف</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/8">
                    {IVT_ENTRIES.map((e) => (
                      <tr key={e.irq}>
                        <td dir="ltr" className="py-2 pl-2 font-mono text-rose-300 font-bold">{e.irq}</td>
                        <td className="py-2 pl-2 font-semibold text-white">{e.device}</td>
                        <td dir="ltr" className="py-2 pl-2 font-mono font-bold text-white">P{e.priority}</td>
                        <td dir="ltr" className="py-2 pl-2 font-mono text-zinc-200 whitespace-nowrap">{e.isr}</td>
                        <td className="py-2 text-zinc-300">{e.descriptionAr}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {/* * Pending Queue */}
              <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-3">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-white">طابور الانتظار (Priority Queue)</span>
                  <span dir="ltr" className="font-mono text-xs text-rose-300 tabular-nums">{snap.pendingIrqs.length}</span>
                </div>
                {snap.pendingIrqs.length === 0 ? (
                  <p className="text-xs text-zinc-400">لا توجد مقاطعات بالانتظار حالياً.</p>
                ) : (
                  <div className="space-y-1.5">
                    {snap.pendingIrqs.map((req) => (
                      <div
                        key={req.seq}
                        className="flex items-center justify-between rounded-lg border border-rose-400/35 bg-rose-500/12 px-2.5 py-1.5 text-xs"
                      >
                        <span className="font-semibold text-white">{req.device}</span>
                        <span dir="ltr" className="font-mono text-rose-200">P{req.priority} • c={req.arrivalCycle}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* * LIFO Context Stack */}
              <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-3">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-white">مكدس حفظ السياق (LIFO Stack)</span>
                  <span dir="ltr" className="font-mono text-xs text-rose-300 tabular-nums">{snap.stack.length}</span>
                </div>
                {snap.stack.length === 0 ? (
                  <p className="text-xs text-zinc-400">المكدس فارغ — النمط USER(1).</p>
                ) : (
                  <div className="space-y-1.5">
                    {[...snap.stack].reverse().map((frame, i) => (
                      <div
                        key={`${frame.irq}-${i}`}
                        className="rounded-lg border border-amber-400/40 bg-amber-500/12 px-2.5 py-1.5 text-[11px]"
                      >
                        <div className="flex justify-between font-bold text-white">
                          <span>{frame.device}</span>
                          <span dir="ltr" className="font-mono text-amber-200">PC={frame.PC}</span>
                        </div>
                        <div dir="ltr" className="font-mono text-zinc-300 mt-0.5">
                          R0={frame.R0} • Z={frame.FLAGS.Z} N={frame.FLAGS.N} M={frame.FLAGS.MODE}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      </SpotlightCard>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <FormulaCard
          titleAr="قاعدة الأولوية وحماية المقطع الحرج (Ch. 5 & Ch. 6)"
          accent={ACCENT}
          formula="Key = (priority, arrival_cycle, seq)   |   P1 < P2 < P3"
          arabicExplanation="يتطابق الترتيب مع اتفاقية الكتاب المقرر (الرقم الأصغر = أعلى أولوية)، كما يمنع الترتيب الكلي الانتظار الدائري (Deadlock-Free)."
          symbols={[
            { symbol: "P1 (Timer)", meaningAr: "أعلى أولوية — يُخدم أولاً حتى لو وصل أخيراً" },
            { symbol: "Disable IRQ", meaningAr: "تأجيل المقاطعات أثناء المقطع الحرج (Ch. 6)" },
            { symbol: "LIFO Push", meaningAr: "حفظ PC والسجلات والأعلام قبل القفز لـ ISR" },
            { symbol: "IRET Pop", meaningAr: "استعادة السياق والعودة لنمط USER(1)" },
          ]}
          liveExample={`Enabled=${snap.interruptsEnabled} | MODE=${snap.flags.MODE} | Pending=${snap.pendingIrqs.length}`}
        />

        <SpotlightCard accent={ACCENT} className="p-4 sm:p-5">
          <div className="flex items-center gap-2 mb-3">
            <ShieldAlert className="h-4 w-4 text-rose-300" />
            <h3 className="text-sm font-bold text-white">سجل أحداث المقاطعات (آخر 8 أحداث)</h3>
          </div>
          {snap.eventLog.length === 0 ? (
            <p className="text-xs text-zinc-400">اضغط على أي زر جهاز أعلاه لرصد دورة المقاطعة هنا.</p>
          ) : (
            <div className="space-y-1.5 max-h-52 overflow-y-auto">
              {[...snap.eventLog].reverse().slice(0, 8).map((ev, idx) => (
                <div key={idx} className="flex items-center justify-between gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-3 py-1.5 text-xs">
                  <span dir="ltr" className="font-mono text-rose-300 shrink-0">c={ev.cycle} {ev.event}</span>
                  <span className="text-zinc-200 truncate">{ev.device} (P{ev.priority})</span>
                </div>
              ))}
            </div>
          )}
        </SpotlightCard>
      </div>
    </div>
  );
}
