// * =========================================================================
// * Mini ISA CPU Simulator — 1:1 TypeScript Mirror of core/cpu.py
// * محاكي المعالج ودورة Fetch-Decode-Execute ومجموعة تعليمات Mini ISA
// * =========================================================================

export const VALID_REGISTERS = ["ACC", "R0", "R1", "R2", "R3"] as const;
export type RegisterName = (typeof VALID_REGISTERS)[number];

export interface Instruction {
  address: number;
  raw: string;
  opcode: string;
  args: string[];
  sourceLine: number;
}

export interface CpuFlags {
  Z: number;
  N: number;
  HALT: number;
  MODE: number; // * 1 = USER, 0 = KERNEL (Ch. 1 & Ch. 5 Dual-Mode)
}

export interface CpuContextSnapshot {
  PC: number;
  IR: string;
  ACC: number;
  R0: number;
  R1: number;
  R2: number;
  R3: number;
  FLAGS: CpuFlags;
}

export interface CpuStepResult {
  executed: boolean;
  halted: boolean;
  pcBefore: number;
  instruction: Instruction | null;
  detail: string;
}

export const PRESET_PROGRAMS: Record<string, string> = {
  "Sum 1..5 (CPU Basics)": [
    "# Sum numbers 1 + 2 + 3 + 4 + 5 = 15 and store at RAM[20]",
    "MOV R0, 0",
    "MOV R1, 5",
    "LOOP: ADD R0, R1",
    "SUB R1, 1",
    "JZ DONE",
    "JMP LOOP",
    "DONE: STORE R0, [20]",
    "HALT",
  ].join("\n"),
  "Cache Locality Loop (High Hit Ratio)": [
    "# Repeatedly access RAM[10..12] to demonstrate Temporal Locality",
    "#DATA 10=5",
    "#DATA 11=10",
    "#DATA 12=15",
    "MOV R0, 0",
    "MOV R1, 7",
    "LOOP: LOAD R2, [10]",
    "ADD R0, R2",
    "LOAD R2, [11]",
    "ADD R0, R2",
    "LOAD R2, [12]",
    "ADD R0, R2",
    "SUB R1, 1",
    "JZ DONE",
    "JMP LOOP",
    "DONE: STORE R0, [20]",
    "HALT",
  ].join("\n"),
  "Cache Thrashing Demo (LRU vs FIFO)": [
    "# Memory access pattern where LRU outperforms FIFO at capacity 4",
    "#DATA 10=1",
    "#DATA 11=2",
    "#DATA 12=3",
    "#DATA 13=4",
    "#DATA 14=5",
    "#DATA 15=6",
    "MOV R0, 0",
    "LOAD R1, [10]",
    "ADD R0, R1",
    "LOAD R1, [11]",
    "ADD R0, R1",
    "LOAD R1, [12]",
    "ADD R0, R1",
    "LOAD R1, [13]",
    "ADD R0, R1",
    "LOAD R1, [10]",
    "LOAD R1, [11]",
    "LOAD R1, [14]",
    "LOAD R1, [10]",
    "LOAD R1, [11]",
    "LOAD R1, [15]",
    "LOAD R1, [10]",
    "LOAD R1, [11]",
    "STORE R0, [22]",
    "HALT",
  ].join("\n"),
  "Interrupts & Priority Loop": [
    "# Longer loop ideal for triggering Timer / Disk / Keyboard interrupts",
    "MOV R0, 0",
    "MOV R1, 10",
    "LOOP: ADD R0, 2",
    "NOP",
    "STORE R0, [25]",
    "SUB R1, 1",
    "JZ DONE",
    "JMP LOOP",
    "DONE: HALT",
  ].join("\n"),
};

export const MINI_ISA_DOCS = [
  { opcode: "MOV", syntax: "MOV dst, src", descAr: "نسخ قيمة فورية أو سجل إلى سجل هدف", category: "Data" },
  { opcode: "LOAD", syntax: "LOAD dst, [addr]", descAr: "قراءة من RAM عبر الذاكرة المخبئية (Cache)", category: "Memory" },
  { opcode: "STORE", syntax: "STORE src, [addr]", descAr: "كتابة Write-Through إلى الكاش وRAM معاً", category: "Memory" },
  { opcode: "ADD", syntax: "ADD dst, src", descAr: "جمع وتحديث ACC وعلمي الصفر/السالب (Z, N)", category: "ALU" },
  { opcode: "SUB", syntax: "SUB dst, src", descAr: "طرح وتحديث ACC وعلمي الصفر/السالب (Z, N)", category: "ALU" },
  { opcode: "JMP", syntax: "JMP label", descAr: "قفز غير مشروط بتغيير عداد البرنامج PC", category: "Control" },
  { opcode: "JZ", syntax: "JZ label", descAr: "قفز مشروط إذا كان علم الصفر Z == 1", category: "Control" },
  { opcode: "NOP", syntax: "NOP", descAr: "لا عملية — استهلاك دورة واحدة", category: "System" },
  { opcode: "HALT", syntax: "HALT", descAr: "إيقاف المعالج بأمان برفع علم HALT = 1", category: "System" },
];

export class CPU {
  ramSize: number;
  memoryReadCb?: (addr: number) => number;
  memoryWriteCb?: (addr: number, val: number) => void;
  ram: number[];
  registers: Record<RegisterName, number>;
  pc: number = 0;
  ir: string = "IDLE";
  flags: CpuFlags = { Z: 0, N: 0, HALT: 0, MODE: 1 };
  instructions: Instruction[] = [];
  labels: Record<string, number> = {};
  initialData: Record<number, number> = {};
  sourceText: string = "";

  constructor(
    ramSize = 64,
    memoryReadCb?: (addr: number) => number,
    memoryWriteCb?: (addr: number, val: number) => void
  ) {
    this.ramSize = ramSize;
    this.memoryReadCb = memoryReadCb;
    this.memoryWriteCb = memoryWriteCb;
    this.ram = new Array<number>(ramSize).fill(0);
    this.registers = { ACC: 0, R0: 0, R1: 0, R2: 0, R3: 0 };
  }

  reset(preserveProgram = true): void {
    this.registers = { ACC: 0, R0: 0, R1: 0, R2: 0, R3: 0 };
    this.pc = 0;
    this.ir = "IDLE";
    this.flags = { Z: 0, N: 0, HALT: 0, MODE: 1 };
    this.ram = new Array<number>(this.ramSize).fill(0);
    for (const [addrStr, val] of Object.entries(this.initialData)) {
      const addr = Number(addrStr);
      if (addr >= 0 && addr < this.ramSize) {
        this.ram[addr] = val;
      }
    }
    if (!preserveProgram) {
      this.instructions = [];
      this.labels = {};
      this.initialData = {};
      this.sourceText = "";
    }
  }

  loadProgram(source: string): Instruction[] {
    this.sourceText = source;
    this.instructions = [];
    this.labels = {};
    this.initialData = {};

    const rawLines = source.split(/\r?\n/);
    const parsedEntries: Array<[number, string]> = [];

    rawLines.forEach((rawLine, idx) => {
      const lineNo = idx + 1;
      const stripped = rawLine.trim();
      if (stripped.toUpperCase().startsWith("#DATA ")) {
        this.parseDataDirective(stripped.slice(6), lineNo);
        return;
      }

      let clean = stripped.split("#")[0].split(";")[0].trim();
      if (!clean) return;

      while (clean.includes(":")) {
        const colonIdx = clean.indexOf(":");
        const labelPart = clean.slice(0, colonIdx);
        const rest = clean.slice(colonIdx + 1);
        const label = labelPart.trim().toUpperCase();
        if (!label || !/^[A-Z0-9_]+$/.test(label)) {
          throw new Error(`Line ${lineNo}: invalid label '${labelPart}'`);
        }
        if (label in this.labels) {
          throw new Error(`Line ${lineNo}: duplicate label '${label}'`);
        }
        this.labels[label] = parsedEntries.length;
        clean = rest.trim();
        if (!clean) break;
      }

      if (clean) {
        parsedEntries.push([lineNo, clean]);
      }
    });

    parsedEntries.forEach(([lineNo, stmt], addr) => {
      const firstSpace = stmt.search(/\s/);
      const opcode = (firstSpace === -1 ? stmt : stmt.slice(0, firstSpace)).toUpperCase();
      const argsPart = firstSpace === -1 ? "" : stmt.slice(firstSpace).trim();
      const args = argsPart
        ? argsPart
            .split(",")
            .map((a) => a.trim())
            .filter(Boolean)
        : [];
      const instr: Instruction = { address: addr, raw: stmt, opcode, args, sourceLine: lineNo };
      this.validateInstruction(instr);
      this.instructions.push(instr);
    });

    this.reset(true);
    return this.instructions;
  }

  private parseDataDirective(body: string, lineNo: number): void {
    const eqIdx = body.indexOf("=");
    if (eqIdx === -1) {
      throw new Error(`Line ${lineNo}: #DATA directive must use addr=val`);
    }
    const addr = parseInt(body.slice(0, eqIdx).trim(), 10);
    const val = parseInt(body.slice(eqIdx + 1).trim(), 10);
    if (Number.isNaN(addr) || Number.isNaN(val)) {
      throw new Error(`Line ${lineNo}: #DATA values must be integers`);
    }
    if (addr < 0 || addr >= this.ramSize) {
      throw new Error(`Line ${lineNo}: RAM address ${addr} out of range (0..${this.ramSize - 1})`);
    }
    this.initialData[addr] = val;
  }

  private isValidReg(token: string): token is RegisterName {
    return (VALID_REGISTERS as readonly string[]).includes(token.toUpperCase());
  }

  private validateInstruction(instr: Instruction): void {
    const { opcode: op, args, sourceLine: ln } = instr;
    if (op === "NOP" || op === "HALT") {
      if (args.length > 0) throw new Error(`Line ${ln}: ${op} takes no operands`);
    } else if (op === "JMP" || op === "JZ") {
      if (args.length !== 1) throw new Error(`Line ${ln}: ${op} expects 1 target operand`);
    } else if (op === "MOV" || op === "ADD" || op === "SUB") {
      if (args.length !== 2 || !this.isValidReg(args[0])) {
        throw new Error(`Line ${ln}: ${op} expects (register, value_or_register)`);
      }
    } else if (op === "LOAD" || op === "STORE") {
      if (args.length !== 2 || !this.isValidReg(args[0])) {
        throw new Error(`Line ${ln}: ${op} expects (register, [addr])`);
      }
      this.parseMemOperand(args[1], ln);
    } else {
      throw new Error(`Line ${ln}: unsupported opcode '${op}'`);
    }
  }

  private parseMemOperand(token: string, lineNo?: number): number {
    const tok = token.trim();
    if (!(tok.startsWith("[") && tok.endsWith("]"))) {
      throw new Error(`Invalid memory operand '${token}' (expected [addr])`);
    }
    const inner = tok.slice(1, -1).trim();
    if (!/^-?\d+$/.test(inner)) {
      throw new Error(`Invalid memory address '${inner}'`);
    }
    const addr = parseInt(inner, 10);
    if (addr < 0 || addr >= this.ramSize) {
      const prefix = lineNo ? `Line ${lineNo}: ` : "";
      throw new Error(`${prefix}Memory address ${addr} out of range (0..${this.ramSize - 1})`);
    }
    return addr;
  }

  private resolveValue(token: string): number {
    const up = token.trim().toUpperCase();
    if (this.isValidReg(up)) {
      return this.registers[up];
    }
    const parsed = parseInt(token.trim(), 10);
    if (Number.isNaN(parsed)) {
      throw new Error(`Invalid value operand '${token}'`);
    }
    return parsed;
  }

  private resolveTarget(target: string): number {
    const up = target.trim().toUpperCase();
    if (up in this.labels) {
      return this.labels[up];
    }
    const idx = parseInt(target.trim(), 10);
    if (Number.isNaN(idx) || idx < 0 || idx > this.instructions.length) {
      throw new Error(`Jump target '${target}' out of range`);
    }
    return idx;
  }

  private updateAluFlags(value: number): void {
    this.flags.Z = value === 0 ? 1 : 0;
    this.flags.N = value < 0 ? 1 : 0;
  }

  snapshotContext(): CpuContextSnapshot {
    return {
      PC: this.pc,
      IR: this.ir,
      ACC: this.registers.ACC,
      R0: this.registers.R0,
      R1: this.registers.R1,
      R2: this.registers.R2,
      R3: this.registers.R3,
      FLAGS: { ...this.flags },
    };
  }

  restoreContext(ctx: CpuContextSnapshot): void {
    this.pc = ctx.PC;
    this.ir = ctx.IR;
    for (const reg of VALID_REGISTERS) {
      this.registers[reg] = ctx[reg];
    }
    this.flags = { ...ctx.FLAGS, MODE: ctx.FLAGS.MODE ?? 1 };
  }

  step(): CpuStepResult {
    if (this.flags.HALT === 1) {
      return {
        executed: false,
        halted: true,
        pcBefore: this.pc,
        instruction: null,
        detail: "CPU is halted.",
      };
    }

    if (this.pc < 0 || this.pc >= this.instructions.length) {
      this.flags.HALT = 1;
      this.ir = "END";
      return {
        executed: false,
        halted: true,
        pcBefore: this.pc,
        instruction: null,
        detail: "End of program reached; CPU halted.",
      };
    }

    // * 1. FETCH
    const pcBefore = this.pc;
    const instr = this.instructions[this.pc];
    this.ir = instr.raw;
    this.pc += 1;

    // * 2. DECODE & 3. EXECUTE
    const { opcode: op, args } = instr;
    let detail = "";

    if (op === "NOP") {
      detail = "No operation.";
    } else if (op === "HALT") {
      this.flags.HALT = 1;
      detail = "CPU halted cleanly.";
    } else if (op === "MOV") {
      const dst = args[0].toUpperCase() as RegisterName;
      const val = this.resolveValue(args[1]);
      this.registers[dst] = val;
      detail = `${dst} <- ${val}`;
    } else if (op === "ADD") {
      const dst = args[0].toUpperCase() as RegisterName;
      const val = this.resolveValue(args[1]);
      const res = this.registers[dst] + val;
      this.registers[dst] = res;
      this.registers.ACC = res;
      this.updateAluFlags(res);
      detail = `${dst} <- ${res} (Z=${this.flags.Z}, N=${this.flags.N})`;
    } else if (op === "SUB") {
      const dst = args[0].toUpperCase() as RegisterName;
      const val = this.resolveValue(args[1]);
      const res = this.registers[dst] - val;
      this.registers[dst] = res;
      this.registers.ACC = res;
      this.updateAluFlags(res);
      detail = `${dst} <- ${res} (Z=${this.flags.Z}, N=${this.flags.N})`;
    } else if (op === "LOAD") {
      const dst = args[0].toUpperCase() as RegisterName;
      const addr = this.parseMemOperand(args[1], instr.sourceLine);
      const val = this.memoryReadCb ? this.memoryReadCb(addr) : this.ram[addr];
      this.registers[dst] = val;
      this.registers.ACC = val;
      this.updateAluFlags(val);
      detail = `${dst} <- RAM[${addr}] (${val})`;
    } else if (op === "STORE") {
      const src = args[0].toUpperCase() as RegisterName;
      const addr = this.parseMemOperand(args[1], instr.sourceLine);
      const val = this.registers[src];
      if (this.memoryWriteCb) {
        this.memoryWriteCb(addr, val);
      } else {
        this.ram[addr] = val;
      }
      detail = `RAM[${addr}] <- ${src} (${val})`;
    } else if (op === "JMP") {
      const target = this.resolveTarget(args[0]);
      this.pc = target;
      detail = `PC <- ${target} (${args[0]})`;
    } else if (op === "JZ") {
      if (this.flags.Z === 1) {
        const target = this.resolveTarget(args[0]);
        this.pc = target;
        detail = `Z==1 -> PC <- ${target} (${args[0]})`;
      } else {
        detail = "Z==0 -> branch not taken";
      }
    }

    return {
      executed: true,
      halted: this.flags.HALT === 1,
      pcBefore,
      instruction: instr,
      detail,
    };
  }
}
