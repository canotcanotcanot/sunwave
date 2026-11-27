from __future__ import annotations
import sys
from prompt_toolkit import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import HSplit, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.styles import Style
from prompt_toolkit.shortcuts import clear

from core.cards import print_card
from core.crypto_engine import analyze, lookup_domain
from core.ui import DIM, RESET, error

LOGO_LINES = [
    r"  ____  _   _ _   _ __        ___    __     __ _____",
    r" / ___|| | | | \ | |\ \      / / \   \ \   / /| ____|",
    r" \___ \| | | |  \| | \ \ /\ / / _ \   \ \ / / |  _|  ",
    r"  ___) | |_| | |\  |  \ V  V / ___ \   \ V /  | |___ ",
    r" |____/ \___/|_| \_|   \_/\_/_/   \_\   \_/   |_____|",
]

STYLE = Style.from_dict({
    "art": "#ff8c00 bold",
    "subtitle": "#555555",
    "divider": "#333333",
    "label": "#444444",
    "cursor": "#ff8c00 bold",
    "item": "#777777",
    "item.sel": "#ffffff bold",
    "hint-key": "#ff8c00",
    "hint": "#444444",
    "tag": "#333333",
})

MENU = [
    ("1. TON Wallet", "Analyze TON address"),
    ("2. EVM Wallet", "Ethereum, BSC, etc."),
    ("3. BTC Wallet", "Bitcoin UTXO"),
    ("4. Sanctions", "Check OFAC SDN"),
    ("5. Domain", "name.t.me, name.ton, name.eth"),
    ("0. Exit", "Quit the tool"),
]

PROMPTS = {
    "ton": "address / name.t.me / @name / name.ton",
    "evm": "address / name.eth",
    "btc": "address",
}


def build_menu(selected, items, title):
    lines = [
        ("class:art", "\n".join(LOGO_LINES) + "\n"),
        ("class:subtitle", "  cryptoanalysis of the wallet  ·  by @viarapp  ·  coding intelligence\n\n"),
        ("class:divider", "─" * 62 + "\n"),
        ("class:label", f"  {title}\n\n"),
    ]

    width = max(len(name) for name, _ in items)
    for i, (name, tag) in enumerate(items):
        if i == selected:
            lines += [("class:cursor", "  › "), ("class:item.sel", name.ljust(width)),
                      ("", "   "), ("class:tag", tag + "\n")]
        else:
            lines += [("", "    "), ("class:item", name.ljust(width)),
                      ("", "   "), ("class:tag", tag + "\n")]

        if name.startswith("0."):
            lines += [("class:divider", "─" * 62 + "\n")]

    lines += [
        ("", "\n"),
        ("class:hint", "  "),
        ("class:hint-key", "↑ ↓"), ("class:hint", " navigate   "),
        ("class:hint-key", "enter"), ("class:hint", " select   "),
        ("class:hint-key", "q"), ("class:hint", " back/quit\n"),
    ]
    return lines


def run_menu(items, title):
    selected = [0]
    chosen = [None]
    kb = KeyBindings()

    @kb.add("up")
    def _(event):
        selected[0] = (selected[0] - 1) % len(items)
        event.app.invalidate()

    @kb.add("down")
    def _(event):
        selected[0] = (selected[0] + 1) % len(items)
        event.app.invalidate()

    @kb.add("enter")
    def _(event):
        chosen[0] = selected[0]
        event.app.exit()

    @kb.add("q")
    @kb.add("c-c")
    def _(event):
        event.app.exit()

    def bind_digit(digit, i):
        @kb.add(digit)
        def _(event):
            chosen[0] = i
            event.app.exit()

    for i, (name, _) in enumerate(items):
        if name[:1].isdigit():
            bind_digit(name[0], i)

    layout = Layout(HSplit([
        Window(
            content=FormattedTextControl(
                lambda: build_menu(selected[0], items, title),
                show_cursor=False,
            ),
            dont_extend_height=True,
        )
    ]))
    Application(layout=layout, key_bindings=kb, style=STYLE,
                full_screen=False, mouse_support=False).run()
    return chosen[0]


def show_results(r, chain):
    clear()
    print("\n")

    rows = []
    if r.get("domain"):
        rows.append(("Domain", r["domain"]))
    rows += [
        ("Address", r["address"]),
        ("Chain", r["chain"]),
        ("Balance", r["balance"]),
        ("Wallet", r.get("wallet_label") or "—"),
        ("Status", r.get("status") or "—"),
    ]
    print_card("ADDRESS", rows)

    if chain in ("ton", "evm"):
        print()
        print_card("TOKENS", [("Assets", r.get("tokens", "—"))])
    if chain == "ton":
        print()
        print_card("NFTS", [("Items", r.get("nfts", "—"))])

    print()
    print_card("ACTIVITY (Last 50)", r["funding"] or [("—", "no data")])
    print()
    print_card("RISK FLAGS", r["flags"] or [("✓", "no flags")])
    print()
    print_card("SOURCES", [("URL", s) for s in r["sources"]])
    print()


def domain_screen():
    clear()
    print("\n")
    name = input("  domain (name.t.me / @name / name.ton / name.eth): ").strip()
    if not name:
        return

    d = lookup_domain(name)
    rows = [
        ("Domain", d["domain"]),
        ("Chain", d["chain"]),
        ("Linked wallet", d["wallet"] or "— (not set)"),
        ("NFT owner", d["owner"] or "—"),
        ("NFT address", d["nft"] or "—"),
        ("Expires", d["expires"] or "—"),
    ]
    if d["sites"]:
        rows.append(("Sites", ", ".join(map(str, d["sites"]))))

    print()
    print_card("DOMAIN", rows)
    print()
    print_card("SOURCES", [("URL", s) for s in d["sources"]])

    target = d["wallet"] or d["owner"]
    answer = input(f"\n  Analyze wallet {target}? [Y/n]: ").strip().lower()
    if answer in ("", "y", "yes", "д", "да"):
        print(f"\n  Analyzing {d['chain'].upper()}...\n")
        show_results(analyze(target, d["chain"]), d["chain"])


def run_tui():
    clear()
    try:
        while True:
            clear()
            idx = run_menu(MENU, "SELECT ACTION")

            if idx is None or idx == 5:
                clear()
                print("\n  Goodbye.\n")
                break

            if idx == 4:
                try:
                    domain_screen()
                except Exception as e:
                    error(str(e))
                input(f"\n{DIM}Press Enter to return to menu...{RESET}")
                continue

            if idx == 3:
                clear()
                print("\n")
                addr = input("  address: ").strip()
                from modules import sanctions
                print()
                print_card("SANCTIONS", sanctions.check(addr, "any"))
                input(f"\n{DIM}Press Enter to return...{RESET}")
                continue

            chain = ["ton", "evm", "btc"][idx]
            clear()
            print(f"\n  Analyzing {chain.upper()}...\n")
            addr = input(f"  {PROMPTS[chain]}: ").strip()
            if not addr:
                continue

            try:
                show_results(analyze(addr, chain), chain)
            except Exception as e:
                error(str(e))

            input(f"\n{DIM}Press Enter to return to menu...{RESET}")
    except KeyboardInterrupt:
        clear()
        print("\n  Goodbye.\n")
        sys.exit(0)


if __name__ == "__main__":
    run_tui()