"use client";

import React from "react";
import { Cpu } from "lucide-react";
import { COURSE_META, TEAM_TABS } from "@/engine/projectData";
import { AnimatedTabs } from "./ui/AnimatedTabs";

// * TopHeader: Clean sticky glass header with project title, course, doctor & AnimatedTabs only
export function TopHeader({
  activeTab,
  onSelectTab,
}: {
  activeTab: string;
  onSelectTab: (id: string) => void;
}) {
  const tabOptions = [
    { id: "overview", label: "نظرة عامة", accent: "#e4e4e7" },
    ...TEAM_TABS.map((t) => ({
      id: t.id,
      label: t.shortTitleAr,
      accent: t.accent,
      order: t.order,
    })),
  ];

  return (
    <header className="sticky top-0 z-30 border-b border-white/10 bg-[#0F1117]/82 backdrop-blur-xl">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:pl-6 lg:pr-[76px] pt-3 pb-2.5">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-2.5">
          <div className="flex items-center gap-3 min-w-0">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-white/15 bg-white/[0.06]">
              <Cpu className="h-5 w-5 text-zinc-100" />
            </div>
            <div className="min-w-0">
              <h1 className="text-sm sm:text-base font-extrabold text-white truncate">
                {COURSE_META.projectTitleAr}
              </h1>
              <p className="text-[11px] sm:text-xs text-zinc-300 truncate">
                {COURSE_META.courseAr} (<span dir="ltr" className="font-mono">{COURSE_META.courseCode}</span>) • {COURSE_META.instructorAr} • {COURSE_META.universityAr}
              </p>
            </div>
          </div>
          <span className="hidden sm:inline-block rounded-full border border-white/12 bg-white/[0.04] px-3 py-1 text-[11px] font-medium text-zinc-300">
            {COURSE_META.semesterAr}
          </span>
        </div>

        <AnimatedTabs tabs={tabOptions} activeId={activeTab} onSelect={onSelectTab} />
      </div>
    </header>
  );
}
