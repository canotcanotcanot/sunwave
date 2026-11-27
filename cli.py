from __future__ import annotations
import argparse
import json
from core.cards import print_card
from core.crypto_engine import analyze
from core.ui import error


def run_cli(argv):
    p = argparse.ArgumentParser(prog="sunwave check")
    p.add_argument("address")
    p.add_argument("chain", nargs="?", default="ton", choices=["ton", "evm", "btc"])
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)

    try:
        r = analyze(args.address, args.chain)
    except ValueError as e:
        error(str(e))
        return

    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
        return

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

    print()
    print_card("ADDRESS", rows)
    print()
    print_card("FUNDING TREE", r["funding"] or [("—", "no data")])
    print()
    print_card("RISK FLAGS", r["flags"] or [("✓", "no flags")])
    print()
    print_card("SOURCES", [("URL", s) for s in r["sources"]])
    print()