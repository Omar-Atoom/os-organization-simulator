"use client";

import React from "react";

// * SpecularButton: Subtle obsidian button with accent ring
interface SpecularButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  accent?: string;
  variant?: "solid" | "ghost";
}

export function SpecularButton({
  accent = "#38bdf8",
  variant = "solid",
  className = "",
  children,
  style,
  ...props
}: SpecularButtonProps) {
  const base =
    "relative inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold transition-all duration-200 active:scale-[0.98] disabled:opacity-45 disabled:cursor-not-allowed focus:outline-none focus-visible:ring-2 focus-visible:ring-white/40";

  const visual =
    variant === "solid"
      ? "text-slate-950 shadow-lg"
      : "border border-white/15 bg-white/[0.04] text-zinc-100 hover:bg-white/[0.09] hover:border-white/25";

  return (
    <button
      {...props}
      className={`${base} ${visual} ${className}`}
      style={
        variant === "solid"
          ? {
              background: `linear-gradient(135deg, ${accent}, ${accent}cc)`,
              boxShadow: `0 6px 20px -8px ${accent}90, inset 0 1px 0 rgba(255,255,255,0.45)`,
              ...style,
            }
          : style
      }
    >
      {children}
    </button>
  );
}
