"""Extract Jerash University official logo and generate 300 DPI architecture/class diagrams."""

from __future__ import annotations

import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

SIM_ROOT = Path(__file__).resolve().parent.parent
CORE_DATA_ROOT = SIM_ROOT.parent
PROJECT_ROOT = CORE_DATA_ROOT.parent
ASSETS_DIR = CORE_DATA_ROOT / "outputs" / "assets"
CHARTS_DIR = CORE_DATA_ROOT / "outputs" / "charts"
TEMPLATE_DOCX = PROJECT_ROOT / "03_Course_Templates_Archive" / "النماذج_الرسمية_الأصلية" / "Course-Project-Report-Template.docx"


def extract_jerash_logo() -> Path:
    """Extract embedded Jerash University crest from Course-Project-Report-Template.docx."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    out = ASSETS_DIR / "jerash_logo.png"
    with zipfile.ZipFile(TEMPLATE_DOCX, "r") as zf:
        data = zf.read("word/media/image1.png")
    out.write_bytes(data)
    print("Extracted:", out)
    return out


def _draw_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fc: str,
    ec: str,
    lw: float = 1.8,
    radius: float = 0.025,
) -> None:
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.0,rounding_size={radius}",
        facecolor=fc,
        edgecolor=ec,
        linewidth=lw,
    )
    ax.add_patch(patch)


def _draw_arrow(ax, x1: float, y1: float, x2: float, y2: float, color: str = "#0B6623") -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="<->", color=color, lw=2.0, shrinkA=2, shrinkB=2),
    )


def plot_system_architecture_jerash() -> Path:
    """Generate Figure 3.1: Layered System Architecture & Hardware Bus Flow (Jerash theme)."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    # Title
    ax.text(
        0.5,
        0.96,
        "Layered System Architecture & Hardware Bus Flow — OS Organization Simulator",
        ha="center",
        va="center",
        fontsize=13.5,
        fontweight="bold",
        color="#0B6623",
        fontfamily="DejaVu Sans",
    )

    # Layer 1: Presentation Layer (Amber/Gold Accent matching Sample Fig 3.1)
    _draw_box(ax, 0.04, 0.72, 0.92, 0.18, fc="#FEF9E7", ec="#8A6D1B", lw=2.0)
    ax.text(
        0.5,
        0.845,
        "Presentation & Visualization Layer (Python Tkinter + Matplotlib)",
        ha="center",
        va="center",
        fontsize=11.5,
        fontweight="bold",
        color="#78350F",
    )
    ax.text(
        0.5,
        0.775,
        "Live Architecture Diagram (diagram.py)  |  Tab 1: CPU & RAM (cpu_tab.py)\nTab 2: Interrupts & I/O (interrupts_tab.py)  |  Tab 3: Cache & Charts (cache_tab.py)",
        ha="center",
        va="center",
        fontsize=8.8,
        color="#1E293B",
        linespacing=1.35,
    )

    _draw_arrow(ax, 0.30, 0.72, 0.30, 0.65, color="#0B6623")
    _draw_arrow(ax, 0.72, 0.72, 0.72, 0.65, color="#0B6623")

    # Layer 2 Left: Integration & Control Layer (Forest Green)
    _draw_box(ax, 0.04, 0.43, 0.56, 0.22, fc="#EDF7F0", ec="#0B6623", lw=2.0)
    ax.text(
        0.32,
        0.595,
        "System Integration & Control Layer (core/system.py)",
        ha="center",
        va="center",
        fontsize=11.0,
        fontweight="bold",
        color="#0B6623",
    )
    ax.text(
        0.32,
        0.51,
        "ComputerSystem.step() Cycle Arbiter  •  Dual-Mode mode_bit (USER=1 / KERNEL=0)\n"
        "Interrupts Enabled Critical-Section Mask (Ch. 6)  •  Memory Callbacks & StepReport",
        ha="center",
        va="center",
        fontsize=9.0,
        color="#1E293B",
        linespacing=1.45,
    )

    # Layer 2 Right: Reproducible Benchmark & Export Engine (Light Blue)
    _draw_box(ax, 0.63, 0.43, 0.33, 0.22, fc="#EFF6FF", ec="#1D4ED8", lw=2.0)
    ax.text(
        0.795,
        0.595,
        "Analytics & Export Engine",
        ha="center",
        va="center",
        fontsize=11.0,
        fontweight="bold",
        color="#1E40AF",
    )
    ax.text(
        0.795,
        0.51,
        "Trace Benchmarking (LRU vs FIFO)\nAMAT Calculator & 300 DPI Charts\nCSV & benchmark_summary.json",
        ha="center",
        va="center",
        fontsize=9.0,
        color="#1E293B",
        linespacing=1.4,
    )

    _draw_arrow(ax, 0.60, 0.54, 0.63, 0.54, color="#1D4ED8")
    _draw_arrow(ax, 0.18, 0.43, 0.18, 0.34, color="#0B6623")
    _draw_arrow(ax, 0.48, 0.43, 0.48, 0.34, color="#0B6623")
    _draw_arrow(ax, 0.795, 0.43, 0.795, 0.34, color="#1D4ED8")

    # Layer 3: Simulated Hardware Subsystems (3 connected modules on Shared Bus)
    _draw_box(ax, 0.04, 0.08, 0.28, 0.26, fc="#F8FAFC", ec="#334155", lw=1.8)
    ax.text(0.18, 0.285, "Virtual I/O & Interrupts\n(core/interrupts.py)", ha="center", va="center", fontsize=10.0, fontweight="bold", color="#0F172A")
    ax.text(
        0.18,
        0.165,
        "IVT: Timer(P1), Disk(P2), Keyb(P3)\nPriority Pending Queue\nContext Save/Restore Stack (IRET)\nEvent Log & Auto-Timer",
        ha="center",
        va="center",
        fontsize=8.6,
        color="#334155",
        linespacing=1.35,
    )

    _draw_box(ax, 0.35, 0.08, 0.29, 0.26, fc="#F8FAFC", ec="#334155", lw=1.8)
    ax.text(0.495, 0.285, "CPU Core & RAM\n(core/cpu.py)", ha="center", va="center", fontsize=10.0, fontweight="bold", color="#0F172A")
    ax.text(
        0.495,
        0.165,
        "Fetch-Decode-Execute Cycle\nPC, IR, ACC, R0-R3, FLAGS(Z,N,H,M)\n9-Instr Mini ISA & Labels\n64-Word Main Memory (#DATA)",
        ha="center",
        va="center",
        fontsize=8.6,
        color="#334155",
        linespacing=1.35,
    )

    _draw_box(ax, 0.67, 0.08, 0.29, 0.26, fc="#F8FAFC", ec="#334155", lw=1.8)
    ax.text(0.815, 0.285, "Cache Hierarchy\n(core/cache.py)", ha="center", va="center", fontsize=10.0, fontweight="bold", color="#0F172A")
    ax.text(
        0.815,
        0.165,
        "Write-Through Lookup Buffer\nPolicies: LRU vs FIFO\nCapacities: 2 / 4 / 8 / 16 Lines\nT_cache=1 vs T_ram=20 (AMAT)",
        ha="center",
        va="center",
        fontsize=8.6,
        color="#334155",
        linespacing=1.35,
    )

    # Common System Bus Arrows
    _draw_arrow(ax, 0.32, 0.21, 0.35, 0.21, color="#DC2626")
    _draw_arrow(ax, 0.64, 0.21, 0.67, 0.21, color="#0B6623")
    ax.text(0.335, 0.255, "IRQ", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#DC2626")
    ax.text(0.655, 0.255, "Bus", ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0B6623")

    out = CHARTS_DIR / "05_system_architecture_jerash.png"
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)
    return out


def _draw_class_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body_lines: list[str],
    header_color: str = "#0B6623",
) -> None:
    hdr_h = 0.075
    _draw_box(ax, x, y, w, h, fc="#FFFFFF", ec=header_color, lw=1.8, radius=0.01)
    hdr = mpatches.Rectangle((x, y + h - hdr_h), w, hdr_h, facecolor=header_color, edgecolor=header_color)
    ax.add_patch(hdr)
    ax.text(x + w / 2, y + h - hdr_h / 2, title, ha="center", va="center", fontsize=9.8, fontweight="bold", color="#FFFFFF")
    body = "\n".join(body_lines)
    ax.text(
        x + 0.015,
        y + h - hdr_h - 0.02,
        body,
        ha="left",
        va="top",
        fontsize=8.2,
        color="#0F172A",
        fontfamily="DejaVu Sans Mono",
        linespacing=1.35,
    )


def plot_core_class_state_model() -> Path:
    """Generate Figure 3.2: Core Class & Hardware State Model (matching Jerash Sample Fig 3.2)."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11.5, 6.4))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(
        0.5,
        0.96,
        "Core Simulation Object Model — Classes, Hardware State & Relationships",
        ha="center",
        va="center",
        fontsize=13.2,
        fontweight="bold",
        color="#0B6623",
        fontfamily="DejaVu Sans",
    )

    # Top Center: ComputerSystem
    _draw_class_box(
        ax,
        0.34,
        0.60,
        0.32,
        0.30,
        "ComputerSystem (core/system.py)",
        [
            "cycle: int",
            "memory_trace: list[int]",
            "last_report: StepReport",
            "------------------------",
            "+ step() -> StepReport",
            "+ load_preset(name)",
            "+ trigger_interrupt(dev)",
        ],
    )

    # Top Right: StepReport
    _draw_class_box(
        ax,
        0.72,
        0.62,
        0.25,
        0.27,
        "StepReport (dataclass)",
        [
            "cycle: int",
            "phase: EXECUTE|IRQ|IRET",
            "instruction: str",
            "cache_event: CacheResult",
            "active_paths: set[str]",
            "narration: str",
        ],
        header_color="#1D4ED8",
    )

    # Bottom Left: CPU
    _draw_class_box(
        ax,
        0.03,
        0.10,
        0.29,
        0.36,
        "CPU (core/cpu.py)",
        [
            "pc: int, ir: str",
            "registers: ACC, R0..R3",
            "flags: Z, N, HALT, MODE",
            "ram: list[int] (64 words)",
            "instructions: list[Instr]",
            "------------------------",
            "+ step() -> dict",
            "+ snapshot_context()",
            "+ restore_context(ctx)",
        ],
    )

    # Bottom Center: InterruptController
    _draw_class_box(
        ax,
        0.355,
        0.10,
        0.29,
        0.36,
        "InterruptController",
        [
            "ivt: dict[int, dict]",
            "pending: list[InterruptReq]",
            "stack: list[dict]",
            "active_isr: dict | None",
            "interrupts_enabled: bool",
            "------------------------",
            "+ trigger(dev, cycle)",
            "+ accept_next(ctx, cycle)",
            "+ finish_isr(cycle)",
        ],
    )

    # Bottom Right: CacheSimulator
    _draw_class_box(
        ax,
        0.68,
        0.10,
        0.29,
        0.36,
        "CacheSimulator",
        [
            "capacity: int (2,4,8,16)",
            "policy: 'LRU' | 'FIFO'",
            "lines: list[CacheLine]",
            "hits, misses, _tick: int",
            "------------------------",
            "+ access(addr, ram, val)",
            "+ hit_ratio / amat",
            "+ compare_policies(trace)",
            "+ export_comparison_csv()",
        ],
    )

    # Orthogonal Connectors & Cardinalities
    _draw_arrow(ax, 0.66, 0.75, 0.72, 0.75, color="#1D4ED8")
    ax.text(0.69, 0.78, "1:1", fontsize=8.5, fontweight="bold", color="#1D4ED8", ha="center")

    # ComputerSystem -> CPU, Interrupts, Cache
    ax.plot([0.50, 0.50], [0.60, 0.53], color="#8A6D1B", lw=1.8)
    ax.plot([0.175, 0.825], [0.53, 0.53], color="#8A6D1B", lw=1.8)
    for cx, lbl in [(0.175, "1:1"), (0.50, "1:1"), (0.825, "1:1")]:
        ax.annotate("", xy=(cx, 0.46), xytext=(cx, 0.53), arrowprops=dict(arrowstyle="->", color="#8A6D1B", lw=1.8))
        ax.text(cx + 0.02, 0.49, lbl, fontsize=8.5, fontweight="bold", color="#8A6D1B")

    out = CHARTS_DIR / "06_core_class_state_model.png"
    fig.tight_layout()
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Generated:", out)
    return out


def main() -> None:
    extract_jerash_logo()
    plot_system_architecture_jerash()
    plot_core_class_state_model()


if __name__ == "__main__":
    main()
