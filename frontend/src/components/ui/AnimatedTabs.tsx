"use client";

import React from "react";
import { motion } from "framer-motion";

export interface TabOption {
  id: string;
  label: string;
  accent: string;
  order?: number;
}

// * AnimatedTabs: Smooth layoutId active pill tabs matching each section's 2% color
export function AnimatedTabs({
  tabs,
  activeId,
  onSelect,
}: {
  tabs: TabOption[];
  activeId: string;
  onSelect: (id: string) => void;
}) {
  return (
    <div className="flex items-center gap-1 overflow-x-auto pb-1 no-scrollbar">
      {tabs.map((tab) => {
        const active = tab.id === activeId;
        return (
          <button
            key={tab.id}
            type="button"
            onClick={() => onSelect(tab.id)}
            className={`relative shrink-0 rounded-xl px-3 py-1.5 text-xs sm:text-[13px] font-semibold transition-colors whitespace-nowrap ${
              active ? "text-white" : "text-zinc-300 hover:text-white"
            }`}
          >
            {active && (
              <motion.span
                layoutId="active-nav-pill"
                transition={{ type: "spring", stiffness: 420, damping: 32 }}
                className="absolute inset-0 rounded-xl border"
                style={{
                  backgroundColor: `${tab.accent}1f`,
                  borderColor: `${tab.accent}66`,
                }}
              />
            )}
            <span className="relative z-10 flex items-center gap-1.5">
              {tab.order !== undefined && (
                <span
                  dir="ltr"
                  className="font-mono text-[10px] opacity-80"
                  style={active ? { color: tab.accent } : undefined}
                >
                  {tab.order}
                </span>
              )}
              <span
                className="h-1.5 w-1.5 rounded-full"
                style={{ backgroundColor: tab.accent, opacity: active ? 1 : 0.45 }}
              />
              {tab.label}
            </span>
          </button>
        );
      })}
    </div>
  );
}
