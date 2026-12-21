"""Launch the live Tkinter GUI and capture clean high-DPI screenshots via Win32 PrintWindow."""

from __future__ import annotations

import ctypes
import sys
import time
from ctypes import wintypes
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
CORE_DATA_ROOT = ROOT_DIR.parent
PROJECT_ROOT = CORE_DATA_ROOT.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from PIL import Image

from ui import cache_tab
from ui.app import OSSimulatorApp


SCREENSHOTS_DIR = CORE_DATA_ROOT / "outputs" / "screenshots"


class _BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


def _set_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def _grab_window(app: OSSimulatorApp, dest: Path) -> None:
    app.update_idletasks()
    app.update()
    time.sleep(0.35)
    app.update()

    hwnd = app.winfo_id()
    root_hwnd = ctypes.windll.user32.GetAncestor(hwnd, 2)  # GA_ROOT = 2
    target_hwnd = root_hwnd if root_hwnd else hwnd

    rect = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(target_hwnd, ctypes.byref(rect))
    w = max(1, rect.right - rect.left)
    h = max(1, rect.bottom - rect.top)

    hwnd_dc = ctypes.windll.user32.GetWindowDC(target_hwnd)
    mem_dc = ctypes.windll.gdi32.CreateCompatibleDC(hwnd_dc)
    bmp = ctypes.windll.gdi32.CreateCompatibleBitmap(hwnd_dc, w, h)
    ctypes.windll.gdi32.SelectObject(mem_dc, bmp)

    # PW_RENDERFULLCONTENT = 2 captures Tkinter + TkAgg Canvas cleanly even offscreen
    ctypes.windll.user32.PrintWindow(target_hwnd, mem_dc, 2)

    bmi = _BITMAPINFOHEADER()
    bmi.biSize = ctypes.sizeof(_BITMAPINFOHEADER)
    bmi.biWidth = w
    bmi.biHeight = -h
    bmi.biPlanes = 1
    bmi.biBitCount = 32
    bmi.biCompression = 0

    buf = ctypes.create_string_buffer(w * h * 4)
    ctypes.windll.gdi32.GetDIBits(mem_dc, bmp, 0, h, buf, ctypes.byref(bmi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    img.save(dest)

    ctypes.windll.gdi32.DeleteObject(bmp)
    ctypes.windll.gdi32.DeleteDC(mem_dc)
    ctypes.windll.user32.ReleaseDC(target_hwnd, hwnd_dc)
    print(f"Captured {dest.name}: {img.size[0]}x{img.size[1]}")


def main() -> None:
    assert cache_tab.HAS_MATPLOTLIB, "Matplotlib must be installed for GUI screenshots!"
    SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    _set_dpi_awareness()

    app = OSSimulatorApp()
    app.geometry("1260x830+40+30")
    app.update()

    # 1. CPU & RAM Tab — Locality Loop mid-execution
    app.notebook.select(app.cpu_tab)
    app.cpu_tab.preset_var.set("Cache Locality Loop (High Hit Ratio)")
    app.cpu_tab._on_select_preset()
    for _ in range(12):
        app.system.step()
    app.refresh_all()
    _grab_window(app, SCREENSHOTS_DIR / "01_gui_cpu_ram.png")

    # 2. Interrupts & I/O Tab — Simultaneous IRQs sorted by priority + active Timer ISR on Stack
    app.notebook.select(app.interrupts_tab)
    app.cpu_tab.preset_var.set("Interrupts & Priority Loop")
    app.cpu_tab._on_select_preset()
    for _ in range(3):
        app.system.step()
    app.system.trigger_interrupt("Keyboard")
    app.system.trigger_interrupt("Disk I/O")
    app.system.trigger_interrupt("Timer")
    app.system.step()  # Accept Timer (P1) and save CPU context on Stack
    app.refresh_all()
    _grab_window(app, SCREENSHOTS_DIR / "02_gui_interrupts.png")

    # 3. Cache & Hierarchy Tab — Thrashing Demo run + Matplotlib LRU vs FIFO chart
    app.notebook.select(app.cache_tab)
    app.cpu_tab.preset_var.set("Cache Thrashing Demo (LRU vs FIFO)")
    app.cpu_tab._on_select_preset()
    app.system.cache.configure(capacity=4, policy="LRU")
    guard = 0
    while not app.system.last_report.halted and guard < 100:
        app.system.step()
        guard += 1
    app.cache_tab.trace_var.set(cache_tab.DEFAULT_TRACE)
    app.cache_tab._on_compare()
    app.refresh_all()
    _grab_window(app, SCREENSHOTS_DIR / "03_gui_cache_matplotlib.png")

    app.destroy()


if __name__ == "__main__":
    main()
