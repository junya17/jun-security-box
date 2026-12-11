import unittest

from detector import detect_anomaly


class TestDetector(unittest.TestCase):

    def setUp(self):

        self.baseline = {
            "gateway": {
                "ip": "192.168.1.1",
                "mac": "02:00:00:00:00:01",
                "interface": "en0"
            }
        }

        self.gateway = self.baseline["gateway"]

    def test_normal_network(self):

        devices = [self.gateway.copy()]

        event = detect_anomaly(
            devices, self.baseline
        )

        self.assertIsNone(event)

    def test_gateway_mac_changed(self):

        devices = [{
            **self.gateway,
            "mac": "02:00:00:00:00:99"
        }]

        event = detect_anomaly(
            devices, self.baseline
        )

        self.assertEqual(event["type"], "gateway_mac_changed")
        self.assertEqual(event["severity"], "high")
        self.assertEqual(event["ip"], self.gateway["ip"])
        self.assertEqual(event["expected_mac"], self.gateway["mac"])
        self.assertEqual(event["observed_mac"], "02:00:00:00:00:99")

    def test_gateway_not_observed(self):

        event = detect_anomaly([], self.baseline)

        self.assertEqual(event["type"], "gateway_not_observed")
        self.assertEqual(event["severity"], "warning")
        self.assertEqual(event["ip"], self.gateway["ip"])

    def test_wrong_interface(self):

        devices = [{
            **self.gateway,
            "interface": "en99"
        }]

        event = detect_anomaly(
            devices, self.baseline
        )

        self.assertEqual(event["type"], "gateway_not_observed")


if __name__ == "__main__":
    unittest.main(verbosity=2)
