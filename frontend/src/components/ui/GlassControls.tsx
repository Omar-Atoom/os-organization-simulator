"use client";

import React, { useState } from "react";
import { Check, ChevronDown } from "lucide-react";

// * GlassSlider: Dark range input with accent thumb and tabular LTR value badge
export function GlassSlider({
  label,
  value,
  min,
  max,
  step = 1,
  unit = "",
  accent = "#38bdf8",
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  unit?: string;
  accent?: string;
  onChange: (val: number) => void;
}) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center justify-between gap-2 text-xs">
        <span className="text-zinc-200 font-medium">{label}</span>
        <span
          dir="ltr"
          className="font-mono text-xs font-semibold tabular-nums px-2 py-0.5 rounded-md border border-white/10 bg-white/[0.04]"
          style={{ color: accent }}
        >
          {value}
          {unit ? ` ${unit}` : ""}
        </span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="glass-slider w-full cursor-pointer"
        style={{ ["--slider-accent" as string]: accent }}
      />
    </div>
  );
}

// * GlassSelect: Dark native select matching obsidian theme
export function GlassSelect({
  label,
  value,
  options,
  onChange,
}: {
  label?: string;
  value: string;
  options: Array<{ value: string; label: string }>;
  onChange: (val: string) => void;
}) {
  return (
    <div className="space-y-1">
      {label && <label className="block text-xs text-zinc-300 font-medium">{label}</label>}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border border-white/15 bg-[#0F1117]/90 px-3 py-2 text-sm text-zinc-100 outline-none transition focus:border-white/35"
      >
        {options.map((opt) => (
          <option key={opt.value} value={opt.value} className="bg-[#161922] text-zinc-100">
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
}

// * GlassNumberInput: Numeric dark input with LTR mono rendering
export function GlassNumberInput({
  label,
  value,
  min,
  max,
  step = 1,
  onChange,
}: {
  label: string;
  value: number;
  min?: number;
  max?: number;
  step?: number;
  onChange: (val: number) => void;
}) {
  return (
    <div className="space-y-1">
      <label className="block text-xs text-zinc-300 font-medium">{label}</label>
      <input
        type="number"
        dir="ltr"
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full rounded-xl border border-white/15 bg-[#0F1117]/90 px-3 py-2 font-mono text-sm text-white tabular-nums outline-none transition focus:border-white/35"
      />
    </div>
  );
}

// * GlassCheckbox: Custom accessible dark toggle checkbox
export function GlassCheckbox({
  checked,
  onChange,
  label,
  sublabel,
  accent = "#fb7185",
}: {
  checked: boolean;
  onChange: (next: boolean) => void;
  label: string;
  sublabel?: string;
  accent?: string;
}) {
  return (
    <button
      type="button"
      role="checkbox"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className="flex w-full items-start gap-3 rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2.5 text-right transition hover:border-white/20 hover:bg-white/[0.06]"
    >
      <span
        className="mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-md border transition"
        style={
          checked
            ? { backgroundColor: accent, borderColor: accent, color: "#0f1117" }
            : { backgroundColor: "rgba(255,255,255,0.04)", borderColor: "rgba(255,255,255,0.25)" }
        }
      >
        {checked && <Check className="h-3.5 w-3.5 stroke-[3]" />}
      </span>
      <span className="flex-1">
        <span className="block text-sm font-semibold text-white">{label}</span>
        {sublabel && <span className="block text-xs text-zinc-300 mt-0.5">{sublabel}</span>}
      </span>
    </button>
  );
}

// * GlassAccordion: Smooth obsidian disclosure list for Ch.1–7 & FAQ
export interface AccordionItem {
  id: string;
  title: string;
  badge?: string;
  body: React.ReactNode;
}

export function GlassAccordion({
  items,
  accent = "#818cf8",
  defaultOpenId,
}: {
  items: AccordionItem[];
  accent?: string;
  defaultOpenId?: string;
}) {
  const [openId, setOpenId] = useState<string | null>(defaultOpenId ?? items[0]?.id ?? null);

  return (
    <div className="space-y-2">
      {items.map((item) => {
        const isOpen = openId === item.id;
        return (
          <div
            key={item.id}
            className="overflow-hidden rounded-xl border border-white/12 bg-[#0F1117]/70 transition"
            style={isOpen ? { borderColor: `${accent}55` } : undefined}
          >
            <button
              type="button"
              onClick={() => setOpenId(isOpen ? null : item.id)}
              className="flex w-full items-center justify-between gap-3 px-4 py-3 text-right hover:bg-white/[0.03] transition"
            >
              <div className="flex items-center gap-2.5 min-w-0">
                {item.badge && (
                  <span
                    dir="ltr"
                    className="shrink-0 rounded-md px-2 py-0.5 font-mono text-[11px] font-semibold"
                    style={{ backgroundColor: `${accent}20`, color: accent }}
                  >
                    {item.badge}
                  </span>
                )}
                <span className="text-sm font-semibold text-white truncate">{item.title}</span>
              </div>
              <ChevronDown
                className={`h-4 w-4 shrink-0 text-zinc-300 transition-transform duration-200 ${
                  isOpen ? "rotate-180" : ""
                }`}
              />
            </button>
            {isOpen && (
              <div className="border-t border-white/10 px-4 py-3 text-sm text-zinc-200 leading-relaxed">
                {item.body}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}
