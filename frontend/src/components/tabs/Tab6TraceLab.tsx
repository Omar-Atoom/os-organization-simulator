"use client";

import React, { useRef, useState } from "react";
import { Download, Play, Upload } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { PolicyComparisonRow } from "@/engine/cache";
import {
  TEAM_TABS,
  TRACE_A_LOCALITY,
  TRACE_B_THRASHING,
  TRACE_C_MIXED,
  VERIFIED_BENCHMARKS,
} from "@/engine/projectData";
import { runBenchmarkComparison } from "@/lib/api";
import { SpotlightCard } from "../ui/SpotlightCard";
import { BorderBeam } from "../ui/BorderBeam";
import { SpecularButton } from "../ui/SpecularButton";
import { GlassSlider } from "../ui/GlassControls";
import { FormulaCard } from "../ui/FormulaCard";

const ACCENT = TEAM_TABS[5].accent; // #2dd4bf Teal

// * Custom Obsidian Dark Glass Tooltip for Recharts
function GlassChartTooltip({
  active,
  payload,
  label,
  unit = "",
}: {
  active?: boolean;
  payload?: Array<{ name: string; value: number; color: string }>;
  label?: string | number;
  unit?: string;
}) {
  if (!active || !payload || payload.length === 0) return null;
  return (
    <div className="rounded-xl border border-white/20 bg-[#161922]/95 px-3 py-2 shadow-2xl backdrop-blur-xl text-xs">
      <div className="font-bold text-white mb-1">السعة: {label} أسطر</div>
      {payload.map((entry) => (
        <div key={entry.name} className="flex items-center justify-between gap-4 py-0.5">
          <span className="flex items-center gap-1.5 text-zinc-200">
            <span className="h-2 w-2 rounded-full" style={{ backgroundColor: entry.color }} />
            {entry.name}
          </span>
          <span dir="ltr" className="font-mono font-bold text-white tabular-nums">
            {entry.value}
            {unit}
          </span>
        </div>
      ))}
    </div>
  );
}

// * Tab 6 — Ameen Abdulmonem Ahmad Attiyat (240343): Trace Lab, Recharts Interactive Charts & CSV Upload/Download
export function Tab6TraceLab() {
  const [traceText, setTraceText] = useState(TRACE_B_THRASHING.join(", "));
  const [cacheTime, setCacheTime] = useState(1.0);
  const [ramTime, setRamTime] = useState(20.0);
  const [rows, setRows] = useState<PolicyComparisonRow[]>(VERIFIED_BENCHMARKS.traceB);
  const [sourceLabel, setSourceLabel] = useState<string>("البيانات المرجعية المعتمدة");
  const [loading, setLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const parseTrace = (raw: string): number[] =>
    raw
      .split(/[\s,;]+/)
      .map((tok) => parseInt(tok.trim(), 10))
      .filter((n) => !Number.isNaN(n) && n >= 0 && n < 256);

  const handleRun = async (customRaw?: string) => {
    const parsed = parseTrace(customRaw ?? traceText);
    if (parsed.length === 0) {
      setStatusMsg("يرجى إدخال أرقام عناوين صحيحة بين 0 و255 مفصولة بفواصل أو مسافات.");
      return;
    }
    setLoading(true);
    setStatusMsg(null);
    const res = await runBenchmarkComparison(parsed, [2, 4, 8], cacheTime, ramTime);
    setRows(res.rows);
    setSourceLabel(
      res.source === "server"
        ? `تم الحساب عبر API الخادم (${res.totalAccesses} وصولاً)`
        : `تم الحساب بالمحرك المحلي الاحتياطي (${res.totalAccesses} وصولاً)`
    );
    setLoading(false);
  };

  const handleDownloadCsv = () => {
    const header = "capacity,lru_hits,lru_misses,lru_hit_ratio,lru_amat,fifo_hits,fifo_misses,fifo_hit_ratio,fifo_amat";
    const lines = rows.map(
      (r) =>
        `${r.capacity},${r.lru_hits},${r.lru_misses},${r.lru_hit_ratio},${r.lru_amat},${r.fifo_hits},${r.fifo_misses},${r.fifo_hit_ratio},${r.fifo_amat}`
    );
    const blob = new Blob(["\uFEFF" + [header, ...lines].join("\n")], {
      type: "text/csv;charset=utf-8;",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "cache_lru_vs_fifo_comparison.csv";
    a.click();
    URL.revokeObjectURL(url);
    setStatusMsg("تم تنزيل ملف CSV بنجاح.");
  };

  const handleUploadCsv = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const text = await file.text();
    const nums = parseTrace(text);
    if (nums.length === 0) {
      setStatusMsg("لم يُعثر على عناوين رقمية صالحة داخل الملف المرفوع.");
      return;
    }
    const joined = nums.slice(0, 300).join(", ");
    setTraceText(joined);
    await handleRun(joined);
    e.target.value = "";
  };

  const cap4 = rows.find((r) => r.capacity === 4) ?? rows[0];

  return (
    <div className="space-y-5">
      <SpotlightCard accent={ACCENT} className="p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <span dir="ltr" className="font-mono text-[11px] font-bold" style={{ color: ACCENT }}>
              TAB 06 • {TEAM_TABS[5].nameEn} ({TEAM_TABS[5].studentId})
            </span>
            <h2 className="text-lg sm:text-xl font-extrabold text-white mt-0.5">
              مختبر التتبع (Trace Mode) والرسوم التفاعلية وCSV
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <input
              ref={fileRef}
              type="file"
              accept=".csv,.txt"
              onChange={handleUploadCsv}
              className="hidden"
            />
            <SpecularButton variant="ghost" onClick={() => fileRef.current?.click()}>
              <Upload className="h-4 w-4" /> رفع CSV
            </SpecularButton>
            <SpecularButton variant="ghost" onClick={handleDownloadCsv}>
              <Download className="h-4 w-4" /> تنزيل CSV
            </SpecularButton>
            <SpecularButton accent={ACCENT} onClick={() => handleRun()} disabled={loading}>
              <Play className="h-4 w-4" /> {loading ? "جاري المقارنة..." : "شغّل المقارنة"}
            </SpecularButton>
          </div>
        </div>

        {/* * Quick Trace Preset Buttons */}
        <div className="flex flex-wrap items-center gap-2 mb-3">
          <span className="text-xs text-zinc-400">قوالب سريعة:</span>
          {[
            { label: "Trace A (Locality 22)", data: TRACE_A_LOCALITY },
            { label: "Trace B (Thrashing 12)", data: TRACE_B_THRASHING },
            { label: "Trace C (Mixed 32)", data: TRACE_C_MIXED },
          ].map((preset) => (
            <button
              key={preset.label}
              type="button"
              onClick={() => {
                const raw = preset.data.join(", ");
                setTraceText(raw);
                void handleRun(raw);
              }}
              className="rounded-lg border border-white/15 bg-white/[0.04] px-3 py-1 text-xs font-semibold text-zinc-200 hover:border-teal-400/50 hover:text-white transition"
            >
              {preset.label}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          <div className="lg:col-span-8">
            <label className="block text-xs text-zinc-300 font-medium mb-1">
              سلسلة عناوين الذاكرة (مفصولة بفواصل أو مسافات)
            </label>
            <textarea
              dir="ltr"
              rows={3}
              value={traceText}
              onChange={(e) => setTraceText(e.target.value)}
              className="w-full rounded-xl border border-white/15 bg-[#0F1117]/95 p-3 font-mono text-xs text-teal-200 outline-none focus:border-teal-400/60"
            />
          </div>
          <div className="lg:col-span-4 rounded-xl border border-white/12 bg-[#0F1117]/80 p-3 space-y-3">
            <GlassSlider label="T_cache" value={cacheTime} min={1} max={5} step={0.5} unit="cyc" accent={ACCENT} onChange={setCacheTime} />
            <GlassSlider label="T_ram" value={ramTime} min={5} max={50} step={1} unit="cyc" accent={ACCENT} onChange={setRamTime} />
          </div>
        </div>

        {statusMsg && (
          <div className="mt-3 rounded-xl border border-teal-400/35 bg-teal-500/12 px-3 py-2 text-xs text-teal-100">
            {statusMsg}
          </div>
        )}
        <div className="mt-2 text-[11px] text-zinc-400">{sourceLabel}</div>
      </SpotlightCard>

      {/* * Interactive Recharts Pair */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <SpotlightCard accent={ACCENT} className="p-4 sm:p-5">
          <BorderBeam color={ACCENT} />
          <h3 className="text-sm font-bold text-white mb-3">نسبة الإصابة Hit Ratio (%) — LRU مقابل FIFO</h3>
          <div dir="ltr" className="h-[260px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                <XAxis dataKey="capacity" stroke="#a1a1aa" fontSize={12} />
                <YAxis domain={[0, 100]} stroke="#a1a1aa" fontSize={12} />
                <Tooltip content={<GlassChartTooltip unit="%" />} cursor={{ fill: "rgba(255,255,255,0.04)" }} />
                <Legend wrapperStyle={{ fontSize: "12px", color: "#e4e4e7" }} />
                <Bar dataKey="lru_hit_ratio" name="LRU Hit %" fill="#34d399" radius={[6, 6, 0, 0]} />
                <Bar dataKey="fifo_hit_ratio" name="FIFO Hit %" fill="#fbbf24" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SpotlightCard>

        <SpotlightCard accent={ACCENT} className="p-4 sm:p-5">
          <h3 className="text-sm font-bold text-white mb-3">متوسط زمن الوصول AMAT (دورات — الأقل أفضل)</h3>
          <div dir="ltr" className="h-[260px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rows} margin={{ top: 8, right: 12, left: -12, bottom: 4 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.08)" />
                <XAxis dataKey="capacity" stroke="#a1a1aa" fontSize={12} />
                <YAxis stroke="#a1a1aa" fontSize={12} />
                <Tooltip content={<GlassChartTooltip unit=" cyc" />} cursor={{ fill: "rgba(255,255,255,0.04)" }} />
                <Legend wrapperStyle={{ fontSize: "12px", color: "#e4e4e7" }} />
                <Bar dataKey="lru_amat" name="LRU AMAT" fill="#2dd4bf" radius={[6, 6, 0, 0]} />
                <Bar dataKey="fifo_amat" name="FIFO AMAT" fill="#fb7185" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </SpotlightCard>
      </div>

      <FormulaCard
        titleAr="معادلة نسبة الإصابة وتفوّق السياسة"
        accent={ACCENT}
        formula="Hit Ratio (%) = (Hits ÷ (Hits + Misses)) × 100"
        arabicExplanation="تعتمد LRU على حداثة آخر استخدام للعنوان فتبقي المجموعة النشطة داخل الكاش، بينما قد تطرد FIFO عنواناً لا يزال قيد الاستخدام."
        symbols={[
          { symbol: "Hits", meaningAr: "عدد مرات إيجاد العنوان داخل الكاش" },
          { symbol: "Misses", meaningAr: "عدد مرات الإخفاق والرجوع لـ RAM" },
          { symbol: "CSV", meaningAr: "تصدير مباشر مع BOM لدعم العربية في Excel" },
          { symbol: "API+FB", meaningAr: "اتصال /api/benchmarks مع بديل محلي فوري" },
        ]}
        liveExample={
          cap4
            ? `Cap=${cap4.capacity}: LRU=${cap4.lru_hit_ratio}% (AMAT ${cap4.lru_amat}) vs FIFO=${cap4.fifo_hit_ratio}% (AMAT ${cap4.fifo_amat})`
            : "—"
        }
      />
    </div>
  );
}
