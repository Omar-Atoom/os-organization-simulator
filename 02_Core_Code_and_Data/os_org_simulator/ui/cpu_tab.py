"""CPU & RAM tab: assembly editor, execution controls, registers, RAM view, and step narrator."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable

from core.cpu import PRESET_PROGRAMS
from core.system import ComputerSystem
from .theme import COLORS, FONTS


class CPUTab(ttk.Frame):
    """Panel for editing/running Mini ISA programs and inspecting CPU/RAM state."""

    def __init__(
        self,
        parent: ttk.Notebook,
        system: ComputerSystem,
        on_state_change: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self.system = system
        self.on_state_change = on_state_change
        self._running = False
        self._after_id: str | None = None

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=4)
        self.columnconfigure(1, weight=6)
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=0)

        # LEFT: Program Editor & Presets
        left_card = ttk.LabelFrame(self, text=" Mini ISA Program & Presets ", style="Card.TLabelframe", padding=10)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(8, 4), pady=8)
        left_card.rowconfigure(1, weight=1)
        left_card.columnconfigure(0, weight=1)

        top_bar = ttk.Frame(left_card, style="Card.TFrame")
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        top_bar.columnconfigure(1, weight=1)

        ttk.Label(top_bar, text="Preset:", style="Card.TLabel").grid(row=0, column=0, padx=(0, 6))
        self.preset_var = tk.StringVar(value=next(iter(PRESET_PROGRAMS.keys())))
        self.preset_combo = ttk.Combobox(
            top_bar,
            textvariable=self.preset_var,
            values=list(PRESET_PROGRAMS.keys()),
            state="readonly",
        )
        self.preset_combo.grid(row=0, column=1, sticky="ew", padx=(0, 6))
        self.preset_combo.bind("<<ComboboxSelected>>", self._on_select_preset)

        ttk.Button(top_bar, text="Assemble / Load", style="Primary.TButton", command=self._on_assemble).grid(
            row=0, column=2
        )

        editor_wrap = tk.Frame(left_card, bg=COLORS["border"], bd=1)
        editor_wrap.grid(row=1, column=0, sticky="nsew")
        editor_wrap.rowconfigure(0, weight=1)
        editor_wrap.columnconfigure(0, weight=1)

        self.editor = tk.Text(
            editor_wrap,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            insertbackground=COLORS["cyan"],
            font=FONTS["mono"],
            wrap="none",
            relief="flat",
            padx=8,
            pady=8,
            undo=True,
        )
        self.editor.grid(row=0, column=0, sticky="nsew")
        self.editor.tag_configure("active_pc", background="#1E3A5F", foreground=COLORS["cyan"])
        self.editor.insert("1.0", PRESET_PROGRAMS[self.preset_var.get()])

        yscroll = ttk.Scrollbar(editor_wrap, orient="vertical", command=self.editor.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        self.editor.configure(yscrollcommand=yscroll.set)

        isa_hint = (
            "Supported ISA: MOV, LOAD [addr], STORE [addr], ADD, SUB, JMP, JZ, NOP, HALT | "
            "Init RAM with #DATA addr=val"
        )
        ttk.Label(left_card, text=isa_hint, style="Muted.TLabel", wraplength=420).grid(
            row=2, column=0, sticky="w", pady=(6, 0)
        )

        # RIGHT: Execution Controls, Registers, RAM Table
        right_col = ttk.Frame(self)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=8)
        right_col.columnconfigure(0, weight=1)
        right_col.rowconfigure(2, weight=1)

        # Controls card
        ctrl_card = ttk.LabelFrame(right_col, text=" Execution Controls ", style="Card.TLabelframe", padding=8)
        ctrl_card.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        self.btn_step = ttk.Button(ctrl_card, text="Step (1 Cycle)", style="Primary.TButton", command=self._on_step)
        self.btn_step.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_run = ttk.Button(ctrl_card, text="Run", style="Success.TButton", command=self._on_toggle_run)
        self.btn_run.pack(side=tk.LEFT, padx=(0, 6))

        self.btn_reset = ttk.Button(ctrl_card, text="Reset", command=self._on_reset)
        self.btn_reset.pack(side=tk.LEFT, padx=(0, 12))

        ttk.Label(ctrl_card, text="Speed (ms):", style="Card.TLabel").pack(side=tk.LEFT, padx=(4, 4))
        self.speed_var = tk.IntVar(value=450)
        self.speed_scale = ttk.Scale(ctrl_card, from_=80, to=1200, variable=self.speed_var, orient="horizontal", length=140)
        self.speed_scale.pack(side=tk.LEFT, padx=(0, 6))

        # Registers card
        reg_card = ttk.LabelFrame(right_col, text=" CPU Registers & Flags ", style="Card.TLabelframe", padding=8)
        reg_card.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        for col in range(5):
            reg_card.columnconfigure(col, weight=1)

        self.reg_labels: dict[str, tk.Label] = {}
        reg_items = [
            ("CYCLE", 0, 0),
            ("PC", 0, 1),
            ("IR", 0, 2),
            ("ACC", 0, 3),
            ("FLAGS", 0, 4),
            ("R0", 1, 0),
            ("R1", 1, 1),
            ("R2", 1, 2),
            ("R3", 1, 3),
            ("STATUS", 1, 4),
        ]
        for key, r, c in reg_items:
            tile = tk.Frame(reg_card, bg=COLORS["bg_panel"], highlightbackground=COLORS["border"], highlightthickness=1)
            tile.grid(row=r, column=c, sticky="ew", padx=3, pady=3)
            tk.Label(tile, text=key, bg=COLORS["bg_panel"], fg=COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(
                anchor="w", padx=6, pady=(3, 0)
            )
            val_lbl = tk.Label(tile, text="0", bg=COLORS["bg_panel"], fg=COLORS["cyan"], font=FONTS["kpi"])
            val_lbl.pack(anchor="w", padx=6, pady=(0, 4))
            self.reg_labels[key] = val_lbl

        # RAM card
        ram_card = ttk.LabelFrame(right_col, text=" Main Memory (RAM 0..63) ", style="Card.TLabelframe", padding=8)
        ram_card.grid(row=2, column=0, sticky="nsew")
        ram_card.rowconfigure(0, weight=1)
        ram_card.columnconfigure(0, weight=1)

        self.ram_tree = ttk.Treeview(
            ram_card,
            columns=("addr", "val", "hex", "note"),
            show="headings",
            height=10,
        )
        for col, title, width in [
            ("addr", "Address", 90),
            ("val", "Decimal Value", 120),
            ("hex", "Hex", 100),
            ("note", "State", 160),
        ]:
            self.ram_tree.heading(col, text=title)
            self.ram_tree.column(col, width=width, anchor="center")
        self.ram_tree.grid(row=0, column=0, sticky="nsew")
        self.ram_tree.tag_configure("nonzero", foreground=COLORS["emerald"])
        self.ram_tree.tag_configure("active_addr", background="#1E3A5F", foreground=COLORS["amber"])

        ram_scroll = ttk.Scrollbar(ram_card, orient="vertical", command=self.ram_tree.yview)
        ram_scroll.grid(row=0, column=1, sticky="ns")
        self.ram_tree.configure(yscrollcommand=ram_scroll.set)

        # BOTTOM: Live Step Narrator Banner
        narr_frame = tk.Frame(self, bg=COLORS["bg_card"], highlightbackground=COLORS["border"], highlightthickness=1)
        narr_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=(0, 8))
        self.narr_accent = tk.Frame(narr_frame, bg=COLORS["cyan"], width=6)
        self.narr_accent.pack(side=tk.LEFT, fill=tk.Y)
        self.narr_title = tk.Label(
            narr_frame,
            text="STEP NARRATOR:",
            bg=COLORS["bg_card"],
            fg=COLORS["cyan"],
            font=FONTS["body_bold"],
            padx=10,
        )
        self.narr_title.pack(side=tk.LEFT)
        self.narr_text = tk.Label(
            narr_frame,
            text="",
            bg=COLORS["bg_card"],
            fg=COLORS["text"],
            font=FONTS["body"],
            anchor="w",
            justify="left",
        )
        self.narr_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), pady=8)

    def _on_select_preset(self, _event: object = None) -> None:
        self.stop_running()
        name = self.preset_var.get()
        src = self.system.load_preset(name)
        self.editor.delete("1.0", tk.END)
        self.editor.insert("1.0", src)
        self.on_state_change()

    def _on_assemble(self) -> None:
        self.stop_running()
        src = self.editor.get("1.0", tk.END)
        try:
            self.system.load_program(src)
        except Exception as exc:
            messagebox.showerror("Assembly Error", str(exc))
            return
        self.on_state_change()

    def _on_step(self) -> None:
        self.system.step()
        if self.system.last_report.halted:
            self.stop_running()
        self.on_state_change()

    def _on_toggle_run(self) -> None:
        if self._running:
            self.stop_running()
        else:
            if self.system.cpu.flags["HALT"] == 1:
                self.system.reset()
            self._running = True
            self.btn_run.configure(text="Pause", style="Warn.TButton")
            self._schedule_next()

    def _schedule_next(self) -> None:
        if not self._running:
            return
        self.system.step()
        self.on_state_change()
        if self.system.last_report.halted:
            self.stop_running()
            return
        delay = max(60, int(self.speed_var.get()))
        self._after_id = self.after(delay, self._schedule_next)

    def stop_running(self) -> None:
        self._running = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except tk.TclError:
                pass
            self._after_id = None
        self.btn_run.configure(text="Run", style="Success.TButton")

    def _on_reset(self) -> None:
        self.stop_running()
        self.system.reset()
        self.on_state_change()

    def refresh(self) -> None:
        cpu = self.system.cpu
        rep = self.system.last_report

        self.reg_labels["CYCLE"].configure(text=str(self.system.cycle))
        self.reg_labels["PC"].configure(text=str(cpu.pc))
        ir_text = cpu.ir if len(cpu.ir) <= 18 else cpu.ir[:15] + "..."
        self.reg_labels["IR"].configure(text=ir_text, font=("Consolas", 10, "bold"))
        self.reg_labels["ACC"].configure(text=str(cpu.registers["ACC"]))
        self.reg_labels["FLAGS"].configure(
            text=f"Z={cpu.flags['Z']} N={cpu.flags['N']} M={cpu.flags.get('MODE', 1)}",
            font=("Consolas", 9, "bold"),
        )
        for reg in ("R0", "R1", "R2", "R3"):
            self.reg_labels[reg].configure(text=str(cpu.registers[reg]))

        if self.system.interrupts.active_isr is not None or cpu.flags.get("MODE", 1) == 0:
            self.reg_labels["STATUS"].configure(text="KERNEL (0)", fg=COLORS["rose"], font=("Consolas", 10, "bold"))
        elif cpu.flags["HALT"] == 1:
            self.reg_labels["STATUS"].configure(text="HALTED", fg=COLORS["amber"], font=("Consolas", 10, "bold"))
        else:
            self.reg_labels["STATUS"].configure(text="USER (1)", fg=COLORS["emerald"], font=("Consolas", 10, "bold"))

        # Highlight active PC source line in editor
        self.editor.tag_remove("active_pc", "1.0", tk.END)
        if 0 <= cpu.pc < len(cpu.instructions) and cpu.flags["HALT"] == 0:
            line_no = cpu.instructions[cpu.pc].source_line
            self.editor.tag_add("active_pc", f"{line_no}.0", f"{line_no}.end")

        # Update RAM Treeview
        last_addr = rep.cache_event.address if rep.cache_event else None
        self.ram_tree.delete(*self.ram_tree.get_children())
        for addr, val in enumerate(cpu.ram):
            tags: tuple[str, ...] = ()
            note = "—"
            if addr == last_addr:
                tags = ("active_addr",)
                note = "Last Accessed"
            elif val != 0:
                tags = ("nonzero",)
                note = "Active Data"
            self.ram_tree.insert("", tk.END, values=(f"[{addr}]", val, f"0x{val & 0xFFFF:04X}", note), tags=tags)

        # Update Narrator banner
        accent_map = {
            "EXECUTE": COLORS["emerald"] if (rep.cache_event and rep.cache_event.hit) else COLORS["cyan"],
            "INTERRUPT": COLORS["rose"],
            "IRET": COLORS["purple"],
            "HALTED": COLORS["amber"],
        }
        accent = accent_map.get(rep.phase, COLORS["cyan"])
        self.narr_accent.configure(bg=accent)
        self.narr_title.configure(fg=accent)
        self.narr_text.configure(text=rep.narration)
