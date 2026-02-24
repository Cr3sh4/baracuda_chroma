"""CLI interface for the Razer Barracuda X Chroma controller."""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys

from baracuda_chroma import __version__
from baracuda_chroma.config import ZONE_HEADBAND, Direction
from baracuda_chroma.controller import BarracudaController
from baracuda_chroma.scanner import BLEScanner

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    p = argparse.ArgumentParser(
        prog="baracuda-chroma",
        description="Razer Barracuda X Chroma (2022) — Bluetooth RGB Controller",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  %(prog)s --scan\n"
            "  %(prog)s --mac C9:12:9F:4B:6C:3B --static ff0000\n"
            "  %(prog)s --mac C9:12:9F:4B:6C:3B --breathing 44d62c --speed 5\n"
            "  %(prog)s --mac C9:12:9F:4B:6C:3B --spectrum\n"
            "  %(prog)s --mac C9:12:9F:4B:6C:3B --wheel --direction 2\n"
            "  %(prog)s --mac C9:12:9F:4B:6C:3B --brightness 50\n"
            "  %(prog)s --mac C9:12:9F:4B:6C:3B --off\n"
        ),
    )

    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument(
        "-v", "--verbose", action="store_true", help="Enable debug logging"
    )
    p.add_argument(
        "--mac",
        metavar="XX:XX:XX:XX:XX:XX",
        help="MAC address of the headphones (use --scan to discover)",
    )
    p.add_argument(
        "--zone",
        type=int,
        choices=[1, 2],
        default=ZONE_HEADBAND,
        help="Zone: 1=headband (default), 2=logo",
    )
    p.add_argument("--scan", action="store_true", help="Scan for BLE devices")

    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--static", metavar="RRGGBB", help="Static color")
    modes.add_argument("--breathing", metavar="RRGGBB", help="Breathing effect with color")
    modes.add_argument("--spectrum", action="store_true", help="Spectrum (rainbow cycle)")
    modes.add_argument("--wheel", action="store_true", help="Rainbow wheel")
    modes.add_argument("--brightness", type=int, metavar="0-100", help="Set brightness")
    modes.add_argument("--off", action="store_true", help="Turn LEDs off")
    modes.add_argument("--razer-green", action="store_true", help="Set Razer Green (#44D62C)")

    p.add_argument(
        "--speed",
        type=int,
        default=9,
        metavar="1-15",
        help="Breathing speed: 1=fast, 15=slow (default: 9)",
    )
    p.add_argument(
        "--direction",
        type=int,
        choices=[d.value for d in Direction],
        default=Direction.FORWARD,
        help="Wheel direction: 1=forward, 2=backward (default: 1)",
    )
    return p


def _setup_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="[%(levelname)s] %(message)s",
        stream=sys.stderr,
    )


async def _run_scan() -> None:
    scanner = BLEScanner()
    devices = await scanner.discover()
    if not devices:
        print("No devices found.")
        return
    print(f"\n{'MAC Address':<22} {'RSSI':>6}  Name")
    print("-" * 55)
    for dev in devices:
        print(dev)


async def _run_command(args: argparse.Namespace) -> None:
    zone = args.zone

    async with BarracudaController(args.mac) as ctrl:
        if args.static:
            await ctrl.set_static_hex(args.static, zone)

        elif args.breathing:
            await ctrl.set_breathing_hex(args.breathing, zone, speed=args.speed)

        elif args.spectrum:
            await ctrl.set_spectrum()

        elif args.wheel:
            await ctrl.set_wheel(
                direction=Direction(args.direction), brightness=100
            )

        elif args.brightness is not None:
            await ctrl.set_brightness(args.brightness)

        elif args.off:
            await ctrl.turn_off(zone)

        elif args.razer_green:
            await ctrl.set_razer_green(zone)

        else:
            raise SystemExit(
                "No mode selected. Use --static, --breathing, --spectrum, "
                "--wheel, --brightness, --off, or --razer-green."
            )

    print("Done.")


async def async_main(argv: list[str] | None = None) -> None:
    """Entry point for the CLI (async)."""
    parser = build_parser()
    args = parser.parse_args(argv)
    _setup_logging(args.verbose)

    if args.scan:
        await _run_scan()
        return

    if not args.mac:
        parser.error("--mac is required. Use --scan to find your device.")

    await _run_command(args)


def main(argv: list[str] | None = None) -> None:
    """Synchronous entry point."""
    try:
        asyncio.run(async_main(argv))
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        sys.exit(130)
