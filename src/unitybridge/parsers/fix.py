"""FIX 4.x tag=value parser.

Handles the NewOrderSingle / ExecutionReport fields we route on. Real FIX uses
SOH (\\x01) as the delimiter; we normalise SOH or '|' so the parser works on both
wire data and human-readable samples.
"""
from __future__ import annotations

from unitybridge.parsers.base import ParseError
from unitybridge.schema import NormalizedOrder, Side, SourceFormat, Status

# FIX tag -> our field name
_SIDE = {"1": Side.BUY, "2": Side.SELL}
_STATUS = {"0": Status.NEW, "1": Status.PARTIAL, "2": Status.FILLED, "8": Status.REJECTED}


class FIXParser:
    source_format = SourceFormat.FIX

    def can_parse(self, raw: str) -> bool:
        return raw.lstrip().startswith("8=FIX")

    def parse(self, raw: str) -> NormalizedOrder:
        fields = self._split(raw)
        try:
            return NormalizedOrder(
                order_id=fields["11"],                  # ClOrdID
                symbol=fields["55"],                    # Symbol
                side=_SIDE[fields["54"]],               # Side
                quantity=int(float(fields["38"])),      # OrderQty
                price=float(fields["44"]),              # Price
                venue=fields.get("100") or fields.get("30", "UNKNOWN"),  # ExDestination/LastMkt
                status=_STATUS.get(fields.get("39", "0"), Status.NEW),   # OrdStatus
                currency=fields.get("15", "EUR"),       # Currency
                source_format=self.source_format,
            )
        except KeyError as exc:
            raise ParseError(f"FIX message missing required tag {exc}") from exc
        except (ValueError, TypeError) as exc:
            raise ParseError(f"FIX field coercion failed: {exc}") from exc

    @staticmethod
    def _split(raw: str) -> dict[str, str]:
        normalised = raw.replace("\x01", "|").strip()
        out: dict[str, str] = {}
        for token in normalised.split("|"):
            if "=" in token:
                tag, _, value = token.partition("=")
                out[tag.strip()] = value.strip()
        return out
