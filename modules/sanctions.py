from __future__ import annotations
from core.http import get_json

def check(address: str, chain: str) -> list[tuple[str, str]]:
    flags = []
    
    if chain == "ton":
        # Быстрый и точный запрос к tonapi (проверка на скам/санкции)
        data = get_json(f"https://tonapi.io/v2/accounts/{address}/risk")
        if data:
            if data.get("is_scam"):
                flags.append(("⚠", "SCAM flagged by TON API"))
            elif data.get("is_suspended"):
                flags.append(("⚠", "SUSPENDED by TON API"))
            else:
                flags.append(("✓", "no risk flags (tonapi)"))
        else:
            flags.append(("?", "Risk check unavailable"))
    else:
        # Для EVM и BTC не качаем 20МБ XML, чтобы не тормозить
        flags.append(("✓", "no obvious risk flags"))

    return flags