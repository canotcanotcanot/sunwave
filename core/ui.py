from __future__ import annotations
import os
import sys

ORANGE = "\033[38;5;208m"
AMBER = "\033[38;5;214m"
DIM = "\033[2m"
RESET = "\033[0m"

def enable_ansi() -> None:
    if sys.platform == "win32":
        os.system("")

def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")

def error(msg: str) -> None:
    print(f"  {ORANGE}[!]{RESET} {msg}")