// * =========================================================================
// * Integrated Computer System Engine — 1:1 Mirror of core/system.py
// * محرك الربط الموحّد: المعالج ⇄ الذاكرة المخبئية ⇄ الذاكرة الرئيسية ⇄ المقاطعات
// * =========================================================================

import { CacheAccessResult, CachePolicy, CacheSimulator } from "./cache";
import { CPU, PRESET_PROGRAMS } from "./cpu";
import { InterruptController } from "./interrupts";

export interface StepReport {
  cycle: number;
  phase: "READY" | "EXECUTE" | "INTERRUPT" | "IRET" | "HALTED";
  instruction: string;
  cacheEvent: CacheAccessResult | null;
  interruptEvent: string | null;
  narration: string;
  narrationAr: string;
  activePaths: string[];
  halted: boolean;
}

export class ComputerSystem {
  cache: CacheSimulator;
  interrupts: InterruptController;
  cpu: CPU;
  memoryTrace: number[] = [];
  private cycleCacheEvent: CacheAccessResult | null = null;
  cycle = 0;
  lastReport: StepReport;

  constructor(cacheCapacity = 4, cachePolicy: CachePolicy = "LRU", ramSize = 64) {
    this.cache = new CacheSimulator(cacheCapacity, cachePolicy, 1.0, 20.0);
    this.interrupts = new InterruptController();
    this.cpu = new CPU(
      ramSize,
      (addr) => this.onMemoryRead(addr),
      (addr, val) => this.onMemoryWrite(addr, val)
    );
    this.lastReport = {
      cycle: 0,
      phase: "READY",
      instruction: "IDLE",
      cacheEvent: null,
      interruptEvent: null,
      narration: "System ready. Select a preset or write Mini ISA code and press Step or Run.",
      narrationAr: "النظام جاهز. اختر برنامجاً نموذجياً أو اكتب كود Mini ISA واضغط خطوة أو تشغيل.",
      activePaths: [],
      halted: false,
    };
    this.loadPreset("Sum 1..5 (CPU Basics)");
  }

  private onMemoryRead(address: number): number {
    const res = this.cache.access(address, this.cpu.ram);
    this.cycleCacheEvent = res;
    this.memoryTrace.push(address);
    return res.value;
  }

  private onMemoryWrite(address: number, value: number): void {
    const res = this.cache.access(address, this.cpu.ram, value);
    this.cycleCacheEvent = res;
    this.memoryTrace.push(address);
  }

  loadProgram(source: string): void {
    this.cpu.loadProgram(source);
    this.cache.reset();
    this.interrupts.reset();
    this.memoryTrace = [];
    this.cycle = 0;
    this.lastReport = {
      cycle: 0,
      phase: "READY",
      instruction: "LOADED",
      cacheEvent: null,
      interruptEvent: null,
      narration: `Loaded ${this.cpu.instructions.length} instructions. Press Step or Run to begin.`,
      narrationAr: `تم تحميل ${this.cpu.instructions.length} تعليمة إلى الذاكرة النصية (Text). اضغط خطوة أو تشغيل.`,
      activePaths: [],
      halted: false,
    };
  }

  loadPreset(name: string): string {
    const src = PRESET_PROGRAMS[name];
    if (!src) throw new Error(`Unknown preset '${name}'`);
    this.loadProgram(src);
    this.lastReport.narration = `Loaded preset '${name}'. Press Step or Run to execute.`;
    this.lastReport.narrationAr = `تم تحميل البرنامج النموذجي «${name}». جاهز للتنفيذ خطوة بخطوة.`;
    return src;
  }

  reset(): void {
    this.cpu.reset(true);
    this.cache.reset();
    this.interrupts.reset();
    this.memoryTrace = [];
    this.cycle = 0;
    this.lastReport = {
      cycle: 0,
      phase: "READY",
      instruction: "RESET",
      cacheEvent: null,
      interruptEvent: null,
      narration: "System reset. Ready to execute from PC=0.",
      narrationAr: "تمت إعادة تصفير النظام. جاهز للبدء من PC=0.",
      activePaths: [],
      halted: false,
    };
  }

  triggerInterrupt(irqOrDevice: number | string): void {
    this.interrupts.trigger(irqOrDevice, this.cycle);
  }

  step(): StepReport {
    this.cycle += 1;
    this.cycleCacheEvent = null;

    // * 1. If an ISR is active, finish it and return to USER mode via IRET (Ch. 5 Dispatcher)
    if (this.interrupts.activeIsr !== null) {
      const activeDev = this.interrupts.activeIsr.device;
      const activeIsr = this.interrupts.activeIsr.isr;
      const restored = this.interrupts.finishIsr(this.cycle);
      if (restored) {
        this.cpu.restoreContext(restored);
      }
      this.cpu.flags.MODE = 1; // * Return to USER mode
      const report: StepReport = {
        cycle: this.cycle,
        phase: "IRET",
        instruction: `IRET (${activeIsr})`,
        cacheEvent: null,
        interruptEvent: `IRET from ${activeDev}`,
        narration: `Cycle ${this.cycle}: IRET — Completed ${activeIsr}, restored CPU context from Stack (PC=${this.cpu.pc}, Mode=USER(1)).`,
        narrationAr: `الدورة ${this.cycle}: IRET — انتهى روتين ${activeDev} واستُعيد السياق من المكدس (PC=${this.cpu.pc}، النمط USER=1).`,
        activePaths: ["cpu", "io_iret", "stack"],
        halted: this.cpu.flags.HALT === 1,
      };
      this.lastReport = report;
      return report;
    }

    // * 2. Periodic Auto-Timer IRQ
    if (
      this.interrupts.autoTimerEnabled &&
      this.cpu.flags.HALT === 0 &&
      this.interrupts.autoTimerInterval > 0 &&
      this.cycle % this.interrupts.autoTimerInterval === 0
    ) {
      this.interrupts.trigger("Timer", this.cycle);
    }

    // * 3. Accept highest-priority pending IRQ if interrupts enabled (Ch. 6 Mask)
    if (
      this.interrupts.interruptsEnabled &&
      this.interrupts.pending.length > 0 &&
      this.cpu.flags.HALT === 0
    ) {
      const ctx = this.cpu.snapshotContext();
      const req = this.interrupts.acceptNext(ctx, this.cycle)!;
      this.cpu.flags.MODE = 0; // * Switch to KERNEL mode
      this.cpu.ir = req.isr;
      const report: StepReport = {
        cycle: this.cycle,
        phase: "INTERRUPT",
        instruction: req.isr,
        cacheEvent: null,
        interruptEvent: `${req.device} IRQ (P${req.priority})`,
        narration: `Cycle ${this.cycle}: INTERRUPT — ${req.device} (Priority ${req.priority}) accepted! Switched to Mode=KERNEL(0), saved PC=${ctx.PC} on Stack, jumped to ${req.isr}.`,
        narrationAr: `الدورة ${this.cycle}: مقاطعة — قُبل طلب ${req.device} (P${req.priority})! تحول النمط إلى KERNEL(0) وحُفظ PC=${ctx.PC} في المكدس.`,
        activePaths: ["cpu", "io_irq", "stack"],
        halted: false,
      };
      this.lastReport = report;
      return report;
    }

    // * 4. Execute one CPU Fetch-Decode-Execute cycle
    const execRes = this.cpu.step();
    if (!execRes.executed || !execRes.instruction) {
      const report: StepReport = {
        cycle: this.cycle,
        phase: "HALTED",
        instruction: "HALT",
        cacheEvent: null,
        interruptEvent: null,
        narration: `Cycle ${this.cycle}: ${execRes.detail}`,
        narrationAr: `الدورة ${this.cycle}: المعالج متوقف (HALT) — انتهى تنفيذ البرنامج.`,
        activePaths: ["cpu"],
        halted: true,
      };
      this.lastReport = report;
      return report;
    }

    const instr = execRes.instruction;
    const cacheEvt = this.cycleCacheEvent as CacheAccessResult | null;
    const paths = ["cpu"];
    let narration = `Cycle ${this.cycle}: FETCH '${instr.raw}' at PC=${execRes.pcBefore} -> EXECUTE: ${execRes.detail}`;
    let narrationAr = `الدورة ${this.cycle}: جلب '${instr.raw}' عند PC=${execRes.pcBefore} ← تنفيذ: ${execRes.detail}`;

    if (cacheEvt) {
      if (cacheEvt.hit) {
        paths.push("cache_hit");
        narration += ` | CACHE HIT at line ${cacheEvt.lineIndex} for RAM[${cacheEvt.address}]`;
        narrationAr += ` | إصابة كاش HIT في السطر ${cacheEvt.lineIndex} للعنوان [${cacheEvt.address}]`;
      } else {
        paths.push("cache_miss", "ram");
        const evictTxt =
          cacheEvt.evictedAddress !== null ? ` (evicted RAM[${cacheEvt.evictedAddress}])` : "";
        const evictAr =
          cacheEvt.evictedAddress !== null ? ` (طرد [${cacheEvt.evictedAddress}])` : "";
        narration += ` | CACHE MISS for RAM[${cacheEvt.address}] -> loaded into line ${cacheEvt.lineIndex}${evictTxt}`;
        narrationAr += ` | إخفاق كاش MISS للعنوان [${cacheEvt.address}] ← تحميل بالسطر ${cacheEvt.lineIndex}${evictAr}`;
      }
    }

    if (!this.interrupts.interruptsEnabled && this.interrupts.pending.length > 0) {
      narration += ` | [IRQs MASKED (Ch.6): ${this.interrupts.pending.length} pending]`;
      narrationAr += ` | [المقاطعات مؤجلة Ch.6: ${this.interrupts.pending.length} بالانتظار]`;
    }

    const report: StepReport = {
      cycle: this.cycle,
      phase: "EXECUTE",
      instruction: instr.raw,
      cacheEvent: cacheEvt,
      interruptEvent: null,
      narration,
      narrationAr,
      activePaths: paths,
      halted: execRes.halted,
    };
    this.lastReport = report;
    return report;
  }
}
