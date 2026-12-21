"""Main application window coordinating the diagram and 3 simulation tabs."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from core.system import ComputerSystem
from .cache_tab import CacheTab
from .cpu_tab import CPUTab
from .diagram import ArchitectureDiagram
from .interrupts_tab import InterruptsTab
from .theme import COLORS, configure_theme


class OSSimulatorApp(tk.Tk):
    """Top-level Tkinter window for the Computer System Organization Simulator."""

    def __init__(self) -> None:
        super().__init__()
        self.title("OS Organization Simulator — CPU, Interrupts & Cache")
        self.geometry("1260x830")
        self.minsize(1040, 700)
        configure_theme(self)

        self.system = ComputerSystem(cache_capacity=4, cache_policy="LRU", ram_size=64)
        self._build_layout()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.refresh_all()

    def _build_layout(self) -> None:
        # Header
        header = ttk.Frame(self, padding=(12, 8, 12, 4))
        header.pack(fill=tk.X)
        ttk.Label(
            header,
            text="Computer System Organization Simulator",
            style="Title.TLabel",
        ).pack(side=tk.LEFT)
        ttk.Label(
            header,
            text="Chapter 1 • CPU Fetch-Decode-Execute  |  IVT Interrupts & Stack  |  Cache (LRU vs FIFO)",
            style="Sub.TLabel",
        ).pack(side=tk.RIGHT)

        # Live Hardware Architecture Diagram
        diagram_wrap = ttk.Frame(self, padding=(10, 2, 10, 4))
        diagram_wrap.pack(fill=tk.X)
        self.diagram = ArchitectureDiagram(diagram_wrap)
        self.diagram.pack(fill=tk.X)

        # Main 3-Tab Notebook
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=(4, 10))

        self.cpu_tab = CPUTab(self.notebook, self.system, self.refresh_all)
        self.interrupts_tab = InterruptsTab(self.notebook, self.system, self.refresh_all)
        self.cache_tab = CacheTab(self.notebook, self.system, self.refresh_all)

        self.notebook.add(self.cpu_tab, text="  1. CPU & RAM  ")
        self.notebook.add(self.interrupts_tab, text="  2. Interrupts & I/O  ")
        self.notebook.add(self.cache_tab, text="  3. Cache & Hierarchy  ")

    def refresh_all(self) -> None:
        """Synchronize the architecture diagram and all three tabs with system state."""
        self.diagram.redraw(self.system.last_report)
        self.cpu_tab.refresh()
        self.interrupts_tab.refresh()
        self.cache_tab.refresh()

    def _on_close(self) -> None:
        self.cpu_tab.stop_running()
        self.destroy()
