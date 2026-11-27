
import subprocess
import re
import json
import ipaddress


def scan_network():
    result = subprocess.run(
        ["arp", "-a"],
        capture_output=True,
        text=True,
        check=True
    )

    devices = []

    for line in result.stdout.splitlines():
        match = re.search(
            r"\(([\d.]+)\) at "
            r"([0-9a-fA-F:]+) on (\S+)",
            line
        )

        if not match:
            continue

        ip, mac, interface = match.groups()

        # MACアドレスを正規化
        mac = ":".join(
            part.zfill(2).lower()
            for part in mac.split(":")
        )

        # ブロードキャストを除外
        if mac == "ff:ff:ff:ff:ff:ff":
            continue

        # マルチキャストを除外
        if ipaddress.ip_address(ip).is_multicast:
            continue

        devices.append({
            "ip": ip,
            "mac": mac,
            "interface": interface
        })

    return devices


if __name__ == "__main__":
    devices = scan_network()

    print("[NETWORK SCANNER]")
    print(json.dumps(devices, indent=4))

