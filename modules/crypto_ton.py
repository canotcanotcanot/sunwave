from __future__ import annotations
import base64
import binascii
import time
from concurrent.futures import ThreadPoolExecutor
from core.http import get_json

TONAPI = "https://tonapi.io/v2"

ACTION_NAMES = {
    "TonTransfer": "Transfer",
    "JettonTransfer": "Token Transfer",
    "NftItemTransfer": "NFT Transfer",
    "SmartContractExec": "Contract Call",
    "JettonSwap": "Swap",
    "NftPurchase": "NFT Purchase",
    "ContractDeploy": "Deploy",
}


def friendly(raw, bounceable=False):
    if not raw or ":" not in raw:
        return raw
    wc, h = raw.split(":", 1)
    try:
        body = bytes([0x11 if bounceable else 0x51, int(wc) & 0xFF]) + bytes.fromhex(h)
    except ValueError:
        return raw
    crc = binascii.crc_hqx(body, 0).to_bytes(2, "big")
    return base64.urlsafe_b64encode(body + crc).decode()


def _addr(obj, bounceable=None):
    if not obj:
        return None
    raw = obj.get("address")
    if bounceable is None:
        bounceable = not obj.get("is_wallet", True)
    return friendly(raw, bounceable)


def domain_info(name):
    name = name.strip().lower().lstrip("@")
    if "." not in name:
        name += ".t.me"

    info = get_json(f"{TONAPI}/dns/{name}") or {}
    res = get_json(f"{TONAPI}/dns/{name}/resolve") or {}
    item = info.get("item") or {}
    exp = info.get("expiring_at")

    return {
        "domain": name,
        "chain": "ton",
        "wallet": _addr(res.get("wallet")),
        "owner": _addr(item.get("owner")),
        "nft": friendly(item.get("address"), True),
        "expires": time.strftime("%Y-%m-%d", time.gmtime(exp)) if exp else None,
        "sites": res.get("sites") or [],
        "sources": [f"{TONAPI}/dns/{name}", f"{TONAPI}/dns/{name}/resolve"],
    }


def resolve_domain(name):
    d = domain_info(name)
    return d["wallet"] or d["owner"]


def fetch_address(address):
    sources = []
    wallet_label = None
    status = "unknown"
    balance = "—"
    tokens = []
    nfts = []

    acc = get_json(f"{TONAPI}/accounts/{address}")
    if acc and not acc.get("error"):
        sources.append(f"{TONAPI}/accounts/{address}")
        balance = f"{int(acc.get('balance', 0)) / 1e9:.4f} TON"
        status = acc.get("status", "unknown")
        if acc.get("interfaces"):
            wallet_label = ", ".join(acc["interfaces"])
        if acc.get("name"):
            wallet_label = f"{wallet_label} ({acc['name']})" if wallet_label else acc["name"]

    urls = {
        "jettons": f"{TONAPI}/accounts/{address}/jettons",
        "nfts": f"{TONAPI}/accounts/{address}/nfts?limit=1000",
        "dns": f"{TONAPI}/accounts/{address}/dns/items",
    }

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(pool.map(lambda kv: (kv[0], get_json(kv[1])), urls.items()))

    jettons = results.get("jettons")
    if jettons and "balances" in jettons:
        sources.append(urls["jettons"])
        for b in jettons["balances"]:
            jetton = b.get("jetton", {})
            sym = jetton.get("symbol", "UNKNOWN")
            dec = jetton.get("decimals", 9)
            raw = int(b.get("balance", 0))
            if raw > 0:
                val = raw / 10 ** dec
                tokens.append(f"{val:.0f} {sym}" if val > 1000000 else f"{val:.4f} {sym}")

    nft_data = results.get("nfts")
    if nft_data and "nft_items" in nft_data:
        sources.append(urls["nfts"])
        for n in nft_data["nft_items"]:
            nfts.append(n.get("metadata", {}).get("name", "Unnamed NFT"))

    dns = results.get("dns")
    if dns and "items" in dns:
        sources.append(urls["dns"])
        for item in dns["items"]:
            name = item.get("name") or item.get("metadata", {}).get("name")
            if name:
                nfts.insert(0, f"Domain: {name}")

    return {
        "ok": True,
        "balance": balance,
        "wallet_label": wallet_label,
        "status": status,
        "tokens": ", ".join(tokens) if tokens else "No tokens",
        "nfts": ", ".join(nfts) if nfts else "No NFTs",
        "sources": sources,
    }


def funding_tree(address, depth=2):
    data = get_json(f"{TONAPI}/accounts/{address}/events?limit=50")
    if not data or "events" not in data:
        return []

    rows = []
    for event in data["events"]:
        ts = time.strftime("%d %b %H:%M", time.gmtime(event.get("timestamp", 0)))

        for action in event.get("actions", []):
            kind = action.get("type", "Unknown")
            title = ACTION_NAMES.get(kind, kind)
            amount = ""
            peer = None

            if kind == "TonTransfer":
                t = action["TonTransfer"]
                amount = f"{int(t.get('amount', 0)) / 1e9:.4f} TON"
                peer = _addr(t.get("recipient") or t.get("sender"))
            elif kind == "JettonTransfer":
                j = action["JettonTransfer"]
                jetton = j.get("jetton", {})
                dec = jetton.get("decimals", 9)
                amount = f"{int(j.get('amount', 0)) / 10 ** dec:.4f} {jetton.get('symbol', 'TOKEN')}"
                peer = _addr(j.get("recipient") or j.get("sender"))
            elif kind == "NftItemTransfer":
                amount = "NFT"

            rows.append((f"{ts} | [{title}] {amount}".rstrip(), peer or "—"))

    return rows