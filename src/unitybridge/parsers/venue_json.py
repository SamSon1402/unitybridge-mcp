"""Venue JSON parser.

Venues disagree on field names. We map a few common aliases onto the schema so a
new venue is a config change (extend the alias maps), not a code rewrite.
"""
from __future__ import annotations

import json

from unitybridge.parsers.base import ParseError
from unitybridge.schema import NormalizedOrder, Side, SourceFormat, Status

# canonical field -> list of accepted source keys
_ALIASES = {
    "order_id": ["ordId", "orderId", "clOrdId"],
    "symbol":   ["instr", "symbol", "ticker"],
    "venue":    ["mkt", "venue", "exchange"],
    "side":     ["dir", "side"],
    "quantity": ["size", "qty", "quantity"],
    "price":    ["lmt", "price", "px"],
    "status":   ["status", "state"],
}
_SIDE = {"buy": Side.BUY, "b": Side.BUY, "sell": Side.SELL, "s": Side.SELL}
_STATUS = {"new": Status.NEW, "partial": Status.PARTIAL,
           "filled": Status.FILLED, "rejected": Status.REJECTED}


class VenueJSONParser:
    source_format = SourceFormat.VENUE_JSON

    def can_parse(self, raw: str) -> bool:
        return raw.lstrip().startswith("{")

    def parse(self, raw: str) -> NormalizedOrder:
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ParseError(f"invalid JSON: {exc}") from exc

        def pick(field: str) -> str | None:
            for key in _ALIASES[field]:
                if key in payload:
                    return str(payload[key])
            return None

        try:
            side_raw = (pick("side") or "").lower()
            status_raw = (pick("status") or "new").lower()
            return NormalizedOrder(
                order_id=pick("order_id"),
                symbol=pick("symbol"),
                venue=pick("venue") or "UNKNOWN",
                side=_SIDE[side_raw],
                quantity=int(float(pick("quantity"))),
                price=float(pick("price")),
                status=_STATUS.get(status_raw, Status.NEW),
                source_format=self.source_format,
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise ParseError(f"JSON payload missing/invalid field: {exc}") from exc
