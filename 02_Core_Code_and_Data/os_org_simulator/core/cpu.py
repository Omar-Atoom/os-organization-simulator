"""Mini ISA CPU simulator with Fetch-Decode-Execute cycle and preset programs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


VALID_REGISTERS = ("ACC", "R0", "R1", "R2", "R3")


@dataclass
class Instruction:
    """Single parsed Mini ISA instruction."""

    address: int
    raw: str
    opcode: str
    args: tuple[str, ...]
    source_line: int


PRESET_PROGRAMS: dict[str, str] = {
    "Sum 1..5 (CPU Basics)": (
        "# Sum numbers 1 + 2 + 3 + 4 + 5 = 15 and store at RAM[20]\n"
        "MOV R0, 0\n"
        "MOV R1, 5\n"
        "LOOP: ADD R0, R1\n"
        "SUB R1, 1\n"
        "JZ DONE\n"
        "JMP LOOP\n"
        "DONE: STORE R0, [20]\n"
        "HALT\n"
    ),
    "Cache Locality Loop (High Hit Ratio)": (
        "# Repeatedly access RAM[10..12] to demonstrate Temporal Locality\n"
        "#DATA 10=5\n"
        "#DATA 11=10\n"
        "#DATA 12=15\n"
        "MOV R0, 0\n"
        "MOV R1, 7\n"
        "LOOP: LOAD R2, [10]\n"
        "ADD R0, R2\n"
        "LOAD R2, [11]\n"
        "ADD R0, R2\n"
        "LOAD R2, [12]\n"
        "ADD R0, R2\n"
        "SUB R1, 1\n"
        "JZ DONE\n"
        "JMP LOOP\n"
        "DONE: STORE R0, [20]\n"
        "HALT\n"
    ),
    "Cache Thrashing Demo (LRU vs FIFO)": (
        "# Memory access pattern where LRU outperforms FIFO at capacity 4\n"
        "#DATA 10=1\n"
        "#DATA 11=2\n"
        "#DATA 12=3\n"
        "#DATA 13=4\n"
        "#DATA 14=5\n"
        "#DATA 15=6\n"
        "MOV R0, 0\n"
        "LOAD R1, [10]\n"
        "ADD R0, R1\n"
        "LOAD R1, [11]\n"
        "ADD R0, R1\n"
        "LOAD R1, [12]\n"
        "ADD R0, R1\n"
        "LOAD R1, [13]\n"
        "ADD R0, R1\n"
        "LOAD R1, [10]\n"
        "LOAD R1, [11]\n"
        "LOAD R1, [14]\n"
        "LOAD R1, [10]\n"
        "LOAD R1, [11]\n"
        "LOAD R1, [15]\n"
        "LOAD R1, [10]\n"
        "LOAD R1, [11]\n"
        "STORE R0, [22]\n"
        "HALT\n"
    ),
    "Interrupts & Priority Loop": (
        "# Longer loop ideal for triggering Timer / Disk / Keyboard interrupts\n"
        "MOV R0, 0\n"
        "MOV R1, 10\n"
        "LOOP: ADD R0, 2\n"
        "NOP\n"
        "STORE R0, [25]\n"
        "SUB R1, 1\n"
        "JZ DONE\n"
        "JMP LOOP\n"
        "DONE: HALT\n"
    ),
}


class CPU:
    """Simulated CPU supporting a simplified assembly instruction set."""

    def __init__(
        self,
        ram_size: int = 64,
        memory_read_cb: Callable[[int], int] | None = None,
        memory_write_cb: Callable[[int, int], None] | None = None,
    ) -> None:
        self.ram_size = ram_size
        self.memory_read_cb = memory_read_cb
        self.memory_write_cb = memory_write_cb
        self.ram: list[int] = [0] * ram_size
        self.registers: dict[str, int] = {reg: 0 for reg in VALID_REGISTERS}
        self.pc: int = 0
        self.ir: str = "IDLE"
        self.flags: dict[str, int] = {"Z": 0, "N": 0, "HALT": 0, "MODE": 1}
        self.instructions: list[Instruction] = []
        self.labels: dict[str, int] = {}
        self._initial_data: dict[int, int] = {}
        self._source_text: str = ""

    def reset(self, preserve_program: bool = True) -> None:
        """Reset CPU registers, flags, and RAM (reapplying #DATA directives)."""
        self.registers = {reg: 0 for reg in VALID_REGISTERS}
        self.pc = 0
        self.ir = "IDLE"
        self.flags = {"Z": 0, "N": 0, "HALT": 0, "MODE": 1}
        self.ram = [0] * self.ram_size
        for addr, val in self._initial_data.items():
            if 0 <= addr < self.ram_size:
                self.ram[addr] = val
        if not preserve_program:
            self.instructions = []
            self.labels = {}
            self._initial_data = {}
            self._source_text = ""

    def load_program(self, source: str) -> list[Instruction]:
        """Parse and load a Mini ISA assembly program into instruction memory."""
        self._source_text = source
        self.instructions = []
        self.labels = {}
        self._initial_data = {}

        raw_lines = source.splitlines()
        parsed_entries: list[tuple[int, str]] = []

        for line_no, raw_line in enumerate(raw_lines, start=1):
            stripped = raw_line.strip()
            if stripped.upper().startswith("#DATA "):
                self._parse_data_directive(stripped[6:], line_no)
                continue

            # Strip inline comments (# or ;)
            clean = stripped.split("#", 1)[0].split(";", 1)[0].strip()
            if not clean:
                continue

            # Extract optional LABEL:
            while ":" in clean:
                label_part, rest = clean.split(":", 1)
                label = label_part.strip().upper()
                if not label or not label.replace("_", "").isalnum():
                    raise ValueError(f"Line {line_no}: invalid label '{label_part}'")
                if label in self.labels:
                    raise ValueError(f"Line {line_no}: duplicate label '{label}'")
                self.labels[label] = len(parsed_entries)
                clean = rest.strip()
                if not clean:
                    break

            if clean:
                parsed_entries.append((line_no, clean))

        for addr, (line_no, stmt) in enumerate(parsed_entries):
            parts = stmt.split(None, 1)
            opcode = parts[0].upper()
            args: tuple[str, ...] = ()
            if len(parts) > 1:
                args = tuple(a.strip() for a in parts[1].split(",") if a.strip())
            instr = Instruction(
                address=addr,
                raw=stmt,
                opcode=opcode,
                args=args,
                source_line=line_no,
            )
            self._validate_instruction(instr)
            self.instructions.append(instr)

        self.reset(preserve_program=True)
        return self.instructions

    def _parse_data_directive(self, body: str, line_no: int) -> None:
        if "=" not in body:
            raise ValueError(f"Line {line_no}: #DATA directive must use addr=val")
        addr_s, val_s = body.split("=", 1)
        addr = int(addr_s.strip())
        val = int(val_s.strip())
        if not (0 <= addr < self.ram_size):
            raise ValueError(f"Line {line_no}: RAM address {addr} out of range (0..{self.ram_size - 1})")
        self._initial_data[addr] = val

    def _validate_instruction(self, instr: Instruction) -> None:
        op, args, ln = instr.opcode, instr.args, instr.source_line
        if op in ("NOP", "HALT"):
            if args:
                raise ValueError(f"Line {ln}: {op} takes no operands")
        elif op in ("JMP", "JZ"):
            if len(args) != 1:
                raise ValueError(f"Line {ln}: {op} expects 1 target operand")
        elif op in ("MOV", "ADD", "SUB"):
            if len(args) != 2 or args[0].upper() not in VALID_REGISTERS:
                raise ValueError(f"Line {ln}: {op} expects (register, value_or_register)")
        elif op in ("LOAD", "STORE"):
            if len(args) != 2 or args[0].upper() not in VALID_REGISTERS:
                raise ValueError(f"Line {ln}: {op} expects (register, [addr])")
            self._parse_mem_operand(args[1], ln)
        else:
            raise ValueError(f"Line {ln}: unsupported opcode '{op}'")

    def _parse_mem_operand(self, token: str, line_no: int | None = None) -> int:
        tok = token.strip()
        if not (tok.startswith("[") and tok.endswith("]")):
            raise ValueError(f"Invalid memory operand '{token}' (expected [addr])")
        inner = tok[1:-1].strip()
        try:
            addr = int(inner)
        except ValueError as exc:
            raise ValueError(f"Invalid memory address '{inner}'") from exc
        if not (0 <= addr < self.ram_size):
            prefix = f"Line {line_no}: " if line_no else ""
            raise ValueError(f"{prefix}Memory address {addr} out of range (0..{self.ram_size - 1})")
        return addr

    def _resolve_value(self, token: str) -> int:
        up = token.strip().upper()
        if up in VALID_REGISTERS:
            return self.registers[up]
        return int(token.strip())

    def _resolve_target(self, target: str) -> int:
        up = target.strip().upper()
        if up in self.labels:
            return self.labels[up]
        idx = int(target.strip())
        if not (0 <= idx <= len(self.instructions)):
            raise ValueError(f"Jump target {idx} out of range")
        return idx

    def _update_alu_flags(self, value: int) -> None:
        self.flags["Z"] = 1 if value == 0 else 0
        self.flags["N"] = 1 if value < 0 else 0

    def snapshot_context(self) -> dict:
        """Capture current CPU register/PC/flag state for interrupt context saving."""
        return {
            "PC": self.pc,
            "IR": self.ir,
            "ACC": self.registers["ACC"],
            "R0": self.registers["R0"],
            "R1": self.registers["R1"],
            "R2": self.registers["R2"],
            "R3": self.registers["R3"],
            "FLAGS": dict(self.flags),
        }

    def restore_context(self, ctx: dict) -> None:
        """Restore CPU state from an interrupt stack frame."""
        self.pc = ctx["PC"]
        self.ir = ctx["IR"]
        for reg in VALID_REGISTERS:
            self.registers[reg] = ctx[reg]
        self.flags = dict(ctx["FLAGS"])
        self.flags.setdefault("MODE", 1)

    def step(self) -> dict:
        """Execute one Fetch-Decode-Execute cycle and return execution details."""
        if self.flags["HALT"] == 1:
            return {
                "executed": False,
                "halted": True,
                "pc_before": self.pc,
                "instruction": None,
                "detail": "CPU is halted.",
            }

        if not (0 <= self.pc < len(self.instructions)):
            self.flags["HALT"] = 1
            self.ir = "END"
            return {
                "executed": False,
                "halted": True,
                "pc_before": self.pc,
                "instruction": None,
                "detail": "End of program reached; CPU halted.",
            }

        # 1. FETCH
        pc_before = self.pc
        instr = self.instructions[self.pc]
        self.ir = instr.raw
        self.pc += 1

        # 2. DECODE & 3. EXECUTE
        op, args = instr.opcode, instr.args
        detail = ""

        if op == "NOP":
            detail = "No operation."
        elif op == "HALT":
            self.flags["HALT"] = 1
            detail = "CPU halted cleanly."
        elif op == "MOV":
            dst = args[0].upper()
            val = self._resolve_value(args[1])
            self.registers[dst] = val
            detail = f"{dst} <- {val}"
        elif op == "ADD":
            dst = args[0].upper()
            val = self._resolve_value(args[1])
            res = self.registers[dst] + val
            self.registers[dst] = res
            self.registers["ACC"] = res
            self._update_alu_flags(res)
            detail = f"{dst} <- {res} (Z={self.flags['Z']}, N={self.flags['N']})"
        elif op == "SUB":
            dst = args[0].upper()
            val = self._resolve_value(args[1])
            res = self.registers[dst] - val
            self.registers[dst] = res
            self.registers["ACC"] = res
            self._update_alu_flags(res)
            detail = f"{dst} <- {res} (Z={self.flags['Z']}, N={self.flags['N']})"
        elif op == "LOAD":
            dst = args[0].upper()
            addr = self._parse_mem_operand(args[1], instr.source_line)
            val = self.memory_read_cb(addr) if self.memory_read_cb else self.ram[addr]
            self.registers[dst] = val
            self.registers["ACC"] = val
            self._update_alu_flags(val)
            detail = f"{dst} <- RAM[{addr}] ({val})"
        elif op == "STORE":
            src = args[0].upper()
            addr = self._parse_mem_operand(args[1], instr.source_line)
            val = self.registers[src]
            if self.memory_write_cb:
                self.memory_write_cb(addr, val)
            else:
                self.ram[addr] = val
            detail = f"RAM[{addr}] <- {src} ({val})"
        elif op == "JMP":
            target = self._resolve_target(args[0])
            self.pc = target
            detail = f"PC <- {target} ({args[0]})"
        elif op == "JZ":
            if self.flags["Z"] == 1:
                target = self._resolve_target(args[0])
                self.pc = target
                detail = f"Z==1 -> PC <- {target} ({args[0]})"
            else:
                detail = "Z==0 -> branch not taken"

        return {
            "executed": True,
            "halted": self.flags["HALT"] == 1,
            "pc_before": pc_before,
            "instruction": instr,
            "detail": detail,
        }
