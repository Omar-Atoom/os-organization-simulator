"use client";

import React from "react";
import { Pause, Play, RotateCcw, SkipForward, Zap } from "lucide-react";
import { TEAM_TABS } from "@/engine/projectData";
import type { SimulatorSnapshot } from "@/hooks/useSimulatorState";
import { SpotlightCard } from "../ui/SpotlightCard";
import { BorderBeam } from "../ui/BorderBeam";
import { SpecularButton } from "../ui/SpecularButton";
import { GlassSlider } from "../ui/GlassControls";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[4].accent; // #a78bfa Violet

// * Tab 5 — Obada Abdullah Yousef Al-Raoush (230762): Live Execution Studio & Non-Blocking Step Narrator (Ch. 4)
export function Tab5Studio({
  snap,
  isRunning,
  speedMs,
  onSetSpeed,
  onToggleRun,
  onStep,
  onReset,
  onTriggerIrq,
}: {
  snap: SimulatorSnapshot;
  isRunning: boolean;
  speedMs: number;
  onSetSpeed: (ms: number) => void;
  onToggleRun: () => void;
  onStep: () => void;
  onReset: () => void;
  onTriggerIrq: (dev: "Timer" | "Disk I/O" | "Keyboard") => void;
}) {
  const phaseColor: Record<string, string> = {
    READY: "#94a3b8",
    EXECUTE: "#38bdf8",
    INTERRUPT: "#fb7185",
    IRET: "#34d399",
    HALTED: "#fbbf24",
  };

  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <BorderBeam color={ACCENT} />
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 05 • {TEAM_TABS[4].nameEn} ({TEAM_TABS[4].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              استوديو التشغيل التفاعلي وسارد الخطوات الحيّ
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <SpecularButton accent={ACCENT} onClick={onToggleRun}>
              {isRunning ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
              {isRunning ? "إيقاف مؤقت" : "تشغيل تلقائي"}
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onStep}>
              <SkipForward className="h-4 w-4" /> خطوة واحدة
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onReset}>
              <RotateCcw className="h-4 w-4" /> تصفير
            </SpecularButton>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
          {/* * Speed Control + Non-Blocking IRQ Injection */}
          <div className="lg:col-span-4 space-y-4">
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 space-y-3">
              <GlassSlider
                label="سرعة التشغيل التلقائي (Non-Blocking)"
                value={speedMs}
                min={100}
                max={1200}
                step={40}
                unit="ms"
                accent={ACCENT}
                onChange={onSetSpeed}
              />
              <p className="text-[11px] text-zinc-300 leading-relaxed">
                بفضل الحلقة غير الحاجزة (مثل <code dir="ltr" className="font-mono text-violet-300">after()</code> في Tkinter و<code dir="ltr" className="font-mono text-violet-300">setInterval()</code> في المتصفح)، يمكنك إطلاق مقاطعة أثناء التشغيل دون تجمّد الواجهة (Ch. 4).
              </p>
              <div className="grid grid-cols-3 gap-1.5 pt-1">
                <button
                  type="button"
                  onClick={() => onTriggerIrq("Timer")}
                  className="flex items-center justify-center gap-1 rounded-lg border border-rose-400/40 bg-rose-500/15 py-1.5 text-[11px] font-bold text-rose-200 hover:bg-rose-500/25"
                >
                  <Zap className="h-3 w-3" /> P1
                </button>
                <button
                  type="button"
                  onClick={() => onTriggerIrq("Disk I/O")}
                  className="rounded-lg border border-amber-400/40 bg-amber-500/15 py-1.5 text-[11px] font-bold text-amber-200 hover:bg-amber-500/25"
                >
                  Disk P2
                </button>
                <button
                  type="button"
                  onClick={() => onTriggerIrq("Keyboard")}
                  className="rounded-lg border border-sky-400/40 bg-sky-500/15 py-1.5 text-[11px] font-bold text-sky-200 hover:bg-sky-500/25"
                >
                  Key P3
                </button>
              </div>
            </div>

            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 space-y-2">
              <div className="text-xs font-bold text-zinc-200">الحالة الحالية</div>
              <div className="grid grid-cols-2 gap-2 text-center font-mono text-xs tabular-nums">
                <div className="rounded-lg border border-white/10 bg-white/[0.03] p-2">
                  <div className="text-[10px] text-zinc-400">Cycle</div>
                  <div className="text-white font-bold">{snap.cycle}</div>
                </div>
                <div className="rounded-lg border border-white/10 bg-white/[0.03] p-2">
                  <div className="text-[10px] text-zinc-400">PC / R0</div>
                  <div className="text-violet-300 font-bold">{snap.pc} / {snap.registers.R0}</div>
                </div>
              </div>
            </div>
          </div>

          {/* * Live Step Narrator Stream */}
          <div className="lg:col-span-8 rounded-xl border border-white/12 bg-[#0F1117]/80 p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-bold text-white">سجل سارد الخطوات (Step Narrator Timeline)</h3>
              <span dir="ltr" className="font-mono text-xs text-zinc-400 tabular-nums">
                {snap.timeline.length} cycles
              </span>
            </div>
            <div className="space-y-2 max-h-[380px] overflow-y-auto pr-1">
              {[...snap.timeline].reverse().map((rep, i) => {
                const col = phaseColor[rep.phase] ?? "#e4e4e7";
                return (
                  <div
                    key={`${rep.cycle}-${i}`}
                    className="rounded-xl border border-white/10 bg-white/[0.03] p-3 transition hover:border-white/20"
                    style={{ borderRightWidth: "3px", borderRightColor: col }}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-1">
                      <span
                        dir="ltr"
                        className="font-mono text-[11px] font-bold px-2 py-0.5 rounded-md"
                        style={{ backgroundColor: `${col}20`, color: col }}
                      >
                        C{rep.cycle} • {rep.phase}
                      </span>
                      <code dir="ltr" className="font-mono text-[11px] text-zinc-300">
                        {rep.instruction}
                      </code>
                    </div>
                    <p className="text-xs text-zinc-100 leading-relaxed">{rep.narrationAr}</p>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </SpotlightCard>

      <FormulaCard
        titleAr="مبدأ استجابة الواجهة الرسومية (Ch. 4 UI Responsiveness)"
        accent={ACCENT}
        formula="RunLoop = NonBlockingSchedule(step(), interval_ms)"
        arabicExplanation="استبدال حلقة while الحاجزة بجدولة زمنية غير حاجزة يبقي خيط الواجهة حراً لاستقبال نقرات المقاطعات وتحديث الرسوم لحظياً."
        symbols={[
          { symbol: "after(ms)", meaningAr: "الآلية المستخدمة في تطبيق Tkinter المكتبي" },
          { symbol: "setInterval()", meaningAr: "الآلية الموازية في واجهة React التفاعلية" },
          { symbol: "StepReport", meaningAr: "رسالة موحّدة تغذي السارد والمخطط الحي معاً" },
          { symbol: "activePaths", meaningAr: "تحديد المسارات المتوهجة (CPU/Cache/RAM/IRQ)" },
        ]}
        liveExample={`Speed=${speedMs}ms | Running=${isRunning ? "YES" : "NO"} | LastPhase=${snap.lastReport.phase}`}
      />
    </div>
  );
}
