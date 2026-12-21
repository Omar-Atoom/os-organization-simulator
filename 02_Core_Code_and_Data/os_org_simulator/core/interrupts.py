"""Interrupt controller, IVT, virtual I/O devices, priority queue, and context stack."""

from __future__ import annotations

from dataclasses import dataclass


IVT_ENTRIES: tuple[dict, ...] = (
    {
        "irq": 0,
        "device": "Timer",
        "priority": 1,
        "isr": "0xF0: ISR_TIMER",
        "description": "Periodic system clock tick",
    },
    {
        "irq": 1,
        "device": "Disk I/O",
        "priority": 2,
        "isr": "0xF1: ISR_DISK",
        "description": "Disk read/write completion",
    },
    {
        "irq": 2,
        "device": "Keyboard",
        "priority": 3,
        "isr": "0xF2: ISR_KEYBOARD",
        "description": "User keystroke input ready",
    },
)


@dataclass
class InterruptRequest:
    """Queued hardware interrupt waiting for CPU service."""

    irq: int
    device: str
    priority: int
    isr: str
    arrival_cycle: int
    seq: int


class InterruptController:
    """Manages IVT lookup, priority ordering, CPU context stack, and event logs."""

    def __init__(self) -> None:
        self.ivt: dict[int, dict] = {entry["irq"]: dict(entry) for entry in IVT_ENTRIES}
        self._by_device: dict[str, dict] = {entry["device"].lower(): dict(entry) for entry in IVT_ENTRIES}
        self.pending: list[InterruptRequest] = []
        self.stack: list[dict] = []
        self.active_isr: dict | None = None
        self.auto_timer_enabled: bool = False
        self.auto_timer_interval: int = 5
        self.interrupts_enabled: bool = True
        self.event_log: list[dict] = []
        self._seq: int = 0

    def reset(self) -> None:
        """Clear pending IRQs, stack frames, active ISR, and logs."""
        self.pending = []
        self.stack = []
        self.active_isr = None
        self.interrupts_enabled = True
        self.event_log = []
        self._seq = 0

    def resolve_entry(self, irq_or_device: int | str) -> dict:
        """Look up an IVT entry by IRQ number or device name."""
        if isinstance(irq_or_device, int):
            if irq_or_device not in self.ivt:
                raise ValueError(f"Unknown IRQ {irq_or_device}")
            return self.ivt[irq_or_device]
        key = str(irq_or_device).strip().lower()
        if key not in self._by_device:
            raise ValueError(f"Unknown I/O device '{irq_or_device}'")
        return self._by_device[key]

    def trigger(self, irq_or_device: int | str, cycle: int) -> InterruptRequest:
        """Enqueue a new interrupt request and sort pending queue by priority."""
        entry = self.resolve_entry(irq_or_device)
        self._seq += 1
        req = InterruptRequest(
            irq=entry["irq"],
            device=entry["device"],
            priority=entry["priority"],
            isr=entry["isr"],
            arrival_cycle=cycle,
            seq=self._seq,
        )
        self.pending.append(req)
        self.pending.sort(key=lambda r: (r.priority, r.arrival_cycle, r.seq))
        self.event_log.append(
            {
                "cycle": cycle,
                "event": "IRQ_RAISED",
                "device": req.device,
                "priority": req.priority,
                "details": f"IRQ {req.irq} queued ({req.isr})",
            }
        )
        return req

    def accept_next(self, cpu_context: dict, cycle: int) -> InterruptRequest | None:
        """Pop the highest-priority IRQ, push CPU context onto Stack, and enter ISR."""
        if not self.pending:
            return None
        req = self.pending.pop(0)
        frame = {
            "irq": req.irq,
            "device": req.device,
            "isr": req.isr,
            **cpu_context,
        }
        self.stack.append(frame)
        self.active_isr = {
            "irq": req.irq,
            "device": req.device,
            "priority": req.priority,
            "isr": req.isr,
            "started_cycle": cycle,
        }
        self.event_log.append(
            {
                "cycle": cycle,
                "event": "IRQ_ACCEPTED",
                "device": req.device,
                "priority": req.priority,
                "details": f"Saved PC={cpu_context['PC']} to Stack; executing {req.isr}",
            }
        )
        return req

    def finish_isr(self, cycle: int) -> dict | None:
        """Complete active ISR, pop saved context from Stack (IRET), and return it."""
        if self.active_isr is None or not self.stack:
            return None
        isr_info = self.active_isr
        self.active_isr = None
        restored = self.stack.pop()
        self.event_log.append(
            {
                "cycle": cycle,
                "event": "IRET",
                "device": isr_info["device"],
                "priority": isr_info["priority"],
                "details": f"Completed {isr_info['isr']}; restored PC={restored['PC']}",
            }
        )
        return restored
