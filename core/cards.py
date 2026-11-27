from __future__ import annotations
import textwrap
from core.ui import ORANGE, AMBER, RESET


def print_card(title, rows):
    print(f"  {ORANGE}{title}{RESET}")
    if not rows:
        print(f"    {AMBER}— empty —{RESET}")
        return

    for k, v in rows:
        v = str(v)
        if k.lower() in ("items", "assets", "nfts", "tokens") and "," in v:
            print(f"    {AMBER}{k}{RESET}")
            for item in v.split(","):
                print(f"      - {item.strip()}")
        elif len(v) > 70:
            print(f"    {AMBER}{k}{RESET}")
            text = textwrap.fill(v, width=100, subsequent_indent="      ",
                                 break_long_words=False, break_on_hyphens=False)
            print(f"      {text}")
        else:
            print(f"    {AMBER}{k:<16}{RESET} {v}")