"use client";

import React from "react";
import { Layers, RotateCcw, SkipForward } from "lucide-react";
import type { CachePolicy } from "@/engine/cache";
import { TEAM_TABS } from "@/engine/projectData";
import type { SimulatorSnapshot } from "@/hooks/useSimulatorState";
import { SpotlightCard } from "../ui/SpotlightCard";
import { BorderBeam } from "../ui/BorderBeam";
import { SpecularButton } from "../ui/SpecularButton";
import { AnimatedCircularProgressBar } from "../ui/AnimatedCircularProgressBar";
import { GlassSlider } from "../ui/GlassControls";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[3].accent; // #fbbf24 Amber

// * Tab 4 — Ismail Ibrahim Sulaiman Al-Kouz (230606): Cache Lines, LRU/FIFO, T_cache/T_ram Sliders & AMAT
export function Tab4Cache({
  snap,
  onConfigureCache,
  onStepMany,
  onReset,
}: {
  snap: SimulatorSnapshot;
  onConfigureCache: (opts: {
    capacity?: number;
    policy?: CachePolicy;
    cacheTime?: number;
    ramTime?: number;
    preserveReset?: boolean;
  }) => void;
  onStepMany: (count: number) => void;
  onReset: () => void;
}) {
  const missRate = snap.cacheTotal > 0 ? snap.cacheMisses / snap.cacheTotal : 0;
  const liveAmat = snap.cacheTotal > 0 ? snap.cacheTime + missRate * snap.ramTime : snap.cacheTime;

  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 04 • {TEAM_TABS[3].nameEn} ({TEAM_TABS[3].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              الذاكرة المخبئية (Write-Through) وسياسات LRU / FIFO
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <SpecularButton accent={ACCENT} onClick={() => onStepMany(10)}>
              <SkipForward className="h-4 w-4" /> نفّذ 10 دورات
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onReset}>
              <RotateCcw className="h-4 w-4" /> تصفير
            </SpecularButton>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
          {/* * Controls: Policy + Capacity + Latency Sliders (replacing grade-scale toggle) */}
          <div className="lg:col-span-5 space-y-4">
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 space-y-4">
              <div>
                <div className="text-xs font-medium text-zinc-300 mb-2">سياسة الاستبدال (Replacement Policy)</div>
                <div className="grid grid-cols-2 gap-2">
                  {(["LRU", "FIFO"] as CachePolicy[]).map((pol) => {
                    const active = snap.cachePolicy === pol;
                    return (
                      <button
                        key={pol}
                        type="button"
                        onClick={() => onConfigureCache({ policy: pol, preserveReset: true })}
                        className="rounded-xl border py-2 font-mono text-sm font-bold transition"
                        style={
                          active
                            ? { borderColor: ACCENT, backgroundColor: `${ACCENT}24`, color: "#ffffff" }
                            : { borderColor: "rgba(255,255,255,0.12)", backgroundColor: "rgba(255,255,255,0.03)", color: "#a1a1aa" }
                        }
                      >
                        {pol}
                      </button>
                    );
                  })}
                </div>
              </div>

              <GlassSlider
                label="سعة الذاكرة المخبئية (Cache Lines)"
                value={snap.cacheCapacity}
                min={1}
                max={8}
                step={1}
                unit="Lines"
                accent={ACCENT}
                onChange={(v) => onConfigureCache({ capacity: v })}
              />
              <GlassSlider
                label="زمن الوصول للكاش (T_cache)"
                value={snap.cacheTime}
                min={1}
                max={5}
                step={0.5}
                unit="cyc"
                accent={ACCENT}
                onChange={(v) => onConfigureCache({ cacheTime: v, preserveReset: true })}
              />
              <GlassSlider
                label="زمن عقوبة الإخفاق في RAM (T_ram)"
                value={snap.ramTime}
                min={5}
                max={50}
                step={1}
                unit="cyc"
                accent={ACCENT}
                onChange={(v) => onConfigureCache({ ramTime: v, preserveReset: true })}
              />
            </div>

            {/* * Hit Ratio Circular Gauge */}
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 flex items-center justify-around gap-3">
              <AnimatedCircularProgressBar
                value={snap.cacheHitRatio}
                color={ACCENT}
                label={`${snap.cacheHitRatio.toFixed(1)}%`}
                sublabel="Hit Ratio"
              />
              <div className="space-y-1.5 text-xs">
                <div>إجمالي الوصول: <span dir="ltr" className="font-mono font-bold text-white tabular-nums">{snap.cacheTotal}</span></div>
                <div>الإصابات (Hits): <span dir="ltr" className="font-mono font-bold text-emerald-300 tabular-nums">{snap.cacheHits}</span></div>
                <div>الإخفاقات (Misses): <span dir="ltr" className="font-mono font-bold text-amber-300 tabular-nums">{snap.cacheMisses}</span></div>
                <div>AMAT الحي: <span dir="ltr" className="font-mono font-bold text-white tabular-nums">{liveAmat.toFixed(2)} cyc</span></div>
              </div>
            </div>
          </div>

          {/* * Live Cache Lines Table */}
          <div className="lg:col-span-7">
            <div className="relative rounded-xl border border-white/12 bg-[#0F1117]/80 p-4">
              <BorderBeam color={ACCENT} />
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <Layers className="h-4 w-4 text-amber-300" />
                  <h3 className="text-sm font-bold text-white">حالة أسطر الذاكرة المخبئية ({snap.cacheCapacity} أسطر)</h3>
                </div>
                <span className="text-[11px] text-zinc-400">Write-Through متزامنة مع RAM</span>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-center">
                  <thead>
                    <tr className="border-b border-white/12 text-zinc-300">
                      <th className="pb-2">السطر</th>
                      <th className="pb-2">Valid</th>
                      <th className="pb-2">عنوان RAM</th>
                      <th className="pb-2">القيمة</th>
                      <th className="pb-2">Last Used (LRU)</th>
                      <th className="pb-2">Inserted At (FIFO)</th>
                    </tr>
                  </thead>
                  <tbody dir="ltr" className="divide-y divide-white/8 font-mono tabular-nums">
                    {snap.cacheLines.map((ln) => (
                      <tr key={ln.index} className={ln.valid ? "bg-amber-500/[0.06]" : "opacity-55"}>
                        <td className="py-2 font-bold text-amber-300">L{ln.index}</td>
                        <td className="py-2">{ln.valid ? "1" : "0"}</td>
                        <td className="py-2 text-white font-semibold">{ln.address !== null ? `[${ln.address}]` : "—"}</td>
                        <td className="py-2 text-emerald-300">{ln.valid ? ln.value : "—"}</td>
                        <td className="py-2 text-zinc-200">{ln.valid ? ln.lastUsed : "—"}</td>
                        <td className="py-2 text-zinc-200">{ln.valid ? ln.insertedAt : "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </SpotlightCard>

      <FormulaCard
        titleAr="معادلة متوسط زمن الوصول للذاكرة (AMAT)"
        accent={ACCENT}
        formula="AMAT = T_cache + (Miss Rate × T_ram)"
        arabicExplanation="كلما زادت نسبة الإصابة (Hit Ratio) انخفض معدل الإخفاق واقترب زمن الوصول المتوسط من سرعة الكاش الفائقة بدلاً من انتظار RAM البطيئة."
        symbols={[
          { symbol: "T_cache", meaningAr: "زمن البحث والوصول في الذاكرة المخبئية (دورات)" },
          { symbol: "Miss Rate", meaningAr: "نسبة الإخفاق = Misses ÷ (Hits + Misses)" },
          { symbol: "T_ram", meaningAr: "عقوبة الإخفاق للوصول إلى الذاكرة الرئيسية" },
          { symbol: "Write-Through", meaningAr: "كل STORE تُحدّث الكاش وRAM معاً بنفس اللحظة" },
        ]}
        liveExample={`${snap.cacheTime.toFixed(1)} + (${missRate.toFixed(4)} × ${snap.ramTime.toFixed(1)}) = ${liveAmat.toFixed(2)} cycles`}
      />
    </div>
  );
}
