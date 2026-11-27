from __future__ import annotations
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
load_dotenv(BASE_DIR / ".env")

from core.ui import enable_ansi

def main() -> None:
    enable_ansi()
    if len(sys.argv) > 1 and sys.argv[1].lower() in {"check", "scan", "addr"}:
        from cli import run_cli
        run_cli(sys.argv[2:])
        return
    from tui import run_tui
    run_tui()

if __name__ == "__main__":
    main()