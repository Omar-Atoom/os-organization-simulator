"use client";

import React, { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertTriangle, Info, X } from "lucide-react";
import { useSimulatorState } from "@/hooks/useSimulatorState";
import { COURSE_META } from "@/engine/projectData";
import { TopHeader } from "./TopHeader";
import { FloatingDock } from "./ui/FloatingDock";
import { ServerWakeupBanner } from "./ui/ServerWakeupBanner";
import { OverviewTab } from "./tabs/OverviewTab";
import { Tab1Architecture } from "./tabs/Tab1Architecture";
import { Tab2Cpu } from "./tabs/Tab2Cpu";
import { Tab3Interrupts } from "./tabs/Tab3Interrupts";
import { Tab4Cache } from "./tabs/Tab4Cache";
import { Tab5Studio } from "./tabs/Tab5Studio";
import { Tab6TraceLab } from "./tabs/Tab6TraceLab";
import { Tab7CaseStudyTests } from "./tabs/Tab7CaseStudyTests";

// * Main Unified Interactive Shell (Overview + 7 Team Tabs)
export function SimulatorApp() {
  const [activeTab, setActiveTab] = useState("overview");
  const sim = useSimulatorState();

  const handleSelectTab = (id: string) => {
    setActiveTab(id);
    if (typeof window !== "undefined") {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      <ServerWakeupBanner />
      <TopHeader activeTab={activeTab} onSelectTab={handleSelectTab} />
      <FloatingDock activeId={activeTab} onSelect={handleSelectTab} />

      {/* * Non-blocking Toast Notice (replaces browser alert()) */}
      {sim.notice && (
        <div className="fixed left-4 bottom-20 lg:bottom-6 z-50 max-w-sm rounded-2xl border px-4 py-3 shadow-2xl backdrop-blur-xl flex items-start gap-2.5 text-xs"
          style={
            sim.notice.kind === "error"
              ? { backgroundColor: "rgba(30,15,20,0.95)", borderColor: "rgba(251,113,133,0.5)", color: "#fecdd3" }
              : { backgroundColor: "rgba(22,25,34,0.95)", borderColor: "rgba(56,189,248,0.45)", color: "#e4e4e7" }
          }
        >
          {sim.notice.kind === "error" ? (
            <AlertTriangle className="h-4 w-4 shrink-0 text-rose-400 mt-0.5" />
          ) : (
            <Info className="h-4 w-4 shrink-0 text-sky-400 mt-0.5" />
          )}
          <span className="flex-1 leading-relaxed">{sim.notice.text}</span>
          <button type="button" onClick={() => sim.setNotice(null)} className="opacity-70 hover:opacity-100">
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* * Main Content Container (clears right desktop dock with lg:pr-[76px]) */}
      <main className="flex-1 mx-auto w-full max-w-7xl px-4 sm:px-6 lg:pl-6 lg:pr-[76px] pt-5 pb-safe-dock">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
          >
            {activeTab === "overview" && (
              <OverviewTab
                snap={sim.snap}
                onNavigate={handleSelectTab}
                onQuickStep={() => sim.step()}
              />
            )}
            {activeTab === "tab1" && (
              <Tab1Architecture
                snap={sim.snap}
                isRunning={sim.isRunning}
                onStep={() => sim.step()}
                onToggleRun={() => sim.setIsRunning((v) => !v)}
                onReset={sim.reset}
                onTriggerIrq={sim.triggerIrq}
              />
            )}
            {activeTab === "tab2" && (
              <Tab2Cpu
                snap={sim.snap}
                presetName={sim.presetName}
                sourceCode={sim.sourceCode}
                onChangeSource={sim.setSourceCode}
                onSelectPreset={sim.selectPreset}
                onAssemble={sim.assembleSource}
                onStep={() => sim.step()}
                onRunToHalt={() => sim.runToHalt()}
                onReset={sim.reset}
              />
            )}
            {activeTab === "tab3" && (
              <Tab3Interrupts
                snap={sim.snap}
                onTriggerIrq={sim.triggerIrq}
                onTriggerAllReverse={sim.triggerAllReverse}
                onSetInterruptsEnabled={sim.setInterruptsEnabled}
                onSetAutoTimer={sim.setAutoTimer}
                onStep={() => sim.step()}
              />
            )}
            {activeTab === "tab4" && (
              <Tab4Cache
                snap={sim.snap}
                onConfigureCache={sim.configureCache}
                onStepMany={sim.stepMany}
                onReset={sim.reset}
              />
            )}
            {activeTab === "tab5" && (
              <Tab5Studio
                snap={sim.snap}
                isRunning={sim.isRunning}
                speedMs={sim.speedMs}
                onSetSpeed={sim.setSpeedMs}
                onToggleRun={() => sim.setIsRunning((v) => !v)}
                onStep={() => sim.step()}
                onReset={sim.reset}
                onTriggerIrq={sim.triggerIrq}
              />
            )}
            {activeTab === "tab6" && <Tab6TraceLab />}
            {activeTab === "tab7" && <Tab7CaseStudyTests />}
          </motion.div>
        </AnimatePresence>
      </main>

      <footer className="border-t border-white/10 py-4 text-center text-[11px] text-zinc-400 lg:pr-[76px] pb-20 lg:pb-5">
        {COURSE_META.universityAr} • {COURSE_META.courseAr} ({COURSE_META.courseCode}) • {COURSE_META.instructorAr} • Next.js + TypeScript/Python Core + Render
      </footer>
    </div>
  );
}
