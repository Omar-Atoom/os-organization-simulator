"use client";

import React from "react";

// * BorderBeam: Soft animated accent ring for highlighted live result cards
export function BorderBeam({
  color = "#38bdf8",
  className = "",
}: {
  color?: string;
  className?: string;
}) {
  return (
    <div
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 rounded-2xl ${className}`}
      style={{
        boxShadow: `inset 0 0 0 1px ${color}40, 0 0 28px -12px ${color}55`,
      }}
    >
      <div
        className="absolute inset-x-8 top-0 h-[2px] opacity-85"
        style={{
          background: `linear-gradient(90deg, transparent, ${color}, transparent)`,
        }}
      />
    </div>
  );
}
