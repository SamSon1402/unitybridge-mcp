"""FastMCP server exposing the normalised store to agents and the desk.

Tools:
    query_orders(venue?, symbol?, side?, status?) -> matching orders + count
    aggregate_latency()                           -> p50 fill latency by venue
    ingest_stats()                                -> totals + normalisation rate

The store is hydrated from the synthetic feed at start-up. INTEGRATION: hydrate
from the live bus and keep it updating in the background.
"""
from __future__ import annotations

import argparse

from fastmcp import FastMCP

from unitybridge.ingest import stream
from unitybridge.normalizer import normalize_batch
from unitybridge.store.order_store import OrderStore

mcp = FastMCP("unitybridge")

_RESULT = normalize_batch(stream(2000))
_STORE = OrderStore()
_STORE.add(_RESULT.orders)


@mcp.tool()
def query_orders(venue: str | None = None, symbol: str | None = None,
                 side: str | None = None, status: str | None = None,
                 limit: int = 20) -> dict:
    """Query normalised orders by any combination of venue/symbol/side/status."""
    rows = _STORE.query(venue=venue, symbol=symbol, side=side, status=status)
    return {
        "count": len(rows),
        "orders": [o.model_dump(mode="json") for o in rows[:limit]],
    }


@mcp.tool()
def aggregate_latency() -> dict:
    """Median fill latency (ms) per venue, normalised across all source formats."""
    return _STORE.latency_p50_by_venue()


@mcp.tool()
def ingest_stats() -> dict:
    """Normalisation health: totals, success rate, status mix, reject rate."""
    return {
        "records": len(_STORE),
        "success_rate": round(_RESULT.success_rate, 4),
        "errors": len(_RESULT.errors),
        "status_counts": _STORE.status_counts(),
        "reject_rate_pct": _STORE.reject_rate(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--transport", default="stdio", choices=["stdio", "sse"])
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    mcp.run(transport="sse", port=args.port) if args.transport == "sse" else mcp.run()


if __name__ == "__main__":
    main()
