// * =========================================================================
// * Interrupt Controller, IVT, Priority Queue & Stack — core/interrupts.py
// * نظام المقاطعات وجدول المتجهات IVT والأولويات والمقطع الحرج (Ch. 6)
// * =========================================================================

import type { CpuContextSnapshot } from "./cpu";

export interface IvtEntry {
  irq: number;
  device: string;
  priority: number;
  isr: string;
  description: string;
  descriptionAr: string;
}

export const IVT_ENTRIES: IvtEntry[] = [
  {
    irq: 0,
    device: "Timer",
    priority: 1,
    isr: "0xF0: ISR_TIMER",
    description: "Periodic system clock tick",
    descriptionAr: "نبضة ساعة النظام الدورية (أعلى أولوية)",
  },
  {
    irq: 1,
    device: "Disk I/O",
    priority: 2,
    isr: "0xF1: ISR_DISK",
    description: "Disk read/write completion",
    descriptionAr: "اكتمال عملية قراءة/كتابة القرص الصلب",
  },
  {
    irq: 2,
    device: "Keyboard",
    priority: 3,
    isr: "0xF2: ISR_KEYBOARD",
    description: "User keystroke input ready",
    descriptionAr: "جاهزية ضغطة مفتاح من المستخدم",
  },
];

export interface InterruptRequest {
  irq: number;
  device: string;
  priority: number;
  isr: string;
  arrivalCycle: number;
  seq: number;
}

export interface StackFrame extends CpuContextSnapshot {
  irq: number;
  device: string;
  isr: string;
}

export interface ActiveIsr {
  irq: number;
  device: string;
  priority: number;
  isr: string;
  startedCycle: number;
}

export interface InterruptEventLog {
  cycle: number;
  event: "IRQ_RAISED" | "IRQ_ACCEPTED" | "IRET";
  device: string;
  priority: number;
  details: string;
}

export class InterruptController {
  ivt: Record<number, IvtEntry>;
  private byDevice: Record<string, IvtEntry>;
  pending: InterruptRequest[] = [];
  stack: StackFrame[] = [];
  activeIsr: ActiveIsr | null = null;
  autoTimerEnabled = false;
  autoTimerInterval = 5;
  interruptsEnabled = true; // * Ch. 6 Hardware Critical-Section Mask
  eventLog: InterruptEventLog[] = [];
  private seq = 0;

  constructor() {
    this.ivt = {};
    this.byDevice = {};
    for (const entry of IVT_ENTRIES) {
      this.ivt[entry.irq] = { ...entry };
      this.byDevice[entry.device.toLowerCase()] = { ...entry };
    }
  }

  reset(): void {
    this.pending = [];
    this.stack = [];
    this.activeIsr = null;
    this.interruptsEnabled = true;
    this.eventLog = [];
    this.seq = 0;
  }

  resolveEntry(irqOrDevice: number | string): IvtEntry {
    if (typeof irqOrDevice === "number") {
      const found = this.ivt[irqOrDevice];
      if (!found) throw new Error(`Unknown IRQ ${irqOrDevice}`);
      return found;
    }
    const key = irqOrDevice.trim().toLowerCase();
    const found = this.byDevice[key];
    if (!found) throw new Error(`Unknown I/O device '${irqOrDevice}'`);
    return found;
  }

  trigger(irqOrDevice: number | string, cycle: number): InterruptRequest {
    const entry = this.resolveEntry(irqOrDevice);
    this.seq += 1;
    const req: InterruptRequest = {
      irq: entry.irq,
      device: entry.device,
      priority: entry.priority,
      isr: entry.isr,
      arrivalCycle: cycle,
      seq: this.seq,
    };
    this.pending.push(req);
    // * Lower priority number = higher priority (Silberschatz Ch. 5 convention)
    this.pending.sort((a, b) => {
      if (a.priority !== b.priority) return a.priority - b.priority;
      if (a.arrivalCycle !== b.arrivalCycle) return a.arrivalCycle - b.arrivalCycle;
      return a.seq - b.seq;
    });
    this.eventLog.push({
      cycle,
      event: "IRQ_RAISED",
      device: req.device,
      priority: req.priority,
      details: `IRQ ${req.irq} queued (${req.isr})`,
    });
    return req;
  }

  acceptNext(cpuContext: CpuContextSnapshot, cycle: number): InterruptRequest | null {
    if (this.pending.length === 0) return null;
    const req = this.pending.shift()!;
    const frame: StackFrame = {
      irq: req.irq,
      device: req.device,
      isr: req.isr,
      ...cpuContext,
      FLAGS: { ...cpuContext.FLAGS },
    };
    this.stack.push(frame);
    this.activeIsr = {
      irq: req.irq,
      device: req.device,
      priority: req.priority,
      isr: req.isr,
      startedCycle: cycle,
    };
    this.eventLog.push({
      cycle,
      event: "IRQ_ACCEPTED",
      device: req.device,
      priority: req.priority,
      details: `Saved PC=${cpuContext.PC} to Stack; executing ${req.isr}`,
    });
    return req;
  }

  finishIsr(cycle: number): StackFrame | null {
    if (!this.activeIsr || this.stack.length === 0) return null;
    const isrInfo = this.activeIsr;
    this.activeIsr = null;
    const restored = this.stack.pop()!;
    this.eventLog.push({
      cycle,
      event: "IRET",
      device: isrInfo.device,
      priority: isrInfo.priority,
      details: `Completed ${isrInfo.isr}; restored PC=${restored.PC}`,
    });
    return restored;
  }
}
