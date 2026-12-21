"use client";

import React from "react";
import { Play, Pause, RotateCcw, SkipForward, Shield, Layers } from "lucide-react";
import type { SimulatorSnapshot } from "@/hooks/useSimulatorState";
import { STORAGE_HIERARCHY, TEAM_TABS } from "@/engine/projectData";
import { SpotlightCard } from "../ui/SpotlightCard";
import { BorderBeam } from "../ui/BorderBeam";
import { SpecularButton } from "../ui/SpecularButton";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[0].accent; // #38bdf8 Cyan

// * Tab 1 — Omar Ibrahim Mohammad Al-Otoom (232414): Live Bus Diagram & Dual-Mode
export function Tab1Architecture({
  snap,
  isRunning,
  onStep,
  onToggleRun,
  onReset,
  onTriggerIrq,
}: {
  snap: SimulatorSnapshot;
  isRunning: boolean;
  onStep: () => void;
  onToggleRun: () => void;
  onReset: () => void;
  onTriggerIrq: (dev: "Timer" | "Disk I/O" | "Keyboard") => void;
}) {
  const paths = new Set(snap.lastReport.activePaths);
  const ioActive = paths.has("io_irq") || paths.has("io_iret");
  const cpuActive = paths.has("cpu");
  const cacheHit = paths.has("cache_hit");
  const cacheMiss = paths.has("cache_miss");
  const ramActive = paths.has("ram");

  const nodeStyle = (active: boolean, color: string) => ({
    borderColor: active ? color : "rgba(255,255,255,0.14)",
    backgroundColor: active ? `${color}1f` : "rgba(15,17,23,0.85)",
    boxShadow: active ? `0 0 22px -8px ${color}` : "none",
  });

  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 01 • {TEAM_TABS[0].nameEn} ({TEAM_TABS[0].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              المعمارية الموحدة والناقل المشترك الحيّ
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <SpecularButton accent={ACCENT} onClick={onStep}>
              <SkipForward className="h-4 w-4" /> خطوة (Step)
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onToggleRun}>
              {isRunning ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
              {isRunning ? "إيقاف" : "تشغيل"}
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onReset}>
              <RotateCcw className="h-4 w-4" /> تصفير
            </SpecularButton>
          </div>
        </div>

        {/* * Interactive SVG/Card Common Bus Diagram */}
        <div className="rounded-2xl border border-white/12 bg-[#0F1117]/90 p-4 sm:p-6">
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-stretch">
            <div className="rounded-2xl border-2 p-4 text-center transition-all duration-300" style={nodeStyle(ioActive, "#fb7185")}>
              <div dir="ltr" className="font-mono text-xs font-bold text-rose-300">I/O &amp; IVT</div>
              <div className="text-[11px] text-zinc-300 mt-1">Timer • Disk • Keyboard</div>
              <div dir="ltr" className="mt-2 font-mono text-[11px] text-white tabular-nums">
                Pending: {snap.pendingIrqs.length} | Stack: {snap.stack.length}
              </div>
              <div className="mt-2 flex justify-center gap-1">
                <button
                  type="button"
                  onClick={() => onTriggerIrq("Timer")}
                  className="rounded-md border border-rose-400/40 bg-rose-500/15 px-2 py-0.5 text-[10px] font-bold text-rose-200 hover:bg-rose-500/25"
                >
                  IRQ P1
                </button>
              </div>
            </div>

            <div className="rounded-2xl border-2 p-4 text-center transition-all duration-300" style={nodeStyle(cpuActive, ACCENT)}>
              <div dir="ltr" className="font-mono text-xs font-bold text-sky-300">CPU (Mini ISA)</div>
              <div className="text-[11px] text-zinc-300 mt-1">
                <span dir="ltr" className="font-mono">PC={snap.pc}</span> •{" "}
                <span dir="ltr" className="font-mono">R0={snap.registers.R0}</span>
              </div>
              <div
                dir="ltr"
                className="mt-2 inline-block rounded-full border px-2.5 py-0.5 font-mono text-[11px] font-bold"
                style={{
                  borderColor: snap.flags.MODE === 1 ? "#34d39966" : "#fb718588",
                  color: snap.flags.MODE === 1 ? "#34d399" : "#fb7185",
                  backgroundColor: snap.flags.MODE === 1 ? "#34d39918" : "#fb718518",
                }}
              >
                {snap.flags.MODE === 1 ? "USER (1)" : "KERNEL (0)"}
              </div>
            </div>

            <div
              className="rounded-2xl border-2 p-4 text-center transition-all duration-300"
              style={nodeStyle(cacheHit || cacheMiss, cacheHit ? "#34d399" : "#fbbf24")}
            >
              <div dir="ltr" className="font-mono text-xs font-bold text-amber-300">Cache ({snap.cachePolicy})</div>
              <div className="text-[11px] text-zinc-300 mt-1">
                {cacheHit ? "HIT ✓ مسار سريع" : cacheMiss ? "MISS ✕ جلب من RAM" : "بانتظار LOAD/STORE"}
              </div>
              <div dir="ltr" className="mt-2 font-mono text-[11px] text-white tabular-nums">
                Hit: {snap.cacheHitRatio.toFixed(1)}% ({snap.cacheHits}/{snap.cacheTotal})
              </div>
            </div>

            <div className="rounded-2xl border-2 p-4 text-center transition-all duration-300" style={nodeStyle(ramActive, "#a78bfa")}>
              <div dir="ltr" className="font-mono text-xs font-bold text-violet-300">Main Memory (RAM)</div>
              <div className="text-[11px] text-zinc-300 mt-1">64 عنواناً • Write-Through</div>
              <div dir="ltr" className="mt-2 font-mono text-[11px] text-white tabular-nums">
                RAM[20]={snap.ram[20]} | RAM[25]={snap.ram[25]}
              </div>
            </div>
          </div>

          {/* * Common System Bus bar */}
          <div className="mt-4 flex items-center gap-2">
            <div className="h-[2px] flex-1 bg-gradient-to-l from-rose-400/50 via-sky-400/70 to-violet-400/50" />
            <span dir="ltr" className="font-mono text-[10px] text-zinc-300 px-2">
              COMMON SYSTEM BUS (Address • Data • Control)
            </span>
            <div className="h-[2px] flex-1 bg-gradient-to-r from-rose-400/50 via-sky-400/70 to-violet-400/50" />
          </div>

          {/* * Live Narrator Strip */}
          <div className="mt-3 rounded-xl border border-white/10 bg-white/[0.04] px-3.5 py-2.5 text-xs sm:text-sm text-zinc-100">
            {snap.lastReport.narrationAr}
          </div>
        </div>
      </SpotlightCard>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* * Dual-Mode & Step Priority Formula Card */}
        <FormulaCard
          titleAr="أولوية دالة step() الموحدة في core/system.py"
          accent={ACCENT}
          formula="1. IRET  →  2. Auto-Timer  →  3. IRQ (if enabled)  →  4. CPU"
          arabicExplanation="كل دورة في النظام الموحّد تتّبع ترتيباً حتمياً يمنع ضياع المقاطعات ويضمن عودة المعالج دائماً من نمط النواة (KERNEL=0) إلى المستخدم (USER=1)."
          symbols={[
            { symbol: "MODE=1", meaningAr: "نمط المستخدم (User Mode) لتنفيذ البرنامج" },
            { symbol: "MODE=0", meaningAr: "نمط النواة (Kernel Mode) داخل روتين ISR" },
            { symbol: "IRET", meaningAr: "استعادة السياق والعودة للبرنامج الأصلي" },
            { symbol: "CB", meaningAr: "ربط LOAD/STORE بالذاكرة المخبئية فوراً" },
          ]}
          liveExample={`Cycle=${snap.cycle} | Phase=${snap.lastReport.phase} | MODE=${snap.flags.MODE}`}
        />

        {/* * Storage Hierarchy Table (Ch. 1) */}
        <SpotlightCard accent={ACCENT} className="p-4 sm:p-5">
          <BorderBeam color={ACCENT} />
          <div className="flex items-center gap-2 mb-3">
            <Layers className="h-4 w-4 text-sky-300" />
            <h3 className="text-sm font-bold text-white">هرم التخزين في الفصل الأول (Storage Hierarchy)</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-right">
              <thead>
                <tr className="border-b border-white/12 text-zinc-300">
                  <th className="pb-2 pl-2">المستوى</th>
                  <th className="pb-2 pl-2">الزمن التقريبي</th>
                  <th className="pb-2">تمثيله في مشروعنا</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/8">
                {STORAGE_HIERARCHY.map((row) => (
                  <tr key={row.level} className="hover:bg-white/[0.03]">
                    <td className="py-2 pl-2 font-semibold text-white">{row.level}</td>
                    <td dir="ltr" className="py-2 pl-2 font-mono text-sky-300 whitespace-nowrap">{row.time}</td>
                    <td className="py-2 text-zinc-300">{row.roleAr}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-3 flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2 text-[11px] text-zinc-300">
            <Shield className="h-3.5 w-3.5 text-sky-300 shrink-0" />
            تم فصل <code dir="ltr" className="font-mono text-white">core/</code> (العتاد) عن <code dir="ltr" className="font-mono text-white">ui/</code> لتطبيق التصميم الطبقي (Ch. 2).
          </div>
        </SpotlightCard>
      </div>
    </div>
  );
}
