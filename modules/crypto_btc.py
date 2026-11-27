from __future__ import annotations
from core.http import get_json

MEMPOOL = "https://mempool.space/api"
BLOCKCHAIN_INFO = "https://blockchain.info"

def fetch_address(address: str) -> dict:
    sources = [f"{MEMPOOL}/address/{address}"]
    data = get_json(f"{MEMPOOL}/address/{address}")
    
    if data:
        funded = data.get("chain_stats", {}).get("funded_txo_sum", 0)
        spent = data.get("chain_stats", {}).get("spent_txo_sum", 0)
        bal_btc = (funded - spent) / 1e8
        return {
            "ok": True,
            "balance": f"{bal_btc:.8f} BTC",
            "wallet_label": None,
            "status": "active",
            "sources": sources,
        }
        
    b_data = get_json(f"{BLOCKCHAIN_INFO}/rawaddr/{address}?limit=0")
    if b_data and not b_data.get("error"):
        sources.append(f"{BLOCKCHAIN_INFO}/rawaddr/{address}")
        bal_btc = b_data.get("final_balance", 0) / 1e8
        return {
            "ok": True,
            "balance": f"{bal_btc:.8f} BTC",
            "wallet_label": None,
            "status": "active",
            "sources": sources,
        }
        
    return {"ok": False, "error": "BTC APIs unavailable", "sources": sources}

def funding_tree(address: str, depth: int = 2) -> list[tuple[str, str]]:
    data = get_json(f"{MEMPOOL}/address/{address}/txs")
    if not data:
        return []
    
    rows = []
    for tx in data[:15]:
        for vin in tx.get("vin", []):
            prevout = vin.get("prevout")
            if prevout and prevout.get("scriptpubkey_address"):
                val = prevout.get("value", 0) / 1e8
                src = prevout["scriptpubkey_address"]
                rows.append((f"← {src}", f"{val:.8f} BTC"))
                break
    return rows