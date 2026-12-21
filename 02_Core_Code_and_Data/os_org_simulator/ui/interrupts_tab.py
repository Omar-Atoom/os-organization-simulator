"""Interrupts tab: manual IRQ triggers, Auto-Timer, IVT table, Stack viewer, and Event Log."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from core.interrupts import IVT_ENTRIES
from core.system import ComputerSystem
from .theme import COLORS, FONTS


class InterruptsTab(ttk.Frame):
    """Panel for simulating hardware interrupts, priorities, and context save/restore."""

    def __init__(
        self,
        parent: ttk.Notebook,
        system: ComputerSystem,
        on_state_change: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self.system = system
        self.on_state_change = on_state_change
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)
        self.rowconfigure(2, weight=1)

        # TOP: Trigger Controls (two clean rows)
        ctrl = ttk.LabelFrame(self, text=" Virtual I/O Devices & Interrupt Controls ", style="Card.TLabelframe", padding=10)
        ctrl.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=(8, 4))

        row1 = tk.Frame(ctrl, bg=COLORS["bg_card"])
        row1.pack(fill=tk.X)

        ttk.Button(
            row1,
            text="Trigger Timer IRQ (P1 - Highest)",
            style="Danger.TButton",
            command=lambda: self._trigger("Timer"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            row1,
            text="Trigger Disk I/O IRQ (P2)",
            style="Warn.TButton",
            command=lambda: self._trigger("Disk I/O"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(
            row1,
            text="Trigger Keyboard IRQ (P3)",
            style="Primary.TButton",
            command=lambda: self._trigger("Keyboard"),
        ).pack(side=tk.LEFT, padx=(0, 14))

        self.auto_var = tk.BooleanVar(value=self.system.interrupts.auto_timer_enabled)
        ttk.Checkbutton(
            row1,
            text="Auto-Timer Every",
            variable=self.auto_var,
            command=self._on_auto_toggle,
        ).pack(side=tk.LEFT, padx=(4, 4))

        self.interval_var = tk.IntVar(value=self.system.interrupts.auto_timer_interval)
        self.interval_spin = ttk.Spinbox(
            row1,
            from_=2,
            to=25,
            width=4,
            textvariable=self.interval_var,
            command=self._on_auto_toggle,
        )
        self.interval_spin.pack(side=tk.LEFT, padx=(0, 4))
        ttk.Label(row1, text="cycles", style="Card.TLabel").pack(side=tk.LEFT, padx=(0, 12))

        row2 = tk.Frame(ctrl, bg=COLORS["bg_card"])
        row2.pack(fill=tk.X, pady=(6, 0))

        self.irq_enabled_var = tk.BooleanVar(value=self.system.interrupts.interrupts_enabled)
        ttk.Checkbutton(
            row2,
            text="Interrupts Enabled (Ch.6 Critical-Section Mask)",
            variable=self.irq_enabled_var,
            command=self._on_mask_toggle,
        ).pack(side=tk.LEFT)

        self.status_lbl = tk.Label(
            row2,
            text="Pending: 0 | Active ISR: None",
            bg=COLORS["bg_card"],
            fg=COLORS["cyan"],
            font=FONTS["body_bold"],
        )
        self.status_lbl.pack(side=tk.RIGHT)

        # MIDDLE LEFT: IVT Table
        ivt_card = ttk.LabelFrame(self, text=" Interrupt Vector Table (IVT) ", style="Card.TLabelframe", padding=8)
        ivt_card.grid(row=1, column=0, sticky="nsew", padx=(8, 4), pady=4)
        ivt_card.rowconfigure(0, weight=1)
        ivt_card.columnconfigure(0, weight=1)

        self.ivt_tree = ttk.Treeview(
            ivt_card,
            columns=("irq", "dev", "prio", "isr", "desc"),
            show="headings",
            height=5,
        )
        for col, title, w in [
            ("irq", "IRQ", 55),
            ("dev", "Device", 95),
            ("prio", "Priority", 75),
            ("isr", "ISR Address", 130),
            ("desc", "Handler Purpose", 190),
        ]:
            self.ivt_tree.heading(col, text=title)
            self.ivt_tree.column(col, width=w, anchor="center" if col in ("irq", "prio") else "w")
        self.ivt_tree.grid(row=0, column=0, sticky="nsew")
        for entry in IVT_ENTRIES:
            self.ivt_tree.insert(
                "",
                tk.END,
                values=(entry["irq"], entry["device"], f"P{entry['priority']}", entry["isr"], entry["description"]),
            )

        # MIDDLE RIGHT: CPU Context Stack
        stack_card = ttk.LabelFrame(
            self,
            text=" CPU Context Stack (Saved on IRQ, Popped on IRET) ",
            style="Card.TLabelframe",
            padding=8,
        )
        stack_card.grid(row=1, column=1, sticky="nsew", padx=(4, 8), pady=4)
        stack_card.rowconfigure(0, weight=1)
        stack_card.columnconfigure(0, weight=1)

        self.stack_tree = ttk.Treeview(
            stack_card,
            columns=("frame", "dev", "pc", "regs", "flags"),
            show="headings",
            height=5,
        )
        for col, title, w in [
            ("frame", "Frame", 60),
            ("dev", "Device / ISR", 150),
            ("pc", "Saved PC", 75),
            ("regs", "Saved Registers", 175),
            ("flags", "FLAGS", 105),
        ]:
            self.stack_tree.heading(col, text=title)
            self.stack_tree.column(col, width=w, anchor="center")
        self.stack_tree.grid(row=0, column=0, sticky="nsew")
        self.stack_tree.tag_configure("top", foreground=COLORS["rose"])

        # BOTTOM: Chronological Event Log
        log_card = ttk.LabelFrame(self, text=" Interrupt Event Log ", style="Card.TLabelframe", padding=8)
        log_card.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=8, pady=(4, 8))
        log_card.rowconfigure(0, weight=1)
        log_card.columnconfigure(0, weight=1)

        self.log_tree = ttk.Treeview(
            log_card,
            columns=("cycle", "event", "device", "priority", "details"),
            show="headings",
            height=8,
        )
        for col, title, w in [
            ("cycle", "Cycle", 70),
            ("event", "Event Type", 130),
            ("device", "Device", 110),
            ("priority", "Priority", 80),
            ("details", "Details", 520),
        ]:
            self.log_tree.heading(col, text=title)
            self.log_tree.column(col, width=w, anchor="center" if col in ("cycle", "priority") else "w")
        self.log_tree.grid(row=0, column=0, sticky="nsew")
        self.log_tree.tag_configure("IRQ_RAISED", foreground=COLORS["amber"])
        self.log_tree.tag_configure("IRQ_ACCEPTED", foreground=COLORS["rose"])
        self.log_tree.tag_configure("IRET", foreground=COLORS["emerald"])

        log_scroll = ttk.Scrollbar(log_card, orient="vertical", command=self.log_tree.yview)
        log_scroll.grid(row=0, column=1, sticky="ns")
        self.log_tree.configure(yscrollcommand=log_scroll.set)

    def _trigger(self, device: str) -> None:
        self.system.trigger_interrupt(device)
        self.on_state_change()

    def _on_auto_toggle(self) -> None:
        self.system.interrupts.auto_timer_enabled = bool(self.auto_var.get())
        try:
            self.system.interrupts.auto_timer_interval = max(2, int(self.interval_var.get()))
        except (tk.TclError, ValueError):
            self.system.interrupts.auto_timer_interval = 5

    def _on_mask_toggle(self) -> None:
        self.system.interrupts.interrupts_enabled = bool(self.irq_enabled_var.get())
        self.on_state_change()

    def refresh(self) -> None:
        ctrl = self.system.interrupts
        self.irq_enabled_var.set(ctrl.interrupts_enabled)
        pending_str = ", ".join(f"{r.device}(P{r.priority})" for r in ctrl.pending) or "0"
        active_str = ctrl.active_isr["isr"] if ctrl.active_isr else "None"
        if not ctrl.interrupts_enabled:
            self.status_lbl.configure(
                text=f"IRQs: MASKED  |  Pending: [{pending_str}]  |  Active ISR: {active_str}",
                fg=COLORS["amber"],
            )
        else:
            self.status_lbl.configure(
                text=f"Pending: [{pending_str}]  |  Active ISR: {active_str}",
                fg=COLORS["cyan"],
            )

        self.stack_tree.delete(*self.stack_tree.get_children())
        for idx, frame in enumerate(reversed(ctrl.stack)):
            regs_txt = f"ACC={frame['ACC']} R0={frame['R0']} R1={frame['R1']}"
            flags_txt = f"Z={frame['FLAGS']['Z']} N={frame['FLAGS']['N']} M={frame['FLAGS'].get('MODE', 1)}"
            tag = ("top",) if idx == 0 else ()
            self.stack_tree.insert(
                "",
                tk.END,
                values=(len(ctrl.stack) - idx, f"{frame['device']} ({frame['isr']})", frame["PC"], regs_txt, flags_txt),
                tags=tag,
            )

        self.log_tree.delete(*self.log_tree.get_children())
        for entry in reversed(ctrl.event_log):
            self.log_tree.insert(
                "",
                tk.END,
                values=(entry["cycle"], entry["event"], entry["device"], f"P{entry['priority']}", entry["details"]),
                tags=(entry["event"],),
            )
