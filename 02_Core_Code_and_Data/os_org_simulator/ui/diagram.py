"""Live interactive hardware architecture diagram (CPU <-> Cache <-> RAM + I/O)."""

from __future__ import annotations

import tkinter as tk

from core.system import StepReport
from .theme import COLORS


class ArchitectureDiagram(tk.Frame):
    """Canvas widget visualizing real-time data and interrupt paths."""

    def __init__(self, parent: tk.Widget) -> None:
        super().__init__(parent, bg=COLORS["bg_card"], highlightbackground=COLORS["border"], highlightthickness=1)
        self.canvas = tk.Canvas(self, height=108, bg=COLORS["bg_panel"], highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        self._last_report: StepReport | None = None
        self.canvas.bind("<Configure>", lambda _e: self.redraw(self._last_report))

    def redraw(self, report: StepReport | None = None) -> None:
        self._last_report = report
        c = self.canvas
        c.delete("all")

        w = max(c.winfo_width(), 820)
        h = max(c.winfo_height(), 108)
        paths = report.active_paths if report else set()

        box_w = min(210, max(150, (w - 180) // 4))
        gap = max(32, (w - 4 * box_w - 40) // 3)
        x0 = max(20, (w - (4 * box_w + 3 * gap)) // 2)
        y1, y2 = 16, h - 18
        cy = (y1 + y2) // 2

        boxes = [
            ("io", "I/O Devices", "Timer • Disk • Keyboard", x0),
            ("cpu", "CPU & Registers", "Fetch-Decode-Execute", x0 + box_w + gap),
            ("cache", "Cache Memory", "LRU / FIFO Lookup", x0 + 2 * (box_w + gap)),
            ("ram", "Main Memory (RAM)", "64 Addressable Words", x0 + 3 * (box_w + gap)),
        ]

        # Determine bus colors & labels
        io_color = COLORS["border"]
        io_label = "IRQ Bus"
        if "io_irq" in paths:
            io_color = COLORS["rose"]
            io_label = "IRQ -> Save Stack"
        elif "io_iret" in paths:
            io_color = COLORS["purple"]
            io_label = "IRET <- Stack"

        cache_bus_color = COLORS["border"]
        cache_bus_label = "Addr / Data"
        if "cache_hit" in paths:
            cache_bus_color = COLORS["emerald"]
            cache_bus_label = "CACHE HIT"
        elif "cache_miss" in paths:
            cache_bus_color = COLORS["amber"]
            cache_bus_label = "CACHE MISS"

        ram_bus_color = COLORS["amber"] if "ram" in paths else COLORS["border"]
        ram_bus_label = "Fetch from RAM" if "ram" in paths else "System Bus"

        # Draw connectors
        self._draw_bus(boxes[0][3] + box_w, cy, boxes[1][3], cy, io_color, io_label, active=(io_color != COLORS["border"]))
        self._draw_bus(
            boxes[1][3] + box_w,
            cy,
            boxes[2][3],
            cy,
            cache_bus_color,
            cache_bus_label,
            active=(cache_bus_color != COLORS["border"]),
        )
        self._draw_bus(
            boxes[2][3] + box_w,
            cy,
            boxes[3][3],
            cy,
            ram_bus_color,
            ram_bus_label,
            active=("ram" in paths),
        )

        # Draw hardware component boxes
        for key, title, sub, bx in boxes:
            outline = COLORS["border"]
            fill = COLORS["bg_card"]
            width = 1.5
            if key == "io" and ("io_irq" in paths or "io_iret" in paths):
                outline = COLORS["rose"] if "io_irq" in paths else COLORS["purple"]
                width = 2.5
            elif key == "cpu" and "cpu" in paths:
                outline = COLORS["cyan"]
                width = 2.5
            elif key == "cache" and ("cache_hit" in paths or "cache_miss" in paths):
                outline = COLORS["emerald"] if "cache_hit" in paths else COLORS["amber"]
                width = 2.5
            elif key == "ram" and "ram" in paths:
                outline = COLORS["amber"]
                width = 2.5

            c.create_rectangle(bx, y1, bx + box_w, y2, fill=fill, outline=outline, width=width)
            c.create_text(
                bx + box_w // 2,
                y1 + 22,
                text=title,
                fill=COLORS["text"],
                font=("Segoe UI", 10, "bold"),
            )
            c.create_text(
                bx + box_w // 2,
                y1 + 46,
                text=sub,
                fill=COLORS["muted"],
                font=("Segoe UI", 8),
            )

    def _draw_bus(self, x1: int, y1: int, x2: int, y2: int, color: str, label: str, active: bool) -> None:
        c = self.canvas
        w = 3 if active else 1.5
        c.create_line(x1 + 3, y1, x2 - 3, y2, fill=color, width=w, arrow=tk.BOTH)
        c.create_text(
            (x1 + x2) // 2,
            y1 - 14,
            text=label,
            fill=color if active else COLORS["muted"],
            font=("Segoe UI", 8, "bold" if active else "normal"),
        )
