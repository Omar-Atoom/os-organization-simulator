"""Entrypoint for the Computer System Organization Simulator."""

from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from ui.app import OSSimulatorApp


def main() -> None:
    app = OSSimulatorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
