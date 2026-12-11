import unittest

from unittest.mock import patch

from detector import detect_anomaly
import analyst


class TestAIPipeline(unittest.TestCase):

    def setUp(self):

        self.baseline = {
            "gateway": {
                "ip": "192.168.1.1",
                "mac": "02:00:00:00:00:01",
                "interface": "en0"
            }
        }

    def test_anomaly_analysis(self):

        devices = [{
            **self.baseline["gateway"],
            "mac": "02:00:00:00:00:99"
        }]

        event = detect_anomaly(
            devices, self.baseline
        )

        self.assertIsNotNone(event)

        self.assertEqual(
            event["type"],
            "gateway_mac_changed"
        )

        event["simulated"] = True

        with patch.object(
            analyst,
            "analyze_event",
            return_value="Mock AI analysis"
        ) as mock_ai:

            result = analyst.analyze_event(event)

            mock_ai.assert_called_once_with({
                "type": "gateway_mac_changed",
                "severity": "high",
                "ip": "192.168.1.1",
                "expected_mac": "02:00:00:00:00:01",
                "observed_mac": "02:00:00:00:00:99",
                "simulated": True
            })

            self.assertEqual(
                result, "Mock AI analysis"
            )

    def test_normal_network(self):

        devices = [
            self.baseline["gateway"].copy()
        ]

        event = detect_anomaly(
            devices, self.baseline
        )

        self.assertIsNone(event)


if __name__ == "__main__":
    unittest.main(verbosity=2)
