"""Cache & Storage Hierarchy tab: live cache lines, trace tester, LRU vs FIFO chart, and CSV export."""

from __future__ import annotations

import importlib.util
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from core.cache import CacheSimulator
from core.system import ComputerSystem
from .theme import COLORS, FONTS

HAS_MATPLOTLIB = importlib.util.find_spec("matplotlib") is not None
if HAS_MATPLOTLIB:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure


DEFAULT_TRACE = "10 11 12 13 10 11 14 10 11 15 10 11"


class CacheTab(ttk.Frame):
    """Panel for inspecting live Cache state and comparing LRU vs FIFO replacement."""

    def __init__(
        self,
        parent: ttk.Notebook,
        system: ComputerSystem,
        on_state_change: Callable[[], None],
    ) -> None:
        super().__init__(parent)
        self.system = system
        self.on_state_change = on_state_change
        self._last_cmp_rows: list[dict] = []
        self._build_ui()
        self.refresh()
        self._on_compare()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=4)
        self.columnconfigure(1, weight=6)
        self.rowconfigure(1, weight=1)

        # TOP: Config & Live KPI Cards
        top_card = ttk.LabelFrame(self, text=" Cache Configuration & Live Performance ", style="Card.TLabelframe", padding=10)
        top_card.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=(8, 4))

        cfg = ttk.Frame(top_card, style="Card.TFrame")
        cfg.pack(side=tk.LEFT, padx=(0, 16))

        ttk.Label(cfg, text="Policy:", style="Card.TLabel").grid(row=0, column=0, padx=(0, 6))
        self.policy_var = tk.StringVar(value=self.system.cache.policy)
        policy_cb = ttk.Combobox(cfg, textvariable=self.policy_var, values=["LRU", "FIFO"], state="readonly", width=8)
        policy_cb.grid(row=0, column=1, padx=(0, 12))
        policy_cb.bind("<<ComboboxSelected>>", self._on_config_change)

        ttk.Label(cfg, text="Cache Lines:", style="Card.TLabel").grid(row=0, column=2, padx=(0, 6))
        self.cap_var = tk.IntVar(value=self.system.cache.capacity)
        cap_cb = ttk.Combobox(cfg, textvariable=self.cap_var, values=[2, 4, 8, 16], state="readonly", width=6)
        cap_cb.grid(row=0, column=3, padx=(0, 12))
        cap_cb.bind("<<ComboboxSelected>>", self._on_config_change)

        ttk.Button(cfg, text="Apply & Clear Cache", command=self._on_config_change).grid(row=0, column=4)

        kpi_wrap = ttk.Frame(top_card, style="Card.TFrame")
        kpi_wrap.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        self.kpi_labels: dict[str, tk.Label] = {}
        for idx, (key, title, color) in enumerate(
            [
                ("hits", "Hits", COLORS["emerald"]),
                ("misses", "Misses", COLORS["rose"]),
                ("ratio", "Hit Ratio", COLORS["cyan"]),
                ("amat", "AMAT (cycles)", COLORS["amber"]),
            ]
        ):
            box = tk.Frame(kpi_wrap, bg=COLORS["bg_panel"], highlightbackground=COLORS["border"], highlightthickness=1)
            box.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4)
            tk.Label(box, text=title, bg=COLORS["bg_panel"], fg=COLORS["muted"], font=("Segoe UI", 8, "bold")).pack(
                anchor="w", padx=8, pady=(3, 0)
            )
            lbl = tk.Label(box, text="0", bg=COLORS["bg_panel"], fg=color, font=FONTS["kpi"])
            lbl.pack(anchor="w", padx=8, pady=(0, 4))
            self.kpi_labels[key] = lbl

        # LEFT: Live Cache Lines Table
        lines_card = ttk.LabelFrame(self, text=" Live Cache Lines (Integrated with CPU) ", style="Card.TLabelframe", padding=8)
        lines_card.grid(row=1, column=0, sticky="nsew", padx=(8, 4), pady=(4, 8))
        lines_card.rowconfigure(0, weight=1)
        lines_card.columnconfigure(0, weight=1)

        self.lines_tree = ttk.Treeview(
            lines_card,
            columns=("idx", "valid", "addr", "val", "lru", "fifo"),
            show="headings",
            height=12,
        )
        for col, title, w in [
            ("idx", "Line", 55),
            ("valid", "Valid", 55),
            ("addr", "RAM Addr", 85),
            ("val", "Value", 80),
            ("lru", "Last Used", 85),
            ("fifo", "Inserted", 80),
        ]:
            self.lines_tree.heading(col, text=title)
            self.lines_tree.column(col, width=w, anchor="center")
        self.lines_tree.grid(row=0, column=0, sticky="nsew")
        self.lines_tree.tag_configure("valid", foreground=COLORS["emerald"])
        self.lines_tree.tag_configure("last_hit", background="#064E3B", foreground=COLORS["emerald"])
        self.lines_tree.tag_configure("last_miss", background="#451A03", foreground=COLORS["amber"])

        # RIGHT: Trace Mode, Comparison Table, & Chart
        bench_card = ttk.LabelFrame(
            self,
            text=" Trace Mode & LRU vs FIFO Benchmark ",
            style="Card.TLabelframe",
            padding=8,
        )
        bench_card.grid(row=1, column=1, sticky="nsew", padx=(4, 8), pady=(4, 8))
        bench_card.columnconfigure(0, weight=1)
        bench_card.rowconfigure(3, weight=1)

        trace_row = ttk.Frame(bench_card, style="Card.TFrame")
        trace_row.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        trace_row.columnconfigure(1, weight=1)

        ttk.Label(trace_row, text="Address Trace:", style="Card.TLabel").grid(row=0, column=0, padx=(0, 6))
        self.trace_var = tk.StringVar(value=DEFAULT_TRACE)
        self.trace_entry = tk.Entry(
            trace_row,
            textvariable=self.trace_var,
            bg=COLORS["bg_input"],
            fg=COLORS["text"],
            insertbackground=COLORS["cyan"],
            font=FONTS["mono"],
            relief="flat",
        )
        self.trace_entry.grid(row=0, column=1, sticky="ew", ipady=4)

        btn_row = ttk.Frame(bench_card, style="Card.TFrame")
        btn_row.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        ttk.Button(btn_row, text="Run Trace (Active Policy)", command=self._on_run_trace).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_row, text="Compare LRU vs FIFO", style="Primary.TButton", command=self._on_compare).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        ttk.Button(btn_row, text="Use CPU History", command=self._on_use_cpu_history).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(btn_row, text="Export CSV", style="Success.TButton", command=self._on_export_csv).pack(side=tk.RIGHT)

        self.cmp_tree = ttk.Treeview(
            bench_card,
            columns=("cap", "lru_h", "lru_r", "lru_a", "fifo_h", "fifo_r", "fifo_a"),
            show="headings",
            height=4,
        )
        for col, title, w in [
            ("cap", "Lines", 55),
            ("lru_h", "LRU Hits", 75),
            ("lru_r", "LRU Hit %", 85),
            ("lru_a", "LRU AMAT", 85),
            ("fifo_h", "FIFO Hits", 75),
            ("fifo_r", "FIFO Hit %", 85),
            ("fifo_a", "FIFO AMAT", 85),
        ]:
            self.cmp_tree.heading(col, text=title)
            self.cmp_tree.column(col, width=w, anchor="center")
        self.cmp_tree.grid(row=2, column=0, sticky="ew", pady=(0, 6))

        # Chart Host
        self.chart_host = tk.Frame(bench_card, bg=COLORS["bg_panel"], highlightbackground=COLORS["border"], highlightthickness=1)
        self.chart_host.grid(row=3, column=0, sticky="nsew")

        if HAS_MATPLOTLIB:
            self.fig = Figure(figsize=(5.5, 2.7), dpi=96, facecolor=COLORS["bg_panel"])
            self.ax = self.fig.add_subplot(111)
            self.mpl_canvas = FigureCanvasTkAgg(self.fig, master=self.chart_host)
            self.mpl_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            self.chart_canvas = tk.Canvas(self.chart_host, bg=COLORS["bg_panel"], highlightthickness=0, height=210)
            self.chart_canvas.pack(fill=tk.BOTH, expand=True)
            self.chart_canvas.bind("<Configure>", lambda _e: self._draw_canvas_chart())

    def _parse_trace(self) -> list[int]:
        raw = self.trace_var.get().replace(",", " ").split()
        if not raw:
            raise ValueError("Address trace cannot be empty.")
        addrs = [int(tok) for tok in raw]
        if any(a < 0 or a > 63 for a in addrs):
            raise ValueError("All trace addresses must be between 0 and 63.")
        return addrs

    def _on_config_change(self, _event: object = None) -> None:
        self.system.cache.configure(capacity=int(self.cap_var.get()), policy=self.policy_var.get())
        self.on_state_change()

    def _on_use_cpu_history(self) -> None:
        if not self.system.memory_trace:
            messagebox.showinfo("CPU History Empty", "Execute a program with LOAD/STORE first to capture CPU memory accesses.")
            return
        self.trace_var.set(" ".join(str(a) for a in self.system.memory_trace))
        self._on_compare()

    def _on_run_trace(self) -> None:
        try:
            addrs = self._parse_trace()
        except ValueError as exc:
            messagebox.showerror("Invalid Trace", str(exc))
            return
        self.system.cache.configure(capacity=int(self.cap_var.get()), policy=self.policy_var.get())
        self.system.cache.run_trace(addrs, ram_size=len(self.system.cpu.ram))
        self.on_state_change()

    def _on_compare(self) -> None:
        try:
            addrs = self._parse_trace()
        except ValueError as exc:
            messagebox.showerror("Invalid Trace", str(exc))
            return
        rows = CacheSimulator.compare_policies(addrs, capacities=(2, 4, 8))
        self._last_cmp_rows = rows
        self.cmp_tree.delete(*self.cmp_tree.get_children())
        for r in rows:
            self.cmp_tree.insert(
                "",
                tk.END,
                values=(
                    r["capacity"],
                    r["lru_hits"],
                    f"{r['lru_hit_ratio']:.1f}%",
                    r["lru_amat"],
                    r["fifo_hits"],
                    f"{r['fifo_hit_ratio']:.1f}%",
                    r["fifo_amat"],
                ),
            )
        if HAS_MATPLOTLIB:
            self._draw_matplotlib_chart()
        else:
            self._draw_canvas_chart()

    def _on_export_csv(self) -> None:
        try:
            addrs = self._parse_trace()
        except ValueError as exc:
            messagebox.showerror("Invalid Trace", str(exc))
            return
        path = filedialog.asksaveasfilename(
            title="Export LRU vs FIFO Comparison",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="cache_comparison.csv",
        )
        if not path:
            return
        CacheSimulator.export_comparison_csv(path, addrs, capacities=(2, 4, 8))
        messagebox.showinfo("Export Complete", f"Saved comparison report to:\n{path}")

    def _draw_matplotlib_chart(self) -> None:
        if not self._last_cmp_rows:
            return
        ax = self.ax
        ax.clear()
        ax.set_facecolor(COLORS["bg_panel"])
        caps = [r["capacity"] for r in self._last_cmp_rows]
        lru_vals = [r["lru_hit_ratio"] for r in self._last_cmp_rows]
        fifo_vals = [r["fifo_hit_ratio"] for r in self._last_cmp_rows]

        xs = list(range(len(caps)))
        w = 0.34
        b1 = ax.bar([x - w / 2 for x in xs], lru_vals, width=w, label="LRU", color=COLORS["emerald"])
        b2 = ax.bar([x + w / 2 for x in xs], fifo_vals, width=w, label="FIFO", color=COLORS["amber"])
        ax.set_xticks(xs)
        ax.set_xticklabels([f"{c} Lines" for c in caps], color=COLORS["text"])
        ax.set_ylim(0, 108)
        ax.set_ylabel("Hit Ratio (%)", color=COLORS["text"])
        ax.set_title("LRU vs FIFO Hit Ratio Comparison", color=COLORS["cyan"], fontsize=10, fontweight="bold")
        ax.tick_params(colors=COLORS["muted"])
        ax.grid(axis="y", color=COLORS["border"], linestyle="--", alpha=0.5)
        for spine in ax.spines.values():
            spine.set_color(COLORS["border"])
        ax.legend(facecolor=COLORS["bg_card"], edgecolor=COLORS["border"], labelcolor=COLORS["text"])
        for bar in list(b1) + list(b2):
            h = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2, h + 2, f"{h:.1f}%", ha="center", va="bottom", color=COLORS["text"], fontsize=8)
        self.fig.tight_layout()
        self.mpl_canvas.draw_idle()

    def _draw_canvas_chart(self) -> None:
        c = self.chart_canvas
        c.delete("all")
        if not self._last_cmp_rows:
            return

        w = max(c.winfo_width(), 440)
        h = max(c.winfo_height(), 210)
        pad_l, pad_r, pad_t, pad_b = 46, 20, 32, 34
        plot_w = max(120, w - pad_l - pad_r)
        plot_h = max(80, h - pad_t - pad_b)

        # Title & Legend
        c.create_text(pad_l, 14, text="LRU vs FIFO Hit Ratio (%)", anchor="w", fill=COLORS["cyan"], font=FONTS["body_bold"])
        c.create_rectangle(w - 145, 8, w - 133, 20, fill=COLORS["emerald"], outline="")
        c.create_text(w - 128, 14, text="LRU", anchor="w", fill=COLORS["text"], font=("Segoe UI", 8, "bold"))
        c.create_rectangle(w - 82, 8, w - 70, 20, fill=COLORS["amber"], outline="")
        c.create_text(w - 65, 14, text="FIFO", anchor="w", fill=COLORS["text"], font=("Segoe UI", 8, "bold"))

        # Gridlines 0..100
        for pct in (0, 25, 50, 75, 100):
            y = pad_t + plot_h - (pct / 100.0) * plot_h
            c.create_line(pad_l, y, w - pad_r, y, fill=COLORS["border"], dash=(3, 3))
            c.create_text(pad_l - 6, y, text=f"{pct}%", anchor="e", fill=COLORS["muted"], font=("Consolas", 8))

        n = len(self._last_cmp_rows)
        group_w = plot_w / max(n, 1)
        bar_w = min(36, max(16, group_w * 0.26))

        for i, row in enumerate(self._last_cmp_rows):
            cx = pad_l + (i + 0.5) * group_w
            base_y = pad_t + plot_h

            for offset, val, color in [
                (-bar_w * 0.6, row["lru_hit_ratio"], COLORS["emerald"]),
                (bar_w * 0.6, row["fifo_hit_ratio"], COLORS["amber"]),
            ]:
                bh = (min(100.0, max(0.0, val)) / 100.0) * plot_h
                bx1 = cx + offset - bar_w / 2
                bx2 = cx + offset + bar_w / 2
                by1 = base_y - bh
                c.create_rectangle(bx1, by1, bx2, base_y, fill=color, outline="")
                c.create_text(
                    (bx1 + bx2) / 2,
                    max(pad_t + 6, by1 - 8),
                    text=f"{val:.0f}%",
                    fill=COLORS["text"],
                    font=("Consolas", 8, "bold"),
                )

            c.create_text(cx, base_y + 14, text=f"{row['capacity']} Lines", fill=COLORS["text"], font=FONTS["body_bold"])

    def refresh(self) -> None:
        cache = self.system.cache
        self.policy_var.set(cache.policy)
        self.cap_var.set(cache.capacity)

        self.kpi_labels["hits"].configure(text=str(cache.hits))
        self.kpi_labels["misses"].configure(text=str(cache.misses))
        self.kpi_labels["ratio"].configure(text=f"{cache.hit_ratio:.1f}%")
        self.kpi_labels["amat"].configure(text=f"{cache.amat:.2f}")

        last_evt = self.system.last_report.cache_event
        self.lines_tree.delete(*self.lines_tree.get_children())
        for ln in cache.lines:
            tags: tuple[str, ...] = ()
            if last_evt is not None and ln.index == last_evt.line_index:
                tags = ("last_hit",) if last_evt.hit else ("last_miss",)
            elif ln.valid:
                tags = ("valid",)

            self.lines_tree.insert(
                "",
                tk.END,
                values=(
                    ln.index,
                    "Yes" if ln.valid else "No",
                    f"[{ln.address}]" if ln.address is not None else "—",
                    ln.value if ln.valid else "—",
                    ln.last_used if ln.valid else "—",
                    ln.inserted_at if ln.valid else "—",
                ),
                tags=tags,
            )
