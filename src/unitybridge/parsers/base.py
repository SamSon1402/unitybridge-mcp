"""Parser contract + shared errors."""
from __future__ import annotations

from typing import Protocol

from unitybridge.schema import NormalizedOrder


class ParseError(ValueError):
    """Raised when a raw message can't be mapped to a NormalizedOrder."""


class Parser(Protocol):
    source_format: str

    def can_parse(self, raw: str) -> bool:
        """Cheap check: does this raw message look like our format?"""
        ...

    def parse(self, raw: str) -> NormalizedOrder:
        """Map a raw message to a NormalizedOrder, or raise ParseError."""
        ...
