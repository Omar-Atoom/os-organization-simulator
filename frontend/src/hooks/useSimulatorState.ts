"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { ComputerSystem, type StepReport } from "@/engine/system";
import type { CacheLine, CachePolicy } from "@/engine/cache";
import { PRESET_PROGRAMS, type Instruction, type RegisterName, type CpuFlags } from "@/engine/cpu";
import type { ActiveIsr, InterruptEventLog, InterruptRequest, StackFrame } from "@/engine/interrupts";

export interface SimulatorSnapshot {
  cycle: number;
  pc: number;
  ir: string;
  registers: Record<RegisterName, number>;
  flags: CpuFlags;
  ram: number[];
  instructions: Instruction[];
  labels: Record<string, number>;
  cacheLines: CacheLine[];
  cachePolicy: CachePolicy;
  cacheCapacity: number;
  cacheTime: number;
  ramTime: number;
  cacheHits: number;
  cacheMisses: number;
  cacheTotal: number;
  cacheHitRatio: number;
  cacheAmat: number;
  memoryTrace: number[];
  pendingIrqs: InterruptRequest[];
  stack: StackFrame[];
  activeIsr: ActiveIsr | null;
  interruptsEnabled: boolean;
  autoTimerEnabled: boolean;
  autoTimerInterval: number;
  eventLog: InterruptEventLog[];
  lastReport: StepReport;
  timeline: StepReport[];
}

function captureSnapshot(sys: ComputerSystem, timeline: StepReport[]): SimulatorSnapshot {
  return {
    cycle: sys.cycle,
    pc: sys.cpu.pc,
    ir: sys.cpu.ir,
    registers: { ...sys.cpu.registers },
    flags: { ...sys.cpu.flags },
    ram: [...sys.cpu.ram],
    instructions: [...sys.cpu.instructions],
    labels: { ...sys.cpu.labels },
    cacheLines: sys.cache.lines.map((ln) => ({ ...ln })),
    cachePolicy: sys.cache.policy,
    cacheCapacity: sys.cache.capacity,
    cacheTime: sys.cache.cacheTime,
    ramTime: sys.cache.ramTime,
    cacheHits: sys.cache.hits,
    cacheMisses: sys.cache.misses,
    cacheTotal: sys.cache.totalAccesses,
    cacheHitRatio: sys.cache.hitRatio,
    cacheAmat: sys.cache.amat,
    memoryTrace: [...sys.memoryTrace],
    pendingIrqs: sys.interrupts.pending.map((r) => ({ ...r })),
    stack: sys.interrupts.stack.map((f) => ({ ...f, FLAGS: { ...f.FLAGS } })),
    activeIsr: sys.interrupts.activeIsr ? { ...sys.interrupts.activeIsr } : null,
    interruptsEnabled: sys.interrupts.interruptsEnabled,
    autoTimerEnabled: sys.interrupts.autoTimerEnabled,
    autoTimerInterval: sys.interrupts.autoTimerInterval,
    eventLog: [...sys.interrupts.eventLog],
    lastReport: { ...sys.lastReport, activePaths: [...sys.lastReport.activePaths] },
    timeline: timeline.slice(-60),
  };
}

export function useSimulatorState() {
  const sysRef = useRef<ComputerSystem | null>(null);
  const timelineRef = useRef<StepReport[]>([]);

  if (!sysRef.current) {
    const sys = new ComputerSystem(4, "LRU", 64);
    sysRef.current = sys;
    timelineRef.current = [sys.lastReport];
  }

  const [presetName, setPresetName] = useState("Cache Locality Loop (High Hit Ratio)");
  const [sourceCode, setSourceCode] = useState(
    PRESET_PROGRAMS["Cache Locality Loop (High Hit Ratio)"]
  );
  const [isRunning, setIsRunning] = useState(false);
  const [speedMs, setSpeedMs] = useState(420);
  const [notice, setNotice] = useState<{ kind: "info" | "error"; text: string } | null>(null);
  const [snap, setSnap] = useState<SimulatorSnapshot>(() => {
    const sys = sysRef.current!;
    sys.loadPreset("Cache Locality Loop (High Hit Ratio)");
    timelineRef.current = [sys.lastReport];
    return captureSnapshot(sys, timelineRef.current);
  });

  const sync = useCallback(() => {
    setSnap(captureSnapshot(sysRef.current!, timelineRef.current));
  }, []);

  const flashNotice = useCallback((kind: "info" | "error", text: string) => {
    setNotice({ kind, text });
    window.setTimeout(() => {
      setNotice((prev) => (prev?.text === text ? null : prev));
    }, 4500);
  }, []);

  const step = useCallback(() => {
    const sys = sysRef.current!;
    const rep = sys.step();
    timelineRef.current = [...timelineRef.current, rep].slice(-80);
    sync();
    if (rep.halted) {
      setIsRunning(false);
    }
    return rep;
  }, [sync]);

  const stepMany = useCallback(
    (count: number) => {
      const sys = sysRef.current!;
      for (let i = 0; i < count; i++) {
        const rep = sys.step();
        timelineRef.current = [...timelineRef.current, rep].slice(-80);
        if (rep.halted) {
          setIsRunning(false);
          break;
        }
      }
      sync();
    },
    [sync]
  );

  const runToHalt = useCallback(
    (maxCycles = 200) => {
      setIsRunning(false);
      const sys = sysRef.current!;
      for (let i = 0; i < maxCycles; i++) {
        const rep = sys.step();
        timelineRef.current = [...timelineRef.current, rep].slice(-80);
        if (rep.halted) break;
      }
      sync();
      flashNotice("info", "اكتمل تنفيذ البرنامج حتى HALT.");
    },
    [sync, flashNotice]
  );

  const reset = useCallback(() => {
    setIsRunning(false);
    const sys = sysRef.current!;
    sys.reset();
    timelineRef.current = [sys.lastReport];
    sync();
  }, [sync]);

  const selectPreset = useCallback(
    (name: string) => {
      setIsRunning(false);
      const sys = sysRef.current!;
      const src = sys.loadPreset(name);
      setPresetName(name);
      setSourceCode(src);
      timelineRef.current = [sys.lastReport];
      sync();
      flashNotice("info", `تم تحميل البرنامج النموذجي: ${name}`);
    },
    [sync, flashNotice]
  );

  const assembleSource = useCallback(
    (src: string) => {
      setIsRunning(false);
      try {
        const sys = sysRef.current!;
        sys.loadProgram(src);
        setSourceCode(src);
        timelineRef.current = [sys.lastReport];
        sync();
        flashNotice("info", `تم تجميع ${sys.cpu.instructions.length} تعليمة بنجاح.`);
      } catch (err) {
        flashNotice("error", err instanceof Error ? err.message : "خطأ في صيغة التجميع.");
      }
    },
    [sync, flashNotice]
  );

  const triggerIrq = useCallback(
    (device: "Timer" | "Disk I/O" | "Keyboard") => {
      const sys = sysRef.current!;
      sys.triggerInterrupt(device);
      sync();
      flashNotice("info", `تم إرسال مقاطعة ${device} إلى طابور الأولويات.`);
    },
    [sync, flashNotice]
  );

  const triggerAllReverse = useCallback(() => {
    const sys = sysRef.current!;
    sys.triggerInterrupt("Keyboard");
    sys.triggerInterrupt("Disk I/O");
    sys.triggerInterrupt("Timer");
    sync();
    flashNotice("info", "أُطلقت Keyboard (P3) ← Disk (P2) ← Timer (P1) عكسياً لاختبار الفرز.");
  }, [sync, flashNotice]);

  const setInterruptsEnabled = useCallback(
    (enabled: boolean) => {
      sysRef.current!.interrupts.interruptsEnabled = enabled;
      sync();
    },
    [sync]
  );

  const setAutoTimer = useCallback(
    (enabled: boolean, interval?: number) => {
      const intr = sysRef.current!.interrupts;
      intr.autoTimerEnabled = enabled;
      if (interval !== undefined) intr.autoTimerInterval = interval;
      sync();
    },
    [sync]
  );

  const configureCache = useCallback(
    (opts: { capacity?: number; policy?: CachePolicy; cacheTime?: number; ramTime?: number; preserveReset?: boolean }) => {
      const sys = sysRef.current!;
      const mustReset = opts.capacity !== undefined && opts.capacity !== sys.cache.capacity;
      sys.cache.configure({
        ...opts,
        preserveReset: opts.preserveReset ?? !mustReset,
      });
      sync();
    },
    [sync]
  );

  // * Non-blocking auto-run loop (Ch. 4 UI Responsiveness)
  useEffect(() => {
    if (!isRunning) return;
    const id = window.setInterval(() => {
      const rep = sysRef.current!.step();
      timelineRef.current = [...timelineRef.current, rep].slice(-80);
      setSnap(captureSnapshot(sysRef.current!, timelineRef.current));
      if (rep.halted) {
        setIsRunning(false);
      }
    }, speedMs);
    return () => window.clearInterval(id);
  }, [isRunning, speedMs]);

  return {
    snap,
    presetName,
    sourceCode,
    setSourceCode,
    isRunning,
    setIsRunning,
    speedMs,
    setSpeedMs,
    notice,
    setNotice,
    step,
    stepMany,
    runToHalt,
    reset,
    selectPreset,
    assembleSource,
    triggerIrq,
    triggerAllReverse,
    setInterruptsEnabled,
    setAutoTimer,
    configureCache,
  };
}
