"""High-level controller — ties protocol + connection into a clean public API."""

from __future__ import annotations

import logging

from baracuda_chroma.config import ZONE_HEADBAND, Direction, RAZER_GREEN, DEFAULT_SPEED, MAX_BRIGHTNESS
from baracuda_chroma.connection import BLEConnection
from baracuda_chroma.protocol import RazerProtocol

logger = logging.getLogger(__name__)


class BarracudaController:
    """
    High-level API for the Razer Barracuda X Chroma (2022).

    Usage::

        async with BarracudaController("C9:12:9F:4B:6C:3B") as ctrl:
            await ctrl.set_static(0x44, 0xD6, 0x2C)
            await ctrl.set_breathing(0xFF, 0x00, 0x00, speed=5)
            await ctrl.set_spectrum()
            await ctrl.set_brightness(80)
            await ctrl.turn_off()
    """

    def __init__(self, mac: str) -> None:
        self._conn = BLEConnection(mac)
        self._protocol = RazerProtocol

    @property
    def mac(self) -> str:
        return self._conn.mac

    @property
    def is_connected(self) -> bool:
        return self._conn.is_connected

    # ── connection lifecycle ──────────────────────────────────────────────

    async def connect(self) -> None:
        """Open BLE connection and perform the init handshake."""
        await self._conn.connect()

    async def disconnect(self) -> None:
        """Close BLE connection."""
        await self._conn.disconnect()

    async def __aenter__(self) -> "BarracudaController":
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> bool:
        await self.disconnect()
        return isinstance(exc_val, EOFError)

    # ── LED commands ──────────────────────────────────────────────────────

    async def set_static(
        self, r: int, g: int, b: int, zone: int = ZONE_HEADBAND
    ) -> None:
        """Set a static color on the given zone."""
        logger.info("Static #%02X%02X%02X  zone=%d", r, g, b, zone)
        payloads = self._protocol.static(r, g, b, zone)
        await self._conn.send(payloads)

    async def set_static_hex(
        self, hex_color: str, zone: int = ZONE_HEADBAND
    ) -> None:
        """Set a static color from a hex string (e.g. 'FF00AA')."""
        r, g, b = self._protocol.parse_hex_color(hex_color)
        await self.set_static(r, g, b, zone)

    async def set_breathing(
        self,
        r: int,
        g: int,
        b: int,
        zone: int = ZONE_HEADBAND,
        speed: int = DEFAULT_SPEED,
    ) -> None:
        """Set the breathing effect with the given color and speed (1-15)."""
        logger.info(
            "Breathing #%02X%02X%02X  speed=%d  zone=%d", r, g, b, speed, zone
        )
        payloads = self._protocol.breathing(r, g, b, zone, speed)
        await self._conn.send(payloads)

    async def set_breathing_hex(
        self,
        hex_color: str,
        zone: int = ZONE_HEADBAND,
        speed: int = DEFAULT_SPEED,
    ) -> None:
        """Set the breathing effect from a hex color string."""
        r, g, b = self._protocol.parse_hex_color(hex_color)
        await self.set_breathing(r, g, b, zone, speed)

    async def set_spectrum(self) -> None:
        """Activate rainbow spectrum cycling."""
        logger.info("Spectrum (auto rainbow)")
        payloads = self._protocol.spectrum()
        await self._conn.send(payloads)

    async def set_wheel(
        self,
        direction: Direction = Direction.FORWARD,
        brightness: int = MAX_BRIGHTNESS,
    ) -> None:
        """Activate rainbow wheel effect."""
        logger.info("Wheel  direction=%s  brightness=%d%%", direction.name, brightness)
        payloads = self._protocol.wheel(direction, brightness)
        await self._conn.send(payloads)

    async def set_brightness(self, percent: int) -> None:
        """Set LED brightness (0-100%) over the current mode."""
        logger.info("Brightness: %d%%", percent)
        payloads = self._protocol.brightness(percent)
        await self._conn.send(payloads)

    async def set_razer_green(self, zone: int = ZONE_HEADBAND) -> None:
        """Set the iconic Razer Green (#44D62C)."""
        r, g, b = RAZER_GREEN
        await self.set_static(r, g, b, zone)

    async def turn_off(self, zone: int = ZONE_HEADBAND) -> None:
        """Turn LEDs off."""
        logger.info("Off  zone=%d", zone)
        payloads = self._protocol.off(zone)
        await self._conn.send(payloads)
