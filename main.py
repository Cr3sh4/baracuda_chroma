#!/usr/bin/env python3
"""
Razer Barracuda X Chroma (2022) — Bluetooth RGB Controller.

Usage:
    python main.py --scan
    python main.py --mac C9:12:9F:4B:6C:3B --static ff0000
    python main.py --mac C9:12:9F:4B:6C:3B --breathing 44d62c --speed 5
    python main.py --mac C9:12:9F:4B:6C:3B --spectrum
    python main.py --mac C9:12:9F:4B:6C:3B --wheel --direction 2
    python main.py --mac C9:12:9F:4B:6C:3B --brightness 50
    python main.py --mac C9:12:9F:4B:6C:3B --off
"""

from baracuda_chroma.cli import main

if __name__ == "__main__":
    main()