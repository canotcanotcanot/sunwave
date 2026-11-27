from __future__ import annotations
import textwrap
from core.ui import ORANGE, AMBER, RESET

def print_card(title: str, rows: list[tuple[str, str]]) -> None:
    print(f"  {ORANGE}{title}{RESET}")
    if not rows:
        print(f"    {AMBER}— empty —{RESET}")
        return
        
    for k, v in rows:
        v_str = str(v)
        
        if k.lower() in ("items", "assets", "nfts", "tokens") and "," in v_str:
            print(f"    {AMBER}{k}{RESET}")
            items = [item.strip() for item in v_str.split(",")]
            for item in items:
                print(f"      - {item}")
        elif len(v_str) > 60:
            print(f"    {AMBER}{k}{RESET}")
            wrapped = textwrap.fill(v_str, width=80, subsequent_indent="      ")
            print(f"      {wrapped}")
        else:
            print(f"    {AMBER}{k:<16}{RESET} {v_str}")