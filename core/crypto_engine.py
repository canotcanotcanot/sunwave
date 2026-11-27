from __future__ import annotations
from modules import crypto_ton, crypto_evm, crypto_btc, sanctions

CHAINS = {"ton": crypto_ton, "evm": crypto_evm, "btc": crypto_btc}
TON_SUFFIXES = (".t.me", ".ton", ".ton.dns")


def _resolve(query, chain):
    q = query.strip()
    low = q.lower()

    if low.endswith(".eth"):
        addr = crypto_evm.resolve_ens(low)
        if not addr:
            raise ValueError(f"ENS name not resolved: {q}")
        return addr, "evm", low

    bare = (chain == "ton" and ":" not in q and "." not in q
            and 3 <= len(q) <= 32 and q.replace("_", "").isalnum())
    if low.endswith(TON_SUFFIXES) or low.startswith("@") or bare:
        addr = crypto_ton.resolve_domain(low)
        if not addr:
            raise ValueError(f"TON domain not resolved: {q}")
        return addr, "ton", low.lstrip("@")

    return q, chain, None


def lookup_domain(name):
    low = name.strip().lower()

    if low.endswith(".eth"):
        addr = crypto_evm.resolve_ens(low)
        if not addr:
            raise ValueError(f"ENS name not resolved: {name}")
        return {"domain": low, "chain": "evm", "wallet": addr, "owner": None,
                "nft": None, "expires": None, "sites": [],
                "sources": [crypto_evm.ENS_API.format(low)]}

    d = crypto_ton.domain_info(low)
    if not (d["wallet"] or d["owner"]):
        raise ValueError(f"domain not found or not linked to a wallet: {name}")
    return d


def analyze(address, chain, depth=2):
    domain = None
    if chain in ("ton", "evm"):
        address, chain, domain = _resolve(address, chain)

    mod = CHAINS.get(chain)
    if not mod:
        raise SystemExit(f"unsupported chain: {chain}")

    if chain == "ton":
        address = crypto_ton.friendly(address)

    base = mod.fetch_address(address)
    funding = mod.funding_tree(address, depth=depth)
    flags = sanctions.check(address, chain)

    if not base.get("ok"):
        flags.append(("!", f"source incomplete: {base.get('error', 'unknown')}"))

    return {
        "address": address,
        "domain": domain,
        "chain": chain,
        "balance": base.get("balance", "—"),
        "wallet_label": base.get("wallet_label"),
        "status": base.get("status"),
        "tokens": base.get("tokens", "—"),
        "nfts": base.get("nfts", "—"),
        "funding": funding,
        "flags": flags,
        "sources": base.get("sources", []),
    }