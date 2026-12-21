"use client";

import React from "react";
import {
  Cpu,
  FlaskConical,
  Home,
  Layers,
  LineChart,
  Network,
  PlayCircle,
  Zap,
} from "lucide-react";
import { TEAM_TABS, type TeamTabItem } from "@/engine/projectData";

export function TabIcon({
  name,
  className = "h-4 w-4",
  style,
}: {
  name: TeamTabItem["iconName"] | "Home";
  className?: string;
  style?: React.CSSProperties;
}) {
  switch (name) {
    case "Home":
      return <Home className={className} style={style} />;
    case "Network":
      return <Network className={className} style={style} />;
    case "Cpu":
      return <Cpu className={className} style={style} />;
    case "Zap":
      return <Zap className={className} style={style} />;
    case "Layers":
      return <Layers className={className} style={style} />;
    case "PlayCircle":
      return <PlayCircle className={className} style={style} />;
    case "LineChart":
      return <LineChart className={className} style={style} />;
    case "FlaskConical":
      return <FlaskConical className={className} style={style} />;
  }
}

// * FloatingDock: Vertical right rail on desktop + compact bottom bar on mobile
export function FloatingDock({
  activeId,
  onSelect,
}: {
  activeId: string;
  onSelect: (id: string) => void;
}) {
  const items: Array<{
    id: string;
    label: string;
    accent: string;
    icon: TeamTabItem["iconName"] | "Home";
  }> = [
    { id: "overview", label: "الرئيسية", accent: "#e4e4e7", icon: "Home" },
    ...TEAM_TABS.map((t) => ({
      id: t.id,
      label: `${t.order}. ${t.shortTitleAr}`,
      accent: t.accent,
      icon: t.iconName,
    })),
  ];

  return (
    <>
      {/* * Desktop: Right vertical floating dock */}
      <nav
        aria-label="التنقل السريع"
        className="hidden lg:flex fixed right-3 top-1/2 -translate-y-1/2 z-40 flex-col gap-1.5 rounded-2xl border border-white/15 bg-[#161922]/85 p-2 backdrop-blur-xl shadow-2xl"
      >
        {items.map((item) => {
          const active = item.id === activeId;
          return (
            <button
              key={item.id}
              type="button"
              title={item.label}
              onClick={() => onSelect(item.id)}
              className="group relative flex h-10 w-10 items-center justify-center rounded-xl transition-all duration-200 hover:bg-white/[0.08]"
              style={
                active
                  ? {
                      backgroundColor: `${item.accent}22`,
                      boxShadow: `inset 0 0 0 1px ${item.accent}66`,
                    }
                  : undefined
              }
            >
              <TabIcon
                name={item.icon}
                className="h-[18px] w-[18px] transition-transform duration-200 group-hover:scale-110"
                style={{ color: active ? item.accent : item.accent + "b8" }}
              />
              {/* * Tooltip on hover */}
              <span className="pointer-events-none absolute right-12 whitespace-nowrap rounded-lg border border-white/15 bg-[#161922]/95 px-2.5 py-1 text-xs font-semibold text-white opacity-0 shadow-lg transition-opacity duration-150 group-hover:opacity-100">
                {item.label}
              </span>
            </button>
          );
        })}
      </nav>

      {/* * Mobile: Compact bottom floating bar with safe-area */}
      <nav
        aria-label="شريط التنقل للهاتف"
        className="lg:hidden fixed inset-x-2 bottom-2 z-40 flex items-center justify-between gap-0.5 rounded-2xl border border-white/15 bg-[#161922]/92 px-1.5 py-1.5 backdrop-blur-xl shadow-2xl"
        style={{ paddingBottom: "calc(0.375rem + env(safe-area-inset-bottom, 0px))" }}
      >
        {items.map((item) => {
          const active = item.id === activeId;
          return (
            <button
              key={item.id}
              type="button"
              title={item.label}
              onClick={() => onSelect(item.id)}
              className="flex flex-1 flex-col items-center justify-center rounded-xl py-1.5 transition"
              style={
                active
                  ? { backgroundColor: `${item.accent}22` }
                  : undefined
              }
            >
              <TabIcon
                name={item.icon}
                className="h-4 w-4"
                style={{ color: active ? item.accent : `${item.accent}a8` }}
              />
              <span
                className="mt-0.5 text-[9px] font-semibold leading-none truncate max-w-full px-0.5"
                style={{ color: active ? "#ffffff" : "#a1a1aa" }}
              >
                {item.id === "overview" ? "رئيسية" : item.id.replace("tab", "")}
              </span>
            </button>
          );
        })}
      </nav>
    </>
  );
}
