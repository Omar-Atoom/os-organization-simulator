"""Integrated computer system coordinating CPU, Cache, and Interrupt Controller."""

from __future__ import annotations

from dataclasses import dataclass, field

from .cache import CacheAccessResult, CacheSimulator
from .cpu import CPU, PRESET_PROGRAMS
from .interrupts import InterruptController


@dataclass
class StepReport:
    """Result of advancing the integrated computer system by one cycle."""

    cycle: int
    phase: str
    instruction: str
    cache_event: CacheAccessResult | None = None
    interrupt_event: str | None = None
    narration: str = ""
    active_paths: set[str] = field(default_factory=set)
    halted: bool = False


class ComputerSystem:
    """Unified simulation engine wiring CPU <-> Cache <-> RAM and Interrupts."""

    def __init__(self, cache_capacity: int = 4, cache_policy: str = "LRU", ram_size: int = 64) -> None:
        self.cache = CacheSimulator(capacity=cache_capacity, policy=cache_policy)
        self.interrupts = InterruptController()
        self.memory_trace: list[int] = []
        self._cycle_cache_event: CacheAccessResult | None = None

        self.cpu = CPU(
            ram_size=ram_size,
            memory_read_cb=self._on_memory_read,
            memory_write_cb=self._on_memory_write,
        )
        self.cycle: int = 0
        self.last_report: StepReport = StepReport(
            cycle=0,
            phase="READY",
            instruction="IDLE",
            narration="System ready. Select a preset or write Mini ISA code and press Step or Run.",
        )
        self.load_preset("Sum 1..5 (CPU Basics)")

    def _on_memory_read(self, address: int) -> int:
        res = self.cache.access(address, self.cpu.ram, write_value=None)
        self._cycle_cache_event = res
        self.memory_trace.append(address)
        return res.value

    def _on_memory_write(self, address: int, value: int) -> None:
        res = self.cache.access(address, self.cpu.ram, write_value=value)
        self._cycle_cache_event = res
        self.memory_trace.append(address)

    def load_program(self, source: str) -> None:
        """Assemble and load custom program, resetting system state."""
        self.cpu.load_program(source)
        self.cache.reset()
        self.interrupts.reset()
        self.memory_trace = []
        self.cycle = 0
        self.last_report = StepReport(
            cycle=0,
            phase="READY",
            instruction="LOADED",
            narration=f"Loaded {len(self.cpu.instructions)} instructions. Press Step or Run to begin.",
        )

    def load_preset(self, name: str) -> str:
        """Load one of the curated preset assembly programs."""
        if name not in PRESET_PROGRAMS:
            raise ValueError(f"Unknown preset '{name}'")
        src = PRESET_PROGRAMS[name]
        self.load_program(src)
        self.last_report.narration = f"Loaded preset '{name}'. Press Step or Run to execute."
        return src

    def reset(self) -> None:
        """Reset CPU, Cache, Interrupts, and cycle counter while keeping current program."""
        self.cpu.reset(preserve_program=True)
        self.cache.reset()
        self.interrupts.reset()
        self.memory_trace = []
        self.cycle = 0
        self.last_report = StepReport(
            cycle=0,
            phase="READY",
            instruction="RESET",
            narration="System reset. Ready to execute from PC=0.",
        )

    def trigger_interrupt(self, irq_or_device: int | str) -> None:
        """Raise an interrupt from an external I/O device."""
        self.interrupts.trigger(irq_or_device, self.cycle)

    def step(self) -> StepReport:
        """Advance the integrated system by one cycle."""
        self.cycle += 1
        self._cycle_cache_event = None

        # 1. If an ISR is currently executing, complete it and return via IRET
        if self.interrupts.active_isr is not None:
            active_dev = self.interrupts.active_isr["device"]
            active_isr = self.interrupts.active_isr["isr"]
            restored = self.interrupts.finish_isr(self.cycle)
            if restored is not None:
                self.cpu.restore_context(restored)
            self.cpu.flags["MODE"] = 1
            report = StepReport(
                cycle=self.cycle,
                phase="IRET",
                instruction=f"IRET ({active_isr})",
                interrupt_event=f"IRET from {active_dev}",
                narration=(
                    f"Cycle {self.cycle}: IRET — Completed {active_isr}, "
                    f"restored CPU context from Stack (PC={self.cpu.pc}, Mode=USER(1))."
                ),
                active_paths={"cpu", "io_iret", "stack"},
                halted=self.cpu.flags["HALT"] == 1,
            )
            self.last_report = report
            return report

        # 2. Periodic Auto-Timer IRQ check
        if (
            self.interrupts.auto_timer_enabled
            and self.cpu.flags["HALT"] == 0
            and self.interrupts.auto_timer_interval > 0
            and self.cycle % self.interrupts.auto_timer_interval == 0
        ):
            self.interrupts.trigger("Timer", self.cycle)

        # 3. Handle highest-priority pending IRQ if interrupts are enabled and CPU is not halted
        if (
            self.interrupts.interrupts_enabled
            and self.interrupts.pending
            and self.cpu.flags["HALT"] == 0
        ):
            ctx = self.cpu.snapshot_context()
            req = self.interrupts.accept_next(ctx, self.cycle)
            assert req is not None
            self.cpu.flags["MODE"] = 0
            self.cpu.ir = req.isr
            report = StepReport(
                cycle=self.cycle,
                phase="INTERRUPT",
                instruction=req.isr,
                interrupt_event=f"{req.device} IRQ (P{req.priority})",
                narration=(
                    f"Cycle {self.cycle}: INTERRUPT — {req.device} (Priority {req.priority}) accepted! "
                    f"Switched to Mode=KERNEL(0), saved PC={ctx['PC']} on Stack, jumped to {req.isr}."
                ),
                active_paths={"cpu", "io_irq", "stack"},
                halted=False,
            )
            self.last_report = report
            return report

        # 4. Execute one CPU Fetch-Decode-Execute instruction
        exec_res = self.cpu.step()
        if not exec_res["executed"]:
            report = StepReport(
                cycle=self.cycle,
                phase="HALTED",
                instruction="HALT",
                narration=f"Cycle {self.cycle}: {exec_res['detail']}",
                active_paths={"cpu"},
                halted=True,
            )
            self.last_report = report
            return report

        instr = exec_res["instruction"]
        cache_evt = self._cycle_cache_event
        paths: set[str] = {"cpu"}
        narration = (
            f"Cycle {self.cycle}: FETCH '{instr.raw}' at PC={exec_res['pc_before']} "
            f"-> EXECUTE: {exec_res['detail']}"
        )

        if cache_evt is not None:
            if cache_evt.hit:
                paths.add("cache_hit")
                cache_msg = (
                    f"CACHE HIT at line {cache_evt.line_index} for RAM[{cache_evt.address}]"
                )
            else:
                paths.add("cache_miss")
                paths.add("ram")
                evict_txt = (
                    f" (evicted RAM[{cache_evt.evicted_address}])"
                    if cache_evt.evicted_address is not None
                    else ""
                )
                cache_msg = (
                    f"CACHE MISS for RAM[{cache_evt.address}] -> loaded into line "
                    f"{cache_evt.line_index}{evict_txt}"
                )
            narration += f" | {cache_msg}"

        if not self.interrupts.interrupts_enabled and self.interrupts.pending:
            narration += f" | [IRQs MASKED (Ch.6): {len(self.interrupts.pending)} pending]"

        report = StepReport(
            cycle=self.cycle,
            phase="EXECUTE",
            instruction=instr.raw,
            cache_event=cache_evt,
            narration=narration,
            active_paths=paths,
            halted=exec_res["halted"],
        )
        self.last_report = report
        return report
