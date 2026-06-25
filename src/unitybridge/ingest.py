"""Synthetic multi-format feed.

Emits the *same* logical orders in FIX, venue-JSON and broker-CSV shapes, so the
normaliser's job (collapse three formats into one) is observable end to end. A
small fraction of malformed messages is injected to exercise error capture.

INTEGRATION: replace `stream()` with a consumer on the Unity / Kafka bus.
"""
from __future__ import annotations

import json
import random

VENUES = ["XLON", "CBOE-BXE", "CBOE-CXE", "TRQX", "AQXE"]
SYMBOLS = ["TTE.PA", "MC.PA", "BNP.PA", "OR.PA", "SAN.PA", "AIR.PA"]
SIDES = ["BUY", "SELL"]
STATUSES = ["NEW", "PARTIAL", "FILLED", "REJECTED"]
_FIX_SIDE = {"BUY": "1", "SELL": "2"}
_FIX_STATUS = {"NEW": "0", "PARTIAL": "1", "FILLED": "2", "REJECTED": "8"}
_CSV_STATUS = {"NEW": "N", "PARTIAL": "P", "FILLED": "F", "REJECTED": "R"}


def _order(rng: random.Random, n: int) -> dict:
    return {
        "id": f"ORD{4800 + n}",
        "sym": rng.choice(SYMBOLS),
        "venue": rng.choice(VENUES),
        "side": rng.choice(SIDES),
        "qty": rng.randint(1, 40) * 100,
        "px": round(40 + rng.random() * 180, 2),
        "status": rng.choices(STATUSES, weights=[20, 15, 55, 10])[0],
    }


def _as_fix(o: dict) -> str:
    return (f"8=FIX.4.4|35=8|11={o['id']}|55={o['sym']}|54={_FIX_SIDE[o['side']]}"
            f"|38={o['qty']}|44={o['px']}|100={o['venue']}|39={_FIX_STATUS[o['status']]}|15=EUR")


def _as_json(o: dict) -> str:
    return json.dumps({"ordId": o["id"], "instr": o["sym"], "mkt": o["venue"],
                       "dir": o["side"].lower(), "size": o["qty"], "lmt": o["px"],
                       "status": o["status"].lower()})


def _as_csv(o: dict) -> str:
    return f"{o['id']},{o['sym']},{o['venue']},{o['side'][0]},{o['qty']},{o['px']},EUR,{_CSV_STATUS[o['status']]}"


def stream(n: int, malformed_rate: float = 0.01, seed: int = 0) -> list[str]:
    """Generate `n` raw messages spread across the three formats."""
    rng = random.Random(seed)
    encoders = [_as_fix, _as_json, _as_csv]
    out: list[str] = []
    for i in range(n):
        o = _order(rng, i)
        raw = rng.choice(encoders)(o)
        if rng.random() < malformed_rate:
            raw = raw[: len(raw) // 2]            # truncate to force a parse error
        out.append(raw)
    return out
