"""Format detection, dispatch, validation, enrichment and error capture.

A message either becomes a NormalizedOrder or a NormalizationError — never
silently dropped. The success rate is therefore a real, monitorable metric, not a
decoration.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from unitybridge.parsers import PARSERS
from unitybridge.parsers.base import ParseError
from unitybridge.schema import NormalizedOrder

# Synthetic per-venue base latency (ms). INTEGRATION: replace with the real
# venue round-trip measured on the bus.
_VENUE_LATENCY = {
    "XLON": 0.9, "CBOE-BXE": 1.1, "CBOE-CXE": 1.0, "TRQX": 1.4, "AQXE": 1.2,
}


@dataclass
class NormalizationError:
    raw: str
    reason: str


@dataclass
class NormalizationResult:
    orders: list[NormalizedOrder] = field(default_factory=list)
    errors: list[NormalizationError] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.orders) + len(self.errors)

    @property
    def success_rate(self) -> float:
        return len(self.orders) / self.total if self.total else 1.0


def _detect(raw: str):
    for parser in PARSERS:
        if parser.can_parse(raw):
            return parser
    return None


def _enrich_latency(order: NormalizedOrder, rng: np.random.Generator) -> NormalizedOrder:
    base = _VENUE_LATENCY.get(order.venue, 1.5)
    order.latency_ms = round(float(rng.normal(base, base * 0.15)), 2)
    return order


def normalize_one(raw: str, rng: np.random.Generator | None = None) -> NormalizedOrder:
    """Normalise a single message or raise ParseError."""
    rng = rng or np.random.default_rng()
    parser = _detect(raw)
    if parser is None:
        raise ParseError("unrecognised message format")
    return _enrich_latency(parser.parse(raw), rng)


def normalize_batch(raws: list[str], seed: int = 0) -> NormalizationResult:
    """Normalise a batch, collecting successes and failures separately."""
    rng = np.random.default_rng(seed)
    result = NormalizationResult()
    for raw in raws:
        try:
            result.orders.append(normalize_one(raw, rng))
        except ParseError as exc:
            result.errors.append(NormalizationError(raw=raw, reason=str(exc)))
    return result
