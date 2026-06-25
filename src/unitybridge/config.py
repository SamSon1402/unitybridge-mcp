"""Runtime configuration."""
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    transport: str = os.getenv("UNITYBRIDGE_TRANSPORT", "stdio")
    unity_bus_url: str = os.getenv("UNITY_BUS_URL", "")


settings = Settings()
