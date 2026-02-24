"""BLE connection manager for the Razer Barracuda X Chroma."""

from __future__ import annotations

import asyncio
import logging
from typing import Any, Callable

from bleak import BleakClient

from baracuda_chroma.config import CHAR_UUID, NOTIF_UUID, INIT_SEQUENCE

logger = logging.getLogger(__name__)


class BLEConnection:
    """
    Manages a BLE connection to the Razer Barracuda X Chroma headphones.

    Handles the GATT handshake, notification subscription, and payload delivery.
    """

    def __init__(self, mac: str) -> None:
        self._mac = mac
        self._client: BleakClient | None = None

    @property
    def mac(self) -> str:
        return self._mac

    @property
    def is_connected(self) -> bool:
        return self._client is not None and self._client.is_connected

    # ── notification callback ─────────────────────────────────────────────

    @staticmethod
    def _default_notification_handler(sender: Any, data: bytearray) -> None:
        logger.debug("Notification from %s: %s", sender, data.hex(":"))

    # ── public API ────────────────────────────────────────────────────────

    async def connect(
        self,
        on_notification: Callable[[Any, bytearray], None] | None = None,
    ) -> None:
        """Open the BLE connection, subscribe to notifications, and run the init handshake."""
        handler = on_notification or self._default_notification_handler
        logger.info("Connecting to %s …", self._mac)

        self._client = BleakClient(self._mac)
        await self._client.connect()

        if not self._client.is_connected:
            raise ConnectionError(f"Failed to connect to {self._mac}")

        logger.info("Connected.")

        # Subscribe to notifications
        logger.debug("Subscribing to notifications …")
        await self._client.start_notify(NOTIF_UUID, handler)

        # Init handshake
        logger.debug("Sending init sequence (%d packets) …", len(INIT_SEQUENCE))
        for pkt in INIT_SEQUENCE:
            await self._client.write_gatt_char(CHAR_UUID, pkt, response=False)

    async def send(self, payloads: list[bytearray]) -> None:
        """Send one or more command payloads over the established connection."""
        if not self.is_connected:
            raise ConnectionError("Not connected. Call connect() first.")

        for payload in payloads:
            logger.debug("TX → %s", payload.hex(":").upper())
            await self._client.write_gatt_char(CHAR_UUID, payload, response=False)

        # Allow time for device acknowledgement
        await asyncio.sleep(0.5)

    async def disconnect(self) -> None:
        """Gracefully close the BLE connection."""
        if self._client is not None:
            try:
                await self._client.disconnect()
            except Exception:
                pass  # Device may close the connection abruptly
            finally:
                self._client = None
                logger.info("Disconnected.")

    # ── context manager ───────────────────────────────────────────────────

    async def __aenter__(self) -> "BLEConnection":
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> bool:
        await self.disconnect()
        # Suppress EOFError — the device sometimes drops the link abruptly
        return isinstance(exc_val, EOFError)
