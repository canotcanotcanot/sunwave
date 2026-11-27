from __future__ import annotations
import json
import re
import time
import urllib.request

RPC = "https://eth.llamarpc.com"
ETHERSCAN_PAGE = "https://etherscan.io/address/{}"
DEBANK_PAGE = "https://debank.com/profile/{}"
DEBANK_BALANCE = "https://api.debank.com/user/total_balance?addr={}"
DEBANK_TOKENS = "https://api.debank.com/token/cache_balance_list?user_addr={}"
BLOCKSCOUT = "https://eth.blockscout.com/api/v2/addresses/{}"
ENS_API = "https://api.ensideas.com/ens/resolve/{}"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def _get(url, data=None, headers=None, as_json=True):
    h = {"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            body = r.read().decode("utf-8", "ignore")
        return json.loads(body) if as_json else body
    except Exception:
        return None


def resolve_ens(name):
    data = _get(ENS_API.format(name.strip().lower()))
    addr = data.get("address") if isinstance(data, dict) else None
    if addr and addr.startswith("0x"):
        return addr
    return None


def _rpc_balance(address):
    payload = {"jsonrpc": "2.0", "method": "eth_getBalance",
               "params": [address, "latest"], "id": 1}
    res = _get(RPC, data=json.dumps(payload).encode(),
               headers={"Content-Type": "application/json"})
    if res and "result" in res:
        return f"{int(res['result'], 16) / 1e18:.6f} ETH"
    return None


def _etherscan_label(address):
    html = _get(ETHERSCAN_PAGE.format(address), as_json=False)
    if not html:
        return None
    m = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    if not m:
        return None
    head = m.group(1).split("|")[0].strip()
    if not head or head.lower().startswith(("address", "ethereum address", "just a moment")):
        return None
    return head


def _debank(address):
    hdr = {"Referer": "https://debank.com/", "Origin": "https://debank.com"}
    total = None
    tokens = None

    t = _get(DEBANK_BALANCE.format(address), headers=hdr)
    try:
        usd = t["data"]["total_usd_value"]
        total = f"${float(usd):,.2f}"
    except Exception:
        pass

    tk = _get(DEBANK_TOKENS.format(address), headers=hdr)
    try:
        rows = []
        for it in tk["data"]:
            usd = float(it["amount"]) * float(it.get("price") or 0)
            if usd >= 1:
                rows.append((usd, f"{float(it['amount']):.4f} {it.get('symbol', '?')} (${usd:,.2f})"))
        rows.sort(reverse=True)
        if rows:
            tokens = ", ".join(r[1] for r in rows[:20])
    except Exception:
        pass

    return total, tokens


def _blockscout_tokens(address):
    data = _get(BLOCKSCOUT.format(address) + "/token-balances")
    if not isinstance(data, list):
        return None
    rows = []
    for b in data:
        tok = b.get("token") or {}
        if tok.get("type") != "ERC-20":
            continue
        try:
            val = int(b.get("value", 0)) / 10 ** int(tok.get("decimals") or 18)
        except Exception:
            continue
        if val > 0:
            rows.append(f"{val:.4f} {tok.get('symbol') or '?'}")
    return ", ".join(rows[:20]) if rows else None


def fetch_address(address):
    sources = [
        f"{RPC} (JSON-RPC)",
        ETHERSCAN_PAGE.format(address),
        DEBANK_PAGE.format(address),
        BLOCKSCOUT.format(address),
    ]

    balance = _rpc_balance(address)
    labels = []
    status = "active"

    bs = _get(BLOCKSCOUT.format(address))
    if isinstance(bs, dict) and bs.get("hash"):
        if balance is None and bs.get("coin_balance") is not None:
            balance = f"{int(bs['coin_balance']) / 1e18:.6f} ETH"
        if bs.get("name"):
            labels.append(bs["name"])
        if bs.get("ens_domain_name"):
            labels.append(f"ENS: {bs['ens_domain_name']}")
        if bs.get("is_contract"):
            labels.append("smart contract")
        if bs.get("is_scam"):
            status = "SCAM (blockscout)"
        for tag in bs.get("public_tags") or []:
            if tag.get("display_name"):
                labels.append(tag["display_name"])

    es = _etherscan_label(address)
    if es and es not in labels:
        labels.insert(0, es)

    total, tokens = _debank(address)
    if not tokens:
        tokens = _blockscout_tokens(address)

    if balance is None and not total:
        return {"ok": False, "error": "EVM sources unavailable", "sources": sources}

    if total:
        balance = f"{balance or '—'}  (portfolio {total})"

    return {
        "ok": True,
        "balance": balance,
        "wallet_label": ", ".join(labels) or None,
        "status": status,
        "tokens": tokens or "No tokens",
        "sources": sources,
    }


def funding_tree(address, depth=2):
    data = _get(BLOCKSCOUT.format(address) + "/transactions")
    items = data.get("items") if isinstance(data, dict) else None
    if not items:
        return [("—", "no tx data (blockscout unavailable)")]

    me = address.lower()
    rows = []
    for tx in items[:50]:
        try:
            ts = time.strftime("%d %b %H:%M", time.strptime(tx["timestamp"][:19], "%Y-%m-%dT%H:%M:%S"))
        except Exception:
            ts = "—"
        src = (tx.get("from") or {}).get("hash", "")
        dst = (tx.get("to") or {}).get("hash", "")
        val = int(tx.get("value", 0) or 0) / 1e18
        if src.lower() == me:
            arrow, peer = "→", dst or "contract creation"
        else:
            arrow, peer = "←", src
        failed = " (failed)" if tx.get("status") == "error" else ""
        rows.append((f"{ts} | {arrow} {val:.6f} ETH{failed}", peer or "—"))
    return rows