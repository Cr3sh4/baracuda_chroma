"""BLE scanner — discovers nearby Bluetooth LE devices."""

from __future__ import annotations

import logging
from dataclasses import dataclass

from bleak import BleakScanner

logger = logging.getLogger(__name__)

DEFAULT_SCAN_TIMEOUT = 5.0


@dataclass(frozen=True)
class DiscoveredDevice:
    """A BLE device found during scanning."""
    address: str
    name: str
    rssi: int | None
    is_razer: bool

    def __str__(self) -> str:
        marker = " ◄ Razer" if self.is_razer else ""
        rssi = str(self.rssi) if self.rssi is not None else "?"
        return f"{self.address:<22} {rssi:>6}  {self.name}{marker}"


class BLEScanner:
    """Scans for nearby BLE devices and identifies Razer headphones."""

    def __init__(self, timeout: float = DEFAULT_SCAN_TIMEOUT) -> None:
        self._timeout = timeout

    async def discover(self) -> list[DiscoveredDevice]:
        """
        Scan for BLE devices and return them sorted by signal strength.

        Returns:
            List of DiscoveredDevice, strongest signal first.
        """
        logger.info("Scanning BLE devices (%.1fs) …", self._timeout)
        raw = await BleakScanner.discover(timeout=self._timeout, return_adv=True)

        if not raw:
            logger.warning("No BLE devices found.")
            return []

        devices: list[DiscoveredDevice] = []
        for device, adv in raw.values():
            name = device.name or "(unnamed)"
            is_razer = bool(device.name and "razer" in device.name.lower())
            devices.append(
                DiscoveredDevice(
                    address=device.address,
                    name=name,
                    rssi=adv.rssi,
                    is_razer=is_razer,
                )
            )

        devices.sort(key=lambda d: d.rssi if d.rssi is not None else -999, reverse=True)
        logger.info("Found %d device(s).", len(devices))
        return devices
