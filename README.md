# Razer Barracuda X Chroma (2022) — Bluetooth RGB Controller

Reverse-engineered BLE protocol for controlling the RGB LEDs on the Razer Barracuda X Chroma (2022) headphones via Bluetooth.

Stupid Razer Synapse works only in Windows, Mac and Android, but not Linux. So, I tired to every time when i need to change the color, and finally decided to reverse engineer the protocol and write this library.

Reverse engineering was done by using: Android Debug Bridge (adb), Razer Audio app for Android, Wireshark and Claude.

## Installation

```bash
pip install -e .
```

Or with just the dependency:

```bash
pip install -r requirements.txt
```

## CLI Usage

```bash
# Scan for devices
baracuda-chroma --scan

# Static color (hex)
baracuda-chroma --mac C9:12:9F:4B:6C:3B --static ff0000

# Static on logo zone
baracuda-chroma --mac C9:12:9F:4B:6C:3B --static 00ff00 --zone 2

# Breathing effect
baracuda-chroma --mac C9:12:9F:4B:6C:3B --breathing 44d62c --speed 5

# Spectrum (rainbow cycle)
baracuda-chroma --mac C9:12:9F:4B:6C:3B --spectrum

# Rainbow wheel
baracuda-chroma --mac C9:12:9F:4B:6C:3B --wheel --direction 2

# Brightness (0-100)
baracuda-chroma --mac C9:12:9F:4B:6C:3B --brightness 50

# Turn off
baracuda-chroma --mac C9:12:9F:4B:6C:3B --off

# Razer Green preset
baracuda-chroma --mac C9:12:9F:4B:6C:3B --razer-green

# Debug logging
baracuda-chroma -v --mac C9:12:9F:4B:6C:3B --static ff0000
```

## Python API

```python
import asyncio
from baracuda_chroma import BarracudaController, ZONE_HEADBAND, ZONE_LOGO

async def main():
    async with BarracudaController("C9:12:9F:4B:6C:3B") as ctrl:
        await ctrl.set_static(0xFF, 0x00, 0x00)                     # Red
        await ctrl.set_static_hex("44d62c", ZONE_LOGO)              # Razer Green on logo
        await ctrl.set_breathing(0x00, 0xFF, 0x00, speed=5)          # Green breathing
        await ctrl.set_spectrum()                                     # Rainbow cycle
        await ctrl.set_brightness(80)                                 # 80% brightness
        await ctrl.turn_off()                                         # LEDs off

asyncio.run(main())
```

## Project Structure

```
baracuda_chroma/
├── __init__.py      # Package exports
├── config.py        # Constants, enums, GATT UUIDs, init sequence
├── protocol.py      # Binary command builders (RazerProtocol)
├── connection.py    # BLE connection manager (BLEConnection)
├── scanner.py       # BLE device scanner (BLEScanner)
├── controller.py    # High-level API (BarracudaController)
└── cli.py           # CLI argument parsing & entry point
main.py              # Script entry point
pyproject.toml       # Build config & dependencies
requirements.txt     # Pip dependencies
```

## Zones 

| Zone | ID | Description |
|------|----|-------------|
| Headband | 1 | Main LED strip (default) |
| Logo | 2 | Razer logo on the ear cup |

> Razer Baracuda X Chroma (2022) does not support per-zone color control, but the BLE protocol still includes a zone parameter.

## License

MIT License.