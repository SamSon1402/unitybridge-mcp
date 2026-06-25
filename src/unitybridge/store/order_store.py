"""In-memory normalised order store with query + aggregates.

Small on purpose: it shows the shape of the queries the MCP tools serve. The
aggregates (p50 latency by venue, reject rate, status counts) are computed from
the records, not hard-coded — swap this for a columnar/warehouse-backed store and
the MCP tools above it don't change.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

from unitybridge.schema import NormalizedOrder, Status


class OrderStore:
    def __init__(self) -> None:
        self._orders: list[NormalizedOrder] = []

    def add(self, orders: list[NormalizedOrder]) -> None:
        self._orders.extend(orders)

    def __len__(self) -> int:
        return len(self._orders)

    def query(self, *, venue: str | None = None, symbol: str | None = None,
              side: str | None = None, status: str | None = None) -> list[NormalizedOrder]:
        """Filter orders by any combination of fields."""
        def keep(o: NormalizedOrder) -> bool:
            return (
                (venue is None or o.venue == venue.upper())
                and (symbol is None or o.symbol == symbol.upper())
                and (side is None or o.side == side.upper())
                and (status is None or o.status == status.upper())
            )
        return [o for o in self._orders if keep(o)]

    def latency_p50_by_venue(self) -> dict[str, float]:
        """Median fill latency per venue (ms)."""
        buckets: dict[str, list[float]] = {}
        for o in self._orders:
            if o.latency_ms is not None:
                buckets.setdefault(o.venue, []).append(o.latency_ms)
        return {v: round(float(np.median(xs)), 2) for v, xs in sorted(buckets.items())}

    def status_counts(self, venue: str | None = None) -> dict[str, int]:
        rows = self.query(venue=venue)
        return dict(Counter(o.status.value for o in rows))

    def reject_rate(self, venue: str | None = None) -> float:
        rows = self.query(venue=venue)
        if not rows:
            return 0.0
        rejects = sum(1 for o in rows if o.status is Status.REJECTED)
        return round(100.0 * rejects / len(rows), 2)
