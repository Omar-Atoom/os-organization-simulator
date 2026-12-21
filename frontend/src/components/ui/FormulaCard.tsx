"use client";

import React from "react";
import { Calculator } from "lucide-react";
import { SpotlightCard } from "./SpotlightCard";

// * FormulaCard: General formula + Arabic meaning + symbol legend + live example
export function FormulaCard({
  titleAr,
  formula,
  arabicExplanation,
  symbols,
  liveExample,
  accent = "#fbbf24",
}: {
  titleAr: string;
  formula: string;
  arabicExplanation: string;
  symbols: Array<{ symbol: string; meaningAr: string }>;
  liveExample: string;
  accent?: string;
}) {
  return (
    <SpotlightCard accent={accent} className="p-4 sm:p-5">
      <div className="flex items-center gap-2 mb-3">
        <Calculator className="h-4 w-4 shrink-0" style={{ color: accent }} />
        <h3 className="text-sm font-bold text-white">{titleAr}</h3>
      </div>

      {/* * Main Formula in LTR JetBrains Mono */}
      <div
        dir="ltr"
        className="rounded-xl border border-white/10 bg-[#0F1117]/90 px-4 py-3 text-center font-mono text-sm sm:text-base font-bold tabular-nums text-white"
        style={{ boxShadow: `inset 0 0 0 1px ${accent}28` }}
      >
        {formula}
      </div>

      <p className="mt-3 text-xs sm:text-sm text-zinc-200 leading-relaxed">
        <span className="font-semibold text-white">المعنى بالعربي: </span>
        {arabicExplanation}
      </p>

      {/* * Symbol Legend */}
      <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-2">
        {symbols.map((s) => (
          <div
            key={s.symbol}
            className="flex items-center gap-2 rounded-lg border border-white/10 bg-white/[0.03] px-2.5 py-1.5 text-xs"
          >
            <code
              dir="ltr"
              className="shrink-0 font-mono font-semibold"
              style={{ color: accent }}
            >
              {s.symbol}
            </code>
            <span className="text-zinc-300">{s.meaningAr}</span>
          </div>
        ))}
      </div>

      {/* * Live Calculated Example */}
      <div
        className="mt-3 rounded-xl border border-white/10 px-3 py-2 text-xs"
        style={{ backgroundColor: `${accent}12` }}
      >
        <span className="font-bold text-white">مثال حيّ بالأرقام الحالية: </span>
        <span dir="ltr" className="font-mono text-zinc-100 tabular-nums">
          {liveExample}
        </span>
      </div>
    </SpotlightCard>
  );
}
