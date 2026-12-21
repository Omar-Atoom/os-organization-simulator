"use client";

import React from "react";
import { ArrowLeft, CheckCircle2, Sparkles, Target, AlertCircle, Lightbulb } from "lucide-react";
import { COURSE_META, TEAM_TABS, VERIFIED_BENCHMARKS } from "@/engine/projectData";
import type { SimulatorSnapshot } from "@/hooks/useSimulatorState";
import { SpotlightCard } from "../ui/SpotlightCard";
import { BorderBeam } from "../ui/BorderBeam";
import { CountUp } from "../ui/CountUp";
import { SpecularButton } from "../ui/SpecularButton";
import { BlurText, FadeContent, ShinyText } from "../ui/MotionPrimitives";
import { TabIcon } from "../ui/FloatingDock";

// * OverviewTab: Hero idea/problem/goals, quick live preview, 4 KPIs, Bento 7 tabs, and strict RTL Project Team grid
export function OverviewTab({
  snap,
  onNavigate,
  onQuickStep,
}: {
  snap: SimulatorSnapshot;
  onNavigate: (tabId: string) => void;
  onQuickStep: () => void;
}) {
  const traceA4 = VERIFIED_BENCHMARKS.traceA[1];
  const traceB4 = VERIFIED_BENCHMARKS.traceB[1];

  return (
    <div className="space-y-6">
      {/* * Hero Overview Card (Silver 2% accent) */}
      <SpotlightCard accent="#e4e4e7" className="p-5 sm:p-7">
        <BorderBeam color="#e4e4e7" />
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <div className="lg:col-span-8 space-y-4">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/[0.05] px-3 py-1 text-xs font-semibold text-zinc-200">
              <Sparkles className="h-3.5 w-3.5 text-zinc-200" />
              <span>{COURSE_META.facultyAr} • {COURSE_META.sectionAr}</span>
            </div>

            <h2 className="text-2xl sm:text-3xl font-extrabold leading-snug text-white">
              <BlurText>
                <ShinyText>{COURSE_META.projectTitleAr}</ShinyText>
              </BlurText>
            </h2>
            <p className="text-sm sm:text-base text-zinc-200 leading-relaxed max-w-3xl">
              منصة تعليمية تفاعلية توحّد <strong className="text-white">ثلاثة محاكيات أساسية</strong> في مسار عمل واحد مترابط:
              المعالج بدورة <code dir="ltr" className="font-mono text-sky-300">Fetch-Decode-Execute</code>،
              نظام المقاطعات وجدول <code dir="ltr" className="font-mono text-rose-300">IVT</code> والأولويات،
              والذاكرة المخبئية <code dir="ltr" className="font-mono text-amber-300">Cache (LRU / FIFO)</code> —
              مع ربط مباشر بالفصول <span dir="ltr" className="font-mono">Ch. 1 – Ch. 7</span> من كتاب نظم التشغيل.
            </p>

            {/* * Problem / Solution / Goals Trio */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
              <div className="rounded-xl border border-white/10 bg-[#0F1117]/70 p-3">
                <div className="flex items-center gap-1.5 text-xs font-bold text-rose-300 mb-1">
                  <AlertCircle className="h-3.5 w-3.5" /> المشكلة
                </div>
                <p className="text-xs text-zinc-300 leading-relaxed">
                  مفاهيم دورة المعالج والمقاطعات والـ Cache تُدرَّس نظرياً بشكل مجرّد ومنفصل دون بيئة حيّة.
                </p>
              </div>
              <div className="rounded-xl border border-white/10 bg-[#0F1117]/70 p-3">
                <div className="flex items-center gap-1.5 text-xs font-bold text-emerald-300 mb-1">
                  <Lightbulb className="h-3.5 w-3.5" /> الحل
                </div>
                <p className="text-xs text-zinc-300 leading-relaxed">
                  محرك موحّد يُنفّذ كل دورة عبر الكاش ويفحص المقاطعات مع شريط شرح لحظي ورسوم تفاعلية.
                </p>
              </div>
              <div className="rounded-xl border border-white/10 bg-[#0F1117]/70 p-3">
                <div className="flex items-center gap-1.5 text-xs font-bold text-sky-300 mb-1">
                  <Target className="h-3.5 w-3.5" /> الأهداف
                </div>
                <p className="text-xs text-zinc-300 leading-relaxed">
                  تتبع السجلات بصرياً، إثبات أولوية <span dir="ltr" className="font-mono">P1&gt;P2&gt;P3</span>، وحساب <span dir="ltr" className="font-mono">AMAT</span> بالأرقام.
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-3 pt-2">
              <SpecularButton
                accent="#e4e4e7"
                onClick={() => onNavigate("tab1")}
                className="px-6 py-2.5 text-sm font-extrabold"
              >
                <span>ابدأ / Start</span>
                <ArrowLeft className="h-4 w-4" />
              </SpecularButton>
              <SpecularButton variant="ghost" onClick={onQuickStep}>
                جرّب خطوة سريعة (Cycle +1)
              </SpecularButton>
            </div>
          </div>

          {/* * Quick Live Preview Box */}
          <div className="lg:col-span-4 rounded-2xl border border-white/12 bg-[#0F1117]/85 p-4 space-y-3">
            <div className="flex items-center justify-between border-b border-white/10 pb-2">
              <span className="text-xs font-bold text-zinc-200">معاينة فورية للمحاكي</span>
              <span
                dir="ltr"
                className="rounded-md border border-white/12 bg-white/[0.06] px-2 py-0.5 font-mono text-[11px] font-bold text-emerald-300"
              >
                {snap.lastReport.phase}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-2 text-center">
              <div className="rounded-xl border border-white/10 bg-white/[0.03] p-2">
                <div className="text-[10px] text-zinc-400">الدورة</div>
                <div dir="ltr" className="font-mono text-base font-bold text-white tabular-nums">{snap.cycle}</div>
              </div>
              <div className="rounded-xl border border-white/10 bg-white/[0.03] p-2">
                <div className="text-[10px] text-zinc-400">PC</div>
                <div dir="ltr" className="font-mono text-base font-bold text-sky-300 tabular-nums">{snap.pc}</div>
              </div>
              <div className="rounded-xl border border-white/10 bg-white/[0.03] p-2">
                <div className="text-[10px] text-zinc-400">النمط</div>
                <div dir="ltr" className="font-mono text-[11px] font-bold mt-1 text-amber-300">
                  {snap.flags.MODE === 1 ? "USER(1)" : "KERN(0)"}
                </div>
              </div>
            </div>
            <div className="rounded-xl border border-white/10 bg-white/[0.03] px-3 py-2 text-xs text-zinc-200">
              <div className="text-[10px] text-zinc-400 mb-0.5">التعليمة الحالية (IR):</div>
              <code dir="ltr" className="font-mono text-xs text-white font-semibold block truncate">
                {snap.ir}
              </code>
            </div>
            <p className="text-[11px] text-zinc-300 leading-relaxed min-h-[34px]">
              {snap.lastReport.narrationAr}
            </p>
          </div>
        </div>
      </SpotlightCard>

      {/* * 4 KPI Cards (Verified Single Source of Truth) */}
      <FadeContent delay={0.06}>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          <SpotlightCard accent="#38bdf8" className="p-4">
            <div className="text-xs text-zinc-300">إصابة Trace A (سعة 4)</div>
            <div className="mt-1.5 text-2xl sm:text-3xl font-extrabold text-white">
              <CountUp to={traceA4.lru_hit_ratio} decimals={2} suffix="%" />
            </div>
            <div className="mt-1 text-[11px] text-zinc-400">
              18 Hit من أصل 22 وصولاً
            </div>
          </SpotlightCard>

          <SpotlightCard accent="#fbbf24" className="p-4">
            <div className="text-xs text-zinc-300">خفض AMAT (مقابل 20.0)</div>
            <div className="mt-1.5 text-2xl sm:text-3xl font-extrabold text-white">
              <CountUp to={traceA4.lru_amat} decimals={2} suffix=" cyc" />
            </div>
            <div className="mt-1 text-[11px] text-zinc-400">
              تسريع يفوق 4 أضعاف
            </div>
          </SpotlightCard>

          <SpotlightCard accent="#34d399" className="p-4">
            <div className="text-xs text-zinc-300">تفوّق LRU على FIFO</div>
            <div className="mt-1.5 text-2xl sm:text-3xl font-extrabold text-white">
              <CountUp to={traceB4.lru_hit_ratio - traceB4.fifo_hit_ratio} decimals={2} prefix="+" suffix="%" />
            </div>
            <div className="mt-1 text-[11px] text-zinc-400">
              50.00% مقابل 33.33% في Trace B
            </div>
          </SpotlightCard>

          <SpotlightCard accent="#818cf8" className="p-4">
            <div className="text-xs text-zinc-300">الاختبارات الآلية الناجحة</div>
            <div className="mt-1.5 flex items-center gap-2 text-2xl sm:text-3xl font-extrabold text-white">
              <CountUp to={14} decimals={0} suffix="/14" />
              <CheckCircle2 className="h-5 w-5 text-emerald-400" />
            </div>
            <div className="mt-1 text-[11px] text-zinc-400">
              unittest — نسبة نجاح 100%
            </div>
          </SpotlightCard>
        </div>
      </FadeContent>

      {/* * Bento Grid for the 7 Interactive Sections */}
      <FadeContent delay={0.1}>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-base sm:text-lg font-bold text-white">أقسام المحاكي التفاعلي (1 ← 7)</h3>
          <span className="text-xs text-zinc-400">انقر على أي بطاقة لفتح التجربة الحيّة</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-3 sm:gap-4">
          {TEAM_TABS.map((tab, idx) => (
            <SpotlightCard
              key={tab.id}
              accent={tab.accent}
              onClick={() => onNavigate(tab.id)}
              className={`p-4 ${idx === 0 ? "sm:col-span-2 lg:col-span-2" : ""}`}
            >
              <div className="flex items-start justify-between gap-2 mb-3">
                <div
                  className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/10"
                  style={{ backgroundColor: `${tab.accent}1a` }}
                >
                  <TabIcon name={tab.iconName} className="h-5 w-5" style={{ color: tab.accent }} />
                </div>
                <span
                  dir="ltr"
                  className="font-mono text-[11px] font-bold px-2 py-0.5 rounded-md border border-white/10 bg-white/[0.04]"
                  style={{ color: tab.accent }}
                >
                  TAB 0{tab.order}
                </span>
              </div>
              <h4 className="text-sm font-bold text-white">{tab.sectionTitleAr}</h4>
              <p className="mt-1.5 text-xs text-zinc-300 leading-relaxed">{tab.summaryAr}</p>
              <div className="mt-3 pt-2.5 border-t border-white/10 flex items-center justify-between text-[11px]">
                <span className="text-zinc-400 truncate">{tab.nameAr}</span>
                <code dir="ltr" className="font-mono text-zinc-300 shrink-0 mr-2">{tab.ownedFile}</code>
              </div>
            </SpotlightCard>
          ))}
        </div>
      </FadeContent>

      {/* * Project Team Section: Equal aspect-square RTL cards in strict 1 -> 7 order */}
      <FadeContent delay={0.14}>
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-base sm:text-lg font-bold text-white">Project Team — فريق المشروع</h3>
          <span className="text-xs text-zinc-400">اضغط على بطاقة أي عضو للانتقال لتبويبته مباشرةً</span>
        </div>
        <div
          dir="rtl"
          className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7 gap-3"
        >
          {TEAM_TABS.map((member) => (
            <SpotlightCard
              key={member.studentId}
              accent={member.accent}
              onClick={() => onNavigate(member.id)}
              className="aspect-square p-3"
            >
              {/* * Exact vertical centered order: 1. Icon 2. EN name 3. mono ID badge 4. section title */}
              <div className="flex h-full flex-col items-center justify-center text-center gap-2">
                <div
                  className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/10"
                  style={{ backgroundColor: `${member.accent}1f` }}
                >
                  <TabIcon
                    name={member.iconName}
                    className="h-5 w-5"
                    style={{ color: member.accent }}
                  />
                </div>
                <p
                  dir="ltr"
                  className="text-[11px] font-bold text-white leading-tight line-clamp-2 px-1"
                >
                  {member.nameEn}
                </p>
                <span
                  dir="ltr"
                  className="rounded-md border px-2 py-0.5 font-mono text-[11px] font-bold tabular-nums"
                  style={{
                    color: member.accent,
                    borderColor: `${member.accent}55`,
                    backgroundColor: `${member.accent}18`,
                  }}
                >
                  {member.studentId}
                </span>
                <p className="text-[10px] text-zinc-300 leading-snug line-clamp-2 px-1">
                  {member.shortTitleAr}
                </p>
              </div>
            </SpotlightCard>
          ))}
        </div>
      </FadeContent>
    </div>
  );
}
