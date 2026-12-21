"use client";

import React from "react";
import { Cpu, PlayCircle, RotateCcw, SkipForward, Wrench } from "lucide-react";
import { MINI_ISA_DOCS, PRESET_PROGRAMS } from "@/engine/cpu";
import { TEAM_TABS } from "@/engine/projectData";
import type { SimulatorSnapshot } from "@/hooks/useSimulatorState";
import { SpotlightCard } from "../ui/SpotlightCard";
import { SpecularButton } from "../ui/SpecularButton";
import { GlassSelect } from "../ui/GlassControls";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[1].accent; // #34d399 Emerald

// * Tab 2 — Ali Hasan Mohammad Al-Otoom (242038): CPU, Mini ISA, 4 Presets & 64-Word RAM
export function Tab2Cpu({
  snap,
  presetName,
  sourceCode,
  onChangeSource,
  onSelectPreset,
  onAssemble,
  onStep,
  onRunToHalt,
  onReset,
}: {
  snap: SimulatorSnapshot;
  presetName: string;
  sourceCode: string;
  onChangeSource: (src: string) => void;
  onSelectPreset: (name: string) => void;
  onAssemble: (src: string) => void;
  onStep: () => void;
  onRunToHalt: () => void;
  onReset: () => void;
}) {
  const presetOptions = Object.keys(PRESET_PROGRAMS).map((k) => ({ value: k, label: k }));

  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 02 • {TEAM_TABS[1].nameEn} ({TEAM_TABS[1].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              محاكي المعالج ودورة Fetch-Decode-Execute
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <SpecularButton accent={ACCENT} onClick={onStep}>
              <SkipForward className="h-4 w-4" /> خطوة
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onRunToHalt}>
              <PlayCircle className="h-4 w-4" /> تشغيل حتى HALT
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={onReset}>
              <RotateCcw className="h-4 w-4" /> تصفير
            </SpecularButton>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          {/* * Assembly Editor + Presets */}
          <div className="lg:col-span-6 space-y-3">
            <div className="grid grid-cols-1 sm:grid-cols-12 gap-2 items-end">
              <div className="sm:col-span-8">
                <GlassSelect
                  label="البرامج النموذجية (4 قوالب جاهزة)"
                  value={presetName}
                  options={presetOptions}
                  onChange={onSelectPreset}
                />
              </div>
              <div className="sm:col-span-4">
                <SpecularButton
                  accent={ACCENT}
                  className="w-full"
                  onClick={() => onAssemble(sourceCode)}
                >
                  <Wrench className="h-4 w-4" /> تجميع الكود
                </SpecularButton>
              </div>
            </div>

            <div>
              <label className="block text-xs text-zinc-300 font-medium mb-1">
                محرر لغة Mini ISA (يدعم التعليقات و#DATA وLabels)
              </label>
              <textarea
                dir="ltr"
                value={sourceCode}
                onChange={(e) => onChangeSource(e.target.value)}
                rows={11}
                spellCheck={false}
                className="w-full rounded-xl border border-white/15 bg-[#0F1117]/95 p-3 font-mono text-xs text-emerald-200 leading-relaxed outline-none focus:border-emerald-400/60"
              />
            </div>

            {/* * Highlighted Program Memory (Text segment) */}
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-3 max-h-48 overflow-y-auto">
              <div className="text-[11px] font-bold text-zinc-300 mb-2">
                ذاكرة التعليمات (Text Segment — السطر النشط PC={snap.pc})
              </div>
              <div dir="ltr" className="space-y-1 font-mono text-xs">
                {snap.instructions.map((ins) => {
                  const active = ins.address === snap.pc && snap.flags.HALT === 0;
                  return (
                    <div
                      key={ins.address}
                      className={`flex items-center gap-2 rounded-md px-2 py-1 ${
                        active
                          ? "bg-emerald-500/20 text-emerald-200 border border-emerald-400/40 font-bold"
                          : "text-zinc-300"
                      }`}
                    >
                      <span className="w-6 text-zinc-500 tabular-nums">[{ins.address}]</span>
                      <span>{ins.raw}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>

          {/* * Registers, Flags & 64-Word RAM Grid */}
          <div className="lg:col-span-6 space-y-4">
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4">
              <div className="flex items-center gap-2 mb-3">
                <Cpu className="h-4 w-4 text-emerald-300" />
                <span className="text-sm font-bold text-white">السجلات والأعلام (Registers &amp; Flags)</span>
              </div>
              <div dir="ltr" className="grid grid-cols-3 sm:grid-cols-4 gap-2">
                <div className="rounded-lg border border-white/10 bg-white/[0.04] p-2 text-center">
                  <div className="text-[10px] text-zinc-400">PC</div>
                  <div className="font-mono text-base font-bold text-emerald-300 tabular-nums">{snap.pc}</div>
                </div>
                {(["ACC", "R0", "R1", "R2", "R3"] as const).map((r) => (
                  <div key={r} className="rounded-lg border border-white/10 bg-white/[0.04] p-2 text-center">
                    <div className="text-[10px] text-zinc-400">{r}</div>
                    <div className="font-mono text-base font-bold text-white tabular-nums">{snap.registers[r]}</div>
                  </div>
                ))}
                <div className="col-span-2 rounded-lg border border-white/10 bg-white/[0.04] p-2 text-center">
                  <div className="text-[10px] text-zinc-400">IR</div>
                  <div className="font-mono text-xs font-bold text-emerald-200 truncate">{snap.ir}</div>
                </div>
              </div>

              <div dir="ltr" className="mt-3 grid grid-cols-4 gap-2">
                {(["Z", "N", "HALT", "MODE"] as const).map((f) => {
                  const val = snap.flags[f];
                  const active = f === "MODE" ? val === 0 : val === 1;
                  return (
                    <div
                      key={f}
                      className="rounded-lg border px-2 py-1.5 text-center font-mono text-xs font-bold tabular-nums"
                      style={{
                        borderColor: active ? "#34d39977" : "rgba(255,255,255,0.12)",
                        backgroundColor: active ? "#34d39920" : "rgba(255,255,255,0.03)",
                        color: active ? "#6ee7b7" : "#d4d4d8",
                      }}
                    >
                      {f}={val}
                    </div>
                  );
                })}
              </div>
            </div>

            {/* * 64-Word RAM Grid */}
            <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-bold text-white">الذاكرة الرئيسية (RAM — 64 كلمة)</span>
                <span className="text-[11px] text-emerald-300">القيم ≠ 0 مميزة</span>
              </div>
              <div dir="ltr" className="grid grid-cols-8 gap-1">
                {snap.ram.map((val, addr) => {
                  const hot = val !== 0;
                  return (
                    <div
                      key={addr}
                      className={`rounded-md border px-1 py-1 text-center font-mono text-[10px] tabular-nums ${
                        hot
                          ? "border-emerald-400/50 bg-emerald-500/18 text-white font-bold"
                          : "border-white/8 bg-white/[0.02] text-zinc-400"
                      }`}
                      title={`RAM[${addr}] = ${val}`}
                    >
                      <div className="text-[8px] text-zinc-500">{addr}</div>
                      <div>{val}</div>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </SpotlightCard>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <FormulaCard
          titleAr="دورة Fetch → Decode → Execute"
          accent={ACCENT}
          formula="IR = Text[PC];  PC = PC + 1;  Execute(IR)"
          arabicExplanation="يجلب المعالج التعليمة عند العنوان PC، ثم يزيد عداد البرنامج تمهيداً للدورة التالية، ثم يفكّ تشفيرها وينفّذها مع تحديث الأعلام."
          symbols={[
            { symbol: "Z (Zero)", meaningAr: "يساوي 1 إذا كانت نتيجة الحساب = 0" },
            { symbol: "N (Negative)", meaningAr: "يساوي 1 إذا كانت النتيجة سالبة" },
            { symbol: "HALT", meaningAr: "يساوي 1 عند التوقف النظيف للبرنامج" },
            { symbol: "#DATA a=v", meaningAr: "تهيئة قسم البيانات في RAM قبل التشغيل" },
          ]}
          liveExample={`PC=${snap.pc} | ACC=${snap.registers.ACC} | Z=${snap.flags.Z} | N=${snap.flags.N}`}
        />

        <SpotlightCard accent={ACCENT} className="p-4 sm:p-5">
          <h3 className="text-sm font-bold text-white mb-3">مجموعة تعليمات Mini ISA (9 تعليمات)</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-right">
              <thead>
                <tr className="border-b border-white/12 text-zinc-300">
                  <th className="pb-2 pl-2">التعليمة</th>
                  <th className="pb-2 pl-2">الصيغة</th>
                  <th className="pb-2">الوظيفة</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/8">
                {MINI_ISA_DOCS.map((ins) => (
                  <tr key={ins.opcode}>
                    <td dir="ltr" className="py-1.5 pl-2 font-mono font-bold text-emerald-300">{ins.opcode}</td>
                    <td dir="ltr" className="py-1.5 pl-2 font-mono text-zinc-200 whitespace-nowrap">{ins.syntax}</td>
                    <td className="py-1.5 text-zinc-300">{ins.descAr}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </SpotlightCard>
      </div>
    </div>
  );
}
