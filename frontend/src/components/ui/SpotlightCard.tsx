"use client";

import React, { useRef, useState } from "react";

// * SpotlightCard: Dark glass card with subtle mouse glare + 1.5px colored top accent line
interface SpotlightCardProps {
  children: React.ReactNode;
  accent?: string;
  className?: string;
  onClick?: () => void;
  glare?: boolean;
}

export function SpotlightCard({
  children,
  accent = "#e4e4e7",
  className = "",
  onClick,
  glare = true,
}: SpotlightCardProps) {
  const ref = useRef<HTMLDivElement>(null);
  const [pos, setPos] = useState({ x: 50, y: 50 });
  const [hover, setHover] = useState(false);

  const handleMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (!glare || !ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    setPos({
      x: ((e.clientX - rect.left) / rect.width) * 100,
      y: ((e.clientY - rect.top) / rect.height) * 100,
    });
  };

  return (
    <div
      ref={ref}
      onClick={onClick}
      onMouseMove={handleMove}
      onMouseEnter={() => setHover(true)}
      onMouseLeave={() => setHover(false)}
      className={`relative overflow-hidden rounded-2xl border border-white/15 bg-[#161922]/85 backdrop-blur-xl transition-all duration-300 ${
        onClick ? "cursor-pointer hover:border-white/25 hover:-translate-y-0.5" : ""
      } ${className}`}
    >
      {/* * 1.5px colored top accent line (the 2% color signature) */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-x-0 top-0 h-[1.5px] opacity-90"
        style={{
          background: `linear-gradient(90deg, transparent 0%, ${accent} 35%, ${accent} 65%, transparent 100%)`,
        }}
      />
      {/* * Soft radial mouse glare */}
      {glare && hover && (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 transition-opacity duration-300"
          style={{
            background: `radial-gradient(280px circle at ${pos.x}% ${pos.y}%, ${accent}18, transparent 70%)`,
          }}
        />
      )}
      <div className="relative z-10 h-full">{children}</div>
    </div>
  );
}
