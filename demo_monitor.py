"""Isolated demonstration using synthetic network observations."""

from unittest.mock import patch

import harness


def main():
    devices = [
        {
            "ip": "192.0.2.1",
            "mac": "02:00:00:00:00:99",
            "interface": "eth0",
        }
    ]

    print("[DEMO] Synthetic network observations")
    print("[DEMO] No physical LAN scanning")

    with patch(
        "harness.scan_network",
        return_value=devices,
    ):
        harness.main()


if __name__ == "__main__":
    main()
