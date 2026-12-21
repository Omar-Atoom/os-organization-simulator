"use client";

import React from "react";

// * AnimatedCircularProgressBar: Dark glass SVG ring for Hit Ratio / Test pass %
interface CircularProps {
  value: number;
  max?: number;
  size?: number;
  strokeWidth?: number;
  color?: string;
  label?: string;
  sublabel?: string;
}

export function AnimatedCircularProgressBar({
  value,
  max = 100,
  size = 112,
  strokeWidth = 9,
  color = "#fbbf24",
  label,
  sublabel,
}: CircularProps) {
  const clamped = Math.max(0, Math.min(max, value));
  const pct = max > 0 ? clamped / max : 0;
  const r = (size - strokeWidth) / 2;
  const circ = 2 * Math.PI * r;
  const offset = circ * (1 - pct);

  return (
    <div className="relative inline-flex items-center justify-center" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="transparent"
          stroke="rgba(255,255,255,0.1)"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="transparent"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={circ}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{
            transition: "stroke-dashoffset 550ms cubic-bezier(0.22, 1, 0.36, 1)",
            filter: `drop-shadow(0 0 6px ${color}55)`,
          }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        <span dir="ltr" className="font-mono text-lg font-bold text-white tabular-nums">
          {label ?? `${clamped.toFixed(1)}%`}
        </span>
        {sublabel && <span className="text-[11px] text-zinc-300 mt-0.5">{sublabel}</span>}
      </div>
    </div>
  );
}
