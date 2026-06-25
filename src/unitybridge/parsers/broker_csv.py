"""Broker CSV parser.

Positional rows: order_id,symbol,venue,side(B/S),qty,price,ccy[,status].
"""
from __future__ import annotations

from unitybridge.parsers.base import ParseError
from unitybridge.schema import NormalizedOrder, Side, SourceFormat, Status

_SIDE = {"B": Side.BUY, "S": Side.SELL}
_STATUS = {"N": Status.NEW, "P": Status.PARTIAL, "F": Status.FILLED, "R": Status.REJECTED}
_MIN_COLS = 7


class BrokerCSVParser:
    source_format = SourceFormat.BROKER_CSV

    def can_parse(self, raw: str) -> bool:
        # Not FIX, not JSON, but comma-delimited with enough columns.
        head = raw.lstrip()
        return not head.startswith(("8=FIX", "{")) and head.count(",") >= _MIN_COLS - 1

    def parse(self, raw: str) -> NormalizedOrder:
        cols = [c.strip() for c in raw.strip().split(",")]
        if len(cols) < _MIN_COLS:
            raise ParseError(f"CSV row has {len(cols)} cols, need >= {_MIN_COLS}")
        try:
            return NormalizedOrder(
                order_id=cols[0],
                symbol=cols[1],
                venue=cols[2],
                side=_SIDE[cols[3].upper()],
                quantity=int(float(cols[4])),
                price=float(cols[5]),
                currency=cols[6] or "EUR",
                status=_STATUS.get(cols[7].upper(), Status.NEW) if len(cols) > 7 else Status.NEW,
                source_format=self.source_format,
            )
        except (KeyError, ValueError) as exc:
            raise ParseError(f"CSV field error: {exc}") from exc
