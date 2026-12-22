import json
import unittest
import subprocess

from unittest.mock import patch
from scanner import (
    normalize_mac,
    normalize_device,
    parse_macos_arp,
    parse_linux_neighbors,
    scan_network,
    scan_linux,
    scan_macos,
)


class TestScanner(unittest.TestCase):

    def test_normalize_mac(self):
        self.assertEqual(
            normalize_mac("A:B:C:D:E:F"),
            "0a:0b:0c:0d:0e:0f"
        )

    def test_invalid_mac(self):
        for mac in (
            None,
            "invalid",
            "aa:bb:cc",
            "gg:00:00:00:00:00",
        ):
            with self.subTest(mac=mac):
                self.assertIsNone(normalize_mac(mac))

    def test_invalid_ip(self):
        self.assertIsNone(
            normalize_device(
                "999.0.0.1",
                "02:00:00:00:00:01",
                "eth0"
            )
        )

    def test_broadcast_mac(self):
        self.assertIsNone(
            normalize_device(
                "192.0.2.255",
                "ff:ff:ff:ff:ff:ff",
                "eth0"
            )
        )

    def test_multicast_ip(self):
        self.assertIsNone(
            normalize_device(
                "224.0.0.1",
                "01:00:5e:00:00:01",
                "eth0"
            )
        )

    def test_macos_parser(self):
        output = (
            "? (192.0.2.1) at "
            "2:0:0:0:0:1 on en0 ifscope [ethernet]"
        )

        self.assertEqual(
            parse_macos_arp(output),
            [{
                "ip": "192.0.2.1",
                "mac": "02:00:00:00:00:01",
                "interface": "en0"
            }]
        )

    def test_linux_valid_states(self):
        for state in ("REACHABLE", "STALE"):
            with self.subTest(state=state):
                output = json.dumps([{
                    "dst": "192.0.2.1",
                    "dev": "eth0",
                    "lladdr": "02:00:00:00:00:01",
                    "state": [state]
                }])

                self.assertEqual(
                    parse_linux_neighbors(output),
                    [{
                        "ip": "192.0.2.1",
                        "mac": "02:00:00:00:00:01",
                        "interface": "eth0"
                    }]
                )

    def test_linux_invalid_states(self):
        for state in ("FAILED", "INCOMPLETE", "NONE"):
            with self.subTest(state=state):
                output = json.dumps([{
                    "dst": "192.0.2.1",
                    "dev": "eth0",
                    "lladdr": "02:00:00:00:00:01",
                    "state": [state]
                }])

                self.assertEqual(
                    parse_linux_neighbors(output), []
                )

    def test_empty_tables(self):
        self.assertEqual(parse_linux_neighbors("[]"), [])
        self.assertEqual(parse_macos_arp(""), [])

    def test_invalid_json(self):
        with self.assertRaises(ValueError):
            parse_linux_neighbors("invalid JSON")

    def test_invalid_json_structure(self):
        with self.assertRaises(ValueError):
            parse_linux_neighbors("{}")

    @patch("scanner.scan_macos")
    @patch("scanner.platform.system", return_value="Darwin")
    def test_macos_dispatch(self, system, scan):
        scan.return_value = []
        self.assertEqual(scan_network(), [])
        scan.assert_called_once_with()

    @patch("scanner.scan_linux")
    @patch("scanner.platform.system", return_value="Linux")
    def test_linux_dispatch(self, system, scan):
        scan.return_value = []
        self.assertEqual(scan_network(), [])
        scan.assert_called_once_with()

    @patch("scanner.platform.system", return_value="Windows")
    def test_unsupported_os(self, system):
        with self.assertRaises(NotImplementedError):
            scan_network()

    @patch("scanner.subprocess.run")
    def test_command_failure(self, run):
        run.side_effect = subprocess.CalledProcessError(
            1, ["ip"]
        )

        with self.assertRaises(subprocess.CalledProcessError):
            scan_linux()

        with self.assertRaises(subprocess.CalledProcessError):
            scan_macos()

    @patch("scanner.subprocess.run")
    def test_command_timeout(self, run):
        run.side_effect = subprocess.TimeoutExpired(
            ["ip"], 10
        )

        with self.assertRaises(subprocess.TimeoutExpired):
            scan_linux()

        with self.assertRaises(subprocess.TimeoutExpired):
            scan_macos()


if __name__ == "__main__":
    unittest.main(verbosity=2)
