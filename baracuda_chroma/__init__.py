"""Razer Barracuda X Chroma (2022) — Bluetooth RGB Controller."""

from baracuda_chroma.controller import BarracudaController
from baracuda_chroma.scanner import BLEScanner
from baracuda_chroma.config import (
    ZONE_HEADBAND,
    ZONE_LOGO,
    RAZER_GREEN,
    Direction,
)

__version__ = "1.0.0"
__all__ = [
    "BarracudaController",
    "BLEScanner",
    "Direction",
    "ZONE_HEADBAND",
    "ZONE_LOGO",
    "RAZER_GREEN",
]
