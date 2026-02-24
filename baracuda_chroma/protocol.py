"""Protocol layer — builds raw BLE payloads for the Razer Barracuda X Chroma."""

from __future__ import annotations

from baracuda_chroma.config import (
    ZONE_HEADBAND,
    ZONE_LOGO,
    Direction,
    MIN_SPEED,
    MAX_SPEED,
    DEFAULT_SPEED,
    MIN_BRIGHTNESS,
    MAX_BRIGHTNESS,
)


class RazerProtocol:
    """Builds binary command payloads for the Razer Barracuda X Chroma BLE protocol."""

    # ── helpers ───────────────────────────────────────────────────────────

    @staticmethod
    def _checksum(data: bytearray) -> int:
        """XOR bytes[2..n-3] inclusive."""
        result = 0
        for b in data[2:-2]:
            result ^= b
        return result

    @staticmethod
    def _percent_to_byte(percent: int) -> int:
        """Clamp 0-100 and scale to 0-255."""
        return int(max(0, min(100, percent)) / 100 * 255)

    @staticmethod
    def parse_hex_color(hex_str: str) -> tuple[int, int, int]:
        """Parse a hex color string (e.g. 'FF00AA' or '#FF00AA') to (R, G, B)."""
        hex_str = hex_str.lstrip("#")
        if len(hex_str) != 6:
            raise ValueError(f"Invalid color format '{hex_str}'. Expected RRGGBB.")
        return int(hex_str[0:2], 16), int(hex_str[2:4], 16), int(hex_str[4:6], 16)

    # ── command builders ──────────────────────────────────────────────────

    @classmethod
    def static(cls, r: int, g: int, b: int, zone: int = ZONE_HEADBAND) -> list[bytearray]:
        """Build a static-color command. Returns a single-element list for consistency."""
        p = bytearray(19)
        p[0] = 0x03
        p[1] = 0x6A
        p[5] = 0x09
        p[6] = 0x0F
        p[7] = 0x02
        p[10] = zone
        p[13] = 0x01 if zone == ZONE_LOGO else 0x00
        p[14] = r & 0xFF
        p[15] = g & 0xFF
        p[16] = b & 0xFF
        p[17] = cls._checksum(p)
        return [p]

    @classmethod
    def breathing(
        cls,
        r: int,
        g: int,
        b: int,
        zone: int = ZONE_HEADBAND,
        speed: int = DEFAULT_SPEED,
    ) -> list[bytearray]:
        """
        Build a breathing-effect command pair.

        Returns two payloads: color setup + breathing activation.
        Speed: 1 (fast) to 15 (slow).
        """
        # Color payload
        c = bytearray(19)
        c[0] = 0x03
        c[1] = 0x6A
        c[5] = 0x09
        c[6] = 0x0F
        c[7] = 0x02
        c[10] = zone
        c[13] = 0x01
        c[14] = r & 0xFF
        c[15] = g & 0xFF
        c[16] = b & 0xFF
        c[17] = cls._checksum(c)

        # Breathing activation payload
        m = bytearray(16)
        m[0] = 0x03
        m[1] = 0x6A
        m[5] = 0x06
        m[6] = 0x0F
        m[7] = 0x02
        m[10] = zone
        m[13] = max(MIN_SPEED, min(MAX_SPEED, speed)) & 0xFF
        m[14] = cls._checksum(m)

        return [c, m]

    @classmethod
    def spectrum(cls) -> list[bytearray]:
        """Build a spectrum (rainbow cycling) command."""
        p = bytearray(15)
        p[0] = 0x03
        p[1] = 0x6A
        p[5] = 0x05
        p[6] = 0x0F
        p[7] = 0x02
        p[10] = 0x03
        p[13] = cls._checksum(p)
        return [p]

    @classmethod
    def wheel(
        cls,
        direction: Direction = Direction.FORWARD,
        brightness: int = MAX_BRIGHTNESS,
    ) -> list[bytearray]:
        """
        Build a rainbow-wheel command.

        Direction: FORWARD (1) or BACKWARD (2).
        Brightness: 0-100.
        """
        p = bytearray(15)
        p[0] = 0x03
        p[1] = 0x6A
        p[5] = 0x05
        p[6] = 0x0F
        p[7] = 0x02
        p[10] = 0x0C
        p[11] = int(direction) if direction in Direction else 1
        p[12] = max(MIN_BRIGHTNESS, min(MAX_BRIGHTNESS, brightness))
        p[13] = cls._checksum(p)
        return [p]

    @classmethod
    def brightness(cls, percent: int) -> list[bytearray]:
        """Build a brightness command (applies over the current mode)."""
        p = bytearray(13)
        p[0] = 0x03
        p[1] = 0x6B
        p[5] = 0x03
        p[6] = 0x0F
        p[7] = 0x04
        p[10] = cls._percent_to_byte(percent)
        p[11] = cls._checksum(p)
        return [p]

    @classmethod
    def off(cls, zone: int = ZONE_HEADBAND) -> list[bytearray]:
        """Turn LEDs off (static black)."""
        return cls.static(0, 0, 0, zone)
