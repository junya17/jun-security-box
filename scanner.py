import subprocess
import platform
import re
import json
import ipaddress


def normalize_mac(mac):
    if not isinstance(mac, str):
        return None

    parts = mac.split(":")

    if len(parts) != 6:
        return None

    if not all(
        re.fullmatch(r"[0-9a-fA-F]{1,2}", part)
        for part in parts
    ):
        return None

    return ":".join(
        part.zfill(2).lower()
        for part in parts
    )


def normalize_device(ip, mac, interface):
    if not isinstance(ip, str):
        return None

    try:
        address = ipaddress.IPv4Address(ip)
    except ValueError:
        return None

    mac = normalize_mac(mac)

    if mac is None:
        return None

    if mac in (
        "ff:ff:ff:ff:ff:ff",
        "00:00:00:00:00:00"
    ):
        return None

    if address.is_multicast:
        return None

    if address.is_unspecified:
        return None

    if address.is_loopback:
        return None

    if not isinstance(interface, str):
        return None

    if not interface.strip():
        return None

    return {
        "ip": str(address),
        "mac": mac,
        "interface": interface
    }


def parse_macos_arp(output):
    devices = []

    for line in output.splitlines():
        match = re.search(
            r"\(([\d.]+)\) at "
            r"([0-9a-fA-F:]+) on (\S+)",
            line
        )

        if not match:
            continue

        device = normalize_device(*match.groups())

        if device is not None:
            devices.append(device)

    return devices


def parse_linux_neighbors(output):
    entries = json.loads(output)

    if not isinstance(entries, list):
        raise ValueError("Invalid neighbor table")

    devices = []

    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Invalid neighbor entry")

        states = entry.get("state", [])

        if isinstance(states, str):
            states = [states]

        if not isinstance(states, list):
            raise ValueError("Invalid neighbor state")

        if any(
            state in ("FAILED", "INCOMPLETE", "NONE")
            for state in states
        ):
            continue

        device = normalize_device(
            entry.get("dst"),
            entry.get("lladdr"),
            entry.get("dev")
        )

        if device is not None:
            devices.append(device)

    return devices


def scan_macos():
    result = subprocess.run(
        ["arp", "-a"],
        capture_output=True,
        text=True,
        check=True,
        timeout=10
    )

    return parse_macos_arp(result.stdout)


def scan_linux():
    result = subprocess.run(
        ["ip", "-j", "-4", "neigh"],
        capture_output=True,
        text=True,
        check=True,
        timeout=10
    )

    return parse_linux_neighbors(result.stdout)


def scan_network():
    system = platform.system()

    if system == "Darwin":
        return scan_macos()

    if system == "Linux":
        return scan_linux()

    raise NotImplementedError(
        f"Unsupported operating system: {system}"
    )


if __name__ == "__main__":
    devices = scan_network()

    print("[NETWORK SCANNER]")
    print(json.dumps(devices, indent=4))
