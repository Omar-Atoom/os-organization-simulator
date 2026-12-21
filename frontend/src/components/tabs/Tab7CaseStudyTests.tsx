"use client";

import React, { useState } from "react";
import { BookOpen, CheckCircle2, FlaskConical } from "lucide-react";
import {
  SYLLABUS_CHAPTERS,
  TEAM_TABS,
  UNIT_TESTS_MATRIX,
  VERIFIED_BENCHMARKS,
} from "@/engine/projectData";
import { SpotlightCard } from "../ui/SpotlightCard";
import { BorderBeam } from "../ui/BorderBeam";
import { AnimatedCircularProgressBar } from "../ui/AnimatedCircularProgressBar";
import { GlassAccordion } from "../ui/GlassControls";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[6].accent; // #818cf8 Indigo

// * Tab 7 — Rasool Ibrahim Mohammad Al-Khazaaleh (242653): Case Study, 14/14 Tests & Ch. 1-7 Mapping
export function Tab7CaseStudyTests() {
  const [selectedTrace, setSelectedTrace] = useState<"traceA" | "traceB" | "traceC">("traceB");
  const rows = VERIFIED_BENCHMARKS[selectedTrace];

  const traceTitles = {
    traceA: "Trace A — Locality Loop (22 وصولاً)",
    traceB: "Trace B — Thrashing Pattern (12 وصولاً)",
    traceC: "Trace C — Hot-Set + Streaming (32 وصولاً)",
  };

  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 07 • {TEAM_TABS[6].nameEn} ({TEAM_TABS[6].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              دراسة الحالة المقارنة والاختبارات الآلية (14/14) وربط الفصول
            </h2>
          </div>
          <div className="flex flex-wrap gap-2">
            {(["traceA", "traceB", "traceC"] as const).map((k) => {
              const active = selectedTrace === k;
              return (
                <button
                  key={k}
                  type="button"
                  onClick={() => setSelectedTrace(k)}
                  className="rounded-xl border px-3 py-1.5 text-xs font-bold transition"
                  style={
                    active
                      ? { borderColor: ACCENT, backgroundColor: `${ACCENT}26`, color: "#fff" }
                      : { borderColor: "rgba(255,255,255,0.12)", backgroundColor: "rgba(255,255,255,0.03)", color: "#a1a1aa" }
                  }
                >
                  {k === "traceA" ? "Trace A" : k === "traceB" ? "Trace B" : "Trace C"}
                </button>
              );
            })}
          </div>
        </div>

        {/* * Official Case Study Table */}
        <div className="rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 mb-5">
          <div className="flex items-center gap-2 mb-3">
            <FlaskConical className="h-4 w-4 text-indigo-300" />
            <h3 className="text-sm font-bold text-white">{traceTitles[selectedTrace]}</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-center">
              <thead>
                <tr className="border-b border-white/12 text-zinc-300">
                  <th className="pb-2">السعة</th>
                  <th className="pb-2">LRU Hits/Misses</th>
                  <th className="pb-2">LRU Hit %</th>
                  <th className="pb-2">LRU AMAT</th>
                  <th className="pb-2">FIFO Hits/Misses</th>
                  <th className="pb-2">FIFO Hit %</th>
                  <th className="pb-2">FIFO AMAT</th>
                </tr>
              </thead>
              <tbody dir="ltr" className="divide-y divide-white/8 font-mono tabular-nums">
                {rows.map((r) => (
                  <tr key={r.capacity} className={r.lru_hit_ratio > r.fifo_hit_ratio ? "bg-indigo-500/[0.09]" : ""}>
                    <td className="py-2 font-bold text-white">{r.capacity} Lines</td>
                    <td className="py-2 text-emerald-300">{r.lru_hits} / {r.lru_misses}</td>
                    <td className="py-2 font-bold text-emerald-300">{r.lru_hit_ratio.toFixed(2)}%</td>
                    <td className="py-2 text-zinc-100">{r.lru_amat.toFixed(2)}</td>
                    <td className="py-2 text-amber-300">{r.fifo_hits} / {r.fifo_misses}</td>
                    <td className="py-2 font-bold text-amber-300">{r.fifo_hit_ratio.toFixed(2)}%</td>
                    <td className="py-2 text-zinc-100">{r.fifo_amat.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* * 14/14 Automated Unit Tests Matrix */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-start">
          <div className="lg:col-span-4 relative rounded-xl border border-white/12 bg-[#0F1117]/80 p-5 flex flex-col items-center text-center gap-3">
            <BorderBeam color="#34d399" />
            <AnimatedCircularProgressBar
              value={100}
              size={128}
              color="#34d399"
              label="14 / 14"
              sublabel="Passed OK"
            />
            <div>
              <h3 className="text-sm font-bold text-white">حزمة اختبارات unittest الآلية</h3>
              <p className="text-xs text-zinc-300 mt-1">
                تتحقق تلقائياً من حسابات CPU والأولويات ومعادلة AMAT وDual-Mode وقفل المقاطعات (Ch. 6).
              </p>
            </div>
          </div>

          <div className="lg:col-span-8 rounded-xl border border-white/12 bg-[#0F1117]/80 p-4 max-h-72 overflow-y-auto space-y-1.5">
            {UNIT_TESTS_MATRIX.map((t) => (
              <div
                key={t.name}
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-white/8 bg-white/[0.03] px-3 py-2 text-xs"
              >
                <div className="flex items-center gap-2 min-w-0">
                  <CheckCircle2 className="h-3.5 w-3.5 shrink-0 text-emerald-400" />
                  <span className="text-zinc-100 font-medium truncate">{t.focusAr}</span>
                </div>
                <code dir="ltr" className="font-mono text-[10px] text-indigo-300 shrink-0">
                  {t.file}
                </code>
              </div>
            ))}
          </div>
        </div>
      </SpotlightCard>

      {/* * Chapters 1-7 Syllabus Mapping Accordion */}
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex items-center gap-2 mb-3">
          <BookOpen className="h-4 w-4 text-indigo-300" />
          <h3 className="text-sm sm:text-base font-bold text-white">
            ربط فصول المنهج المقرر (Silberschatz 9th Ed. — Chapters 1–7)
          </h3>
        </div>
        <GlassAccordion
          accent={ACCENT}
          defaultOpenId="ch1"
          items={SYLLABUS_CHAPTERS.map((ch) => ({
            id: ch.id,
            badge: ch.id.toUpperCase(),
            title: ch.chapter,
            body: (
              <div className="space-y-1.5 text-xs sm:text-sm">
                <p><strong className="text-white">المفهوم النظري: </strong>{ch.theoryAr}</p>
                <p><strong className="text-indigo-300">التطبيق داخل المشروع: </strong>{ch.implAr}</p>
              </div>
            ),
          }))}
        />
      </SpotlightCard>

      <FormulaCard
        titleAr="معامل التسريع الناتج عن الذاكرة المخبئية (Speedup)"
        accent={ACCENT}
        formula="Speedup = T_ram ÷ AMAT_cache"
        arabicExplanation="بقسمة زمن الوصول المباشر إلى RAM على متوسط زمن الوصول بعد إضافة الكاش نثبت التحسّن الكمّي بدقة أمام لجنة المناقشة."
        symbols={[
          { symbol: "T_ram", meaningAr: "زمن الوصول الأساسي بدون كاش (20.0 دورة)" },
          { symbol: "AMAT", meaningAr: "المتوسط الفعلي بعد تفعيل الكاش (4.64 في Trace A)" },
          { symbol: "14/14", meaningAr: "نسبة نجاح اختبارات unittest الآلية" },
          { symbol: "Ch.1–7", meaningAr: "تغطية متكاملة لجميع فصول المساق المطلوبة" },
        ]}
        liveExample="Trace A (Cap=4): 20.0 ÷ 4.64 = 4.31× speedup"
      />
    </div>
  );
}
