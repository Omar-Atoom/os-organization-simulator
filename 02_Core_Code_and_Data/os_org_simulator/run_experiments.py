"""Run deterministic OS simulator benchmarks, export CSV/JSON, and generate 300 DPI charts."""

from __future__ import annotations

import csv
import json
import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
CORE_DATA_ROOT = ROOT_DIR.parent
PROJECT_ROOT = CORE_DATA_ROOT.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from core.cache import CacheSimulator
from core.cpu import PRESET_PROGRAMS
from core.interrupts import IVT_ENTRIES
from core.system import ComputerSystem


OUTPUT_DATA_DIR = CORE_DATA_ROOT / "outputs" / "data"
OUTPUT_CHARTS_DIR = CORE_DATA_ROOT / "outputs" / "charts"

CACHE_TIME = 1.0
RAM_TIME = 20.0

# Trace B matches CacheTab.DEFAULT_TRACE
TRACE_B = [10, 11, 12, 13, 10, 11, 14, 10, 11, 15, 10, 11]

# Trace C: 32-access mixed hot working-set [10, 11, 12] + cold streaming addresses [20..30]
TRACE_C = [
    10, 11, 12, 20, 10, 11, 21, 12,
    10, 22, 11, 12, 23, 10, 11, 24,
    12, 10, 25, 11, 12, 26, 10, 11,
    27, 12, 10, 28, 11, 12, 29, 30,
]


def run_unittest_count() -> dict:
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT_DIR / "tests"), top_level_dir=str(ROOT_DIR))
    runner = unittest.TextTestRunner(verbosity=0)
    res = runner.run(suite)
    return {
        "total_tests": res.testsRun,
        "failures": len(res.failures),
        "errors": len(res.errors),
        "passed": res.wasSuccessful(),
    }


def extract_trace_a() -> list[int]:
    sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
    sys_sim.load_preset("Cache Locality Loop (High Hit Ratio)")
    guard = 0
    while not sys_sim.last_report.halted and guard < 300:
        sys_sim.step()
        guard += 1
    return list(sys_sim.memory_trace)


def run_presets_summary() -> list[dict]:
    ram_watch = {
        "Sum 1..5 (CPU Basics)": 20,
        "Cache Locality Loop (High Hit Ratio)": 20,
        "Cache Thrashing Demo (LRU vs FIFO)": 22,
        "Interrupts & Priority Loop": 25,
    }
    rows: list[dict] = []
    for name in PRESET_PROGRAMS:
        sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
        sys_sim.load_preset(name)
        guard = 0
        while not sys_sim.last_report.halted and guard < 300:
            sys_sim.step()
            guard += 1
        addr = ram_watch.get(name, 20)
        rows.append(
            {
                "name": name,
                "cycles": sys_sim.cycle,
                "final_r0": sys_sim.cpu.registers["R0"],
                "ram_addr": addr,
                "ram_value": sys_sim.cpu.ram[addr],
                "mem_accesses": sys_sim.cache.total_accesses,
                "hits": sys_sim.cache.hits,
                "misses": sys_sim.cache.misses,
                "hit_ratio": round(sys_sim.cache.hit_ratio, 2),
                "amat": round(sys_sim.cache.amat, 2),
            }
        )
    return rows


def run_interrupt_scenario() -> list[dict]:
    sys_sim = ComputerSystem(cache_capacity=4, cache_policy="LRU")
    sys_sim.load_preset("Interrupts & Priority Loop")
    timeline: list[dict] = []
    for cyc in range(1, 21):
        rep = sys_sim.step()
        if cyc == 3:
            # Trigger intentionally in reverse priority order (P3, P2, P1)
            sys_sim.trigger_interrupt("Keyboard")
            sys_sim.trigger_interrupt("Disk I/O")
            sys_sim.trigger_interrupt("Timer")
        timeline.append(
            {
                "cycle": rep.cycle,
                "phase": rep.phase,
                "instruction": rep.instruction,
                "interrupt_event": rep.interrupt_event or "",
                "pc": sys_sim.cpu.pc,
                "r0": sys_sim.cpu.registers["R0"],
                "stack_depth": len(sys_sim.interrupts.stack),
                "pending_count": len(sys_sim.interrupts.pending),
                "active_isr": sys_sim.interrupts.active_isr["device"] if sys_sim.interrupts.active_isr else "",
            }
        )
    return timeline


def save_interrupt_csv(filepath: Path, rows: list[dict]) -> None:
    fieldnames = [
        "cycle",
        "phase",
        "instruction",
        "interrupt_event",
        "pc",
        "r0",
        "stack_depth",
        "pending_count",
        "active_isr",
    ]
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.titlesize": 11.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.fontsize": 9.5,
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#F8FAFC",
        }
    )


def plot_hit_ratio_comparison(traces_data: dict) -> Path:
    _apply_style()
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.6), sharey=True)
    panels = [
        ("trace_a", "Trace A: Locality Loop (22 accesses)"),
        ("trace_b", "Trace B: Thrashing Pattern (12 accesses)"),
        ("trace_c", "Trace C: Hot-Set + Streaming (32 accesses)"),
    ]
    lru_color = "#10B981"
    fifo_color = "#F59E0B"

    for ax, (key, title) in zip(axes, panels):
        rows = traces_data[key]["main_caps"]
        caps = [r["capacity"] for r in rows]
        lru_vals = [r["lru_hit_ratio"] for r in rows]
        fifo_vals = [r["fifo_hit_ratio"] for r in rows]
        xs = list(range(len(caps)))
        w = 0.35

        b1 = ax.bar([x - w / 2 for x in xs], lru_vals, width=w, color=lru_color, edgecolor="#065F46", linewidth=0.7, label="LRU")
        b2 = ax.bar([x + w / 2 for x in xs], fifo_vals, width=w, color=fifo_color, edgecolor="#92400E", linewidth=0.7, label="FIFO")
        ax.set_title(title, color="#0F172A", pad=10)
        ax.set_xticks(xs)
        ax.set_xticklabels([f"{c} Lines" for c in caps], color="#1E293B")
        ax.set_ylim(0, 108)
        ax.grid(axis="y", linestyle="--", color="#CBD5E1", alpha=0.8)
        ax.set_axisbelow(True)

        for bar in list(b1) + list(b2):
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 1.8,
                f"{h:.1f}%",
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color="#0F172A",
            )

    axes[0].set_ylabel("Cache Hit Ratio (%)", color="#0F172A", fontweight="bold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", bbox_to_anchor=(0.5, 0.99))
    fig.suptitle("LRU vs FIFO Cache Hit Ratio Across Capacities (2, 4, 8 Lines)", fontsize=13.5, fontweight="bold", color="#1B365D", y=1.04)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    out = OUTPUT_CHARTS_DIR / "01_hit_ratio_lru_vs_fifo.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_amat_comparison(traces_data: dict) -> Path:
    _apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.8), sharey=True)
    panels = [
        ("trace_a", "Trace A: Temporal Locality Loop"),
        ("trace_b", "Trace B: Thrashing Workload (LRU Advantage)"),
    ]
    for ax, (key, title) in zip(axes, panels):
        rows = traces_data[key]["main_caps"]
        caps = [r["capacity"] for r in rows]
        lru_amat = [r["lru_amat"] for r in rows]
        fifo_amat = [r["fifo_amat"] for r in rows]
        xs = list(range(len(caps)))
        w = 0.34

        b1 = ax.bar([x - w / 2 for x in xs], lru_amat, width=w, color="#0284C7", edgecolor="#075985", linewidth=0.7, label="LRU AMAT")
        b2 = ax.bar([x + w / 2 for x in xs], fifo_amat, width=w, color="#F97316", edgecolor="#9A3412", linewidth=0.7, label="FIFO AMAT")
        ax.axhline(RAM_TIME, color="#DC2626", linestyle="--", linewidth=1.6, label="No-Cache RAM Baseline (20.0 cycles)")

        ax.set_title(title, color="#0F172A", pad=10)
        ax.set_xticks(xs)
        ax.set_xticklabels([f"{c} Lines" for c in caps], color="#1E293B")
        ax.set_ylim(0, 23.5)
        ax.grid(axis="y", linestyle="--", color="#CBD5E1", alpha=0.8)
        ax.set_axisbelow(True)

        for bar in list(b1) + list(b2):
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.4,
                f"{h:.2f}",
                ha="center",
                va="bottom",
                fontsize=8.2,
                fontweight="bold",
                color="#0F172A",
            )

    axes[0].set_ylabel("AMAT (Cycles, Lower is Better)", color="#0F172A", fontweight="bold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=3, frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", bbox_to_anchor=(0.5, 0.99))
    fig.suptitle("Average Memory Access Time (AMAT = T_cache + MissRate * T_ram)", fontsize=13.5, fontweight="bold", color="#1B365D", y=1.04)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    out = OUTPUT_CHARTS_DIR / "02_amat_comparison.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_capacity_sensitivity(traces_data: dict) -> Path:
    _apply_style()
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.7), sharey=True)
    panels = [
        ("trace_b", "Trace B: Thrashing Pattern (Capacities 1..8)"),
        ("trace_c", "Trace C: Hot-Set + Streaming (Capacities 1..8)"),
    ]
    for ax, (key, title) in zip(axes, panels):
        rows = traces_data[key]["all_caps"]
        caps = [r["capacity"] for r in rows]
        lru_vals = [r["lru_hit_ratio"] for r in rows]
        fifo_vals = [r["fifo_hit_ratio"] for r in rows]

        ax.plot(caps, lru_vals, marker="o", linewidth=2.4, markersize=7, color="#10B981", label="LRU")
        ax.plot(caps, fifo_vals, marker="s", linewidth=2.4, markersize=6.5, linestyle="--", color="#F59E0B", label="FIFO")
        for c, lv, fv in zip(caps, lru_vals, fifo_vals):
            ax.annotate(f"{lv:.1f}%", (c, lv), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8, color="#065F46", fontweight="bold")
            if abs(lv - fv) > 1.5:
                ax.annotate(f"{fv:.1f}%", (c, fv), textcoords="offset points", xytext=(0, -13), ha="center", fontsize=8, color="#92400E", fontweight="bold")

        ax.set_title(title, color="#0F172A", pad=10)
        ax.set_xlabel("Cache Capacity (Lines)", color="#0F172A")
        ax.set_xticks(caps)
        ax.set_ylim(-5, 95)
        ax.grid(True, linestyle="--", color="#CBD5E1", alpha=0.8)
        ax.set_axisbelow(True)

    axes[0].set_ylabel("Hit Ratio (%)", color="#0F172A", fontweight="bold")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1", bbox_to_anchor=(0.5, 0.99))
    fig.suptitle("Cache Capacity Scaling Sensitivity: LRU vs FIFO", fontsize=13.5, fontweight="bold", color="#1B365D", y=1.04)
    fig.tight_layout(rect=[0, 0, 1, 0.92])
    out = OUTPUT_CHARTS_DIR / "03_capacity_sensitivity.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_interrupt_timeline(timeline: list[dict]) -> Path:
    _apply_style()
    fig, ax = plt.subplots(figsize=(13.0, 4.6))

    lane_map = {
        "CPU Main": 3,
        "Timer (P1)": 2,
        "Disk I/O (P2)": 1,
        "Keyboard (P3)": 0,
    }
    colors = {
        "EXECUTE": "#0284C7",
        "INTERRUPT": "#DC2626",
        "IRET": "#10B981",
    }

    current_owner = "CPU Main"
    for row in timeline:
        cyc = row["cycle"]
        phase = row["phase"]
        evt = row["interrupt_event"]
        if phase == "INTERRUPT":
            if "Timer" in evt:
                current_owner = "Timer (P1)"
            elif "Disk" in evt:
                current_owner = "Disk I/O (P2)"
            elif "Keyboard" in evt:
                current_owner = "Keyboard (P3)"
            y = lane_map[current_owner]
            label_txt = "IRQ\nPush"
        elif phase == "IRET":
            y = lane_map[current_owner]
            label_txt = "IRET\nPop"
            current_owner = "CPU Main"
        else:
            y = lane_map["CPU Main"]
            label_txt = f"PC={row['pc']}"

        ax.barh(y, 0.84, left=cyc - 0.42, height=0.56, color=colors.get(phase, "#64748B"), edgecolor="#0F172A", linewidth=0.7)
        ax.text(cyc, y, label_txt, ha="center", va="center", color="#FFFFFF", fontsize=7.2, fontweight="bold")

    ax.axvline(3.5, color="#7C3AED", linestyle=":", linewidth=1.8)
    ax.text(
        3.62,
        3.92,
        "Cycle 3: Simultaneous IRQs raised in reverse order (Keyboard P3, Disk P2, Timer P1)",
        fontsize=8.3,
        color="#5B21B6",
        fontweight="bold",
        va="top",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#F5F3FF", edgecolor="#C4B5FD"),
    )

    ax.set_yticks([0, 1, 2, 3])
    ax.set_yticklabels(["Keyboard ISR (Priority 3)", "Disk I/O ISR (Priority 2)", "Timer ISR (Priority 1)", "Main CPU Program"], fontweight="bold", color="#0F172A")
    ax.set_xticks(range(1, 21))
    ax.set_xlim(0.3, 20.7)
    ax.set_ylim(-0.6, 4.1)
    ax.set_xlabel("System Execution Cycle", fontweight="bold", color="#0F172A")
    ax.set_title("Interrupt Priority Servicing & Stack Context Switch Timeline (Cycles 1..20)", fontsize=13, fontweight="bold", color="#1B365D", pad=12)
    ax.grid(axis="x", linestyle="--", color="#CBD5E1", alpha=0.8)
    ax.set_axisbelow(True)

    patches = [
        mpatches.Patch(color=colors["EXECUTE"], label="CPU Fetch-Decode-Execute"),
        mpatches.Patch(color=colors["INTERRUPT"], label="INTERRUPT (Save Context to Stack)"),
        mpatches.Patch(color=colors["IRET"], label="IRET (Restore Context from Stack)"),
    ]
    ax.legend(handles=patches, loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#CBD5E1")

    fig.tight_layout()
    out = OUTPUT_CHARTS_DIR / "04_interrupt_priority_timeline.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def main() -> None:
    OUTPUT_DATA_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    trace_a = extract_trace_a()
    traces = {
        "trace_a": {
            "name": "Temporal Locality Loop",
            "trace": trace_a,
            "main_caps": CacheSimulator.compare_policies(trace_a, capacities=(2, 4, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME),
            "all_caps": CacheSimulator.compare_policies(trace_a, capacities=(1, 2, 3, 4, 6, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME),
        },
        "trace_b": {
            "name": "Thrashing Pattern (LRU vs FIFO)",
            "trace": TRACE_B,
            "main_caps": CacheSimulator.compare_policies(TRACE_B, capacities=(2, 4, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME),
            "all_caps": CacheSimulator.compare_policies(TRACE_B, capacities=(1, 2, 3, 4, 6, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME),
        },
        "trace_c": {
            "name": "Mixed Hot-Set + Streaming",
            "trace": TRACE_C,
            "main_caps": CacheSimulator.compare_policies(TRACE_C, capacities=(2, 4, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME),
            "all_caps": CacheSimulator.compare_policies(TRACE_C, capacities=(1, 2, 3, 4, 6, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME),
        },
    }

    CacheSimulator.export_comparison_csv(str(OUTPUT_DATA_DIR / "trace_a_locality.csv"), trace_a, capacities=(2, 4, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME)
    CacheSimulator.export_comparison_csv(str(OUTPUT_DATA_DIR / "trace_b_thrashing.csv"), TRACE_B, capacities=(1, 2, 3, 4, 6, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME)
    CacheSimulator.export_comparison_csv(str(OUTPUT_DATA_DIR / "trace_c_mixed.csv"), TRACE_C, capacities=(1, 2, 3, 4, 6, 8), cache_time=CACHE_TIME, ram_time=RAM_TIME)

    interrupt_timeline = run_interrupt_scenario()
    save_interrupt_csv(OUTPUT_DATA_DIR / "interrupt_timeline.csv", interrupt_timeline)

    presets_summary = run_presets_summary()
    unittest_summary = run_unittest_count()

    c1 = plot_hit_ratio_comparison(traces)
    c2 = plot_amat_comparison(traces)
    c3 = plot_capacity_sensitivity(traces)
    c4 = plot_interrupt_timeline(interrupt_timeline)

    summary = {
        "cache_time": CACHE_TIME,
        "ram_time": RAM_TIME,
        "ivt_entries": list(IVT_ENTRIES),
        "presets": presets_summary,
        "traces": traces,
        "interrupt_timeline": interrupt_timeline,
        "unittest": unittest_summary,
        "charts": [str(c1), str(c2), str(c3), str(c4)],
    }
    summary_path = OUTPUT_DATA_DIR / "benchmark_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

    print("Benchmark summary saved:", summary_path)
    print("Unittest summary:", unittest_summary)
    for k, td in traces.items():
        print(f"--- {k} (len={len(td['trace'])}) ---")
        for row in td["main_caps"]:
            print(row)


if __name__ == "__main__":
    main()
