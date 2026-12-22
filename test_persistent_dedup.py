import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import events


class PersistentDedupTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.db = Path(self.temp.name) / "test.db"

        patcher = patch.object(events, "DB_PATH", self.db)
        patcher.start()
        self.addCleanup(patcher.stop)

        events.init_events()

        self.event = {
            "type": "unknown_device",
            "severity": "warning",
            "ip": "192.0.2.2",
            "interface": "eth0",
            "observed_mac": "02:00:00:00:00:99"
        }

    def test_first_detection(self):
        self.assertEqual(
            len(events.sync_active_events([self.event])), 1
        )

    def test_duplicate(self):
        events.sync_active_events([self.event])

        self.assertEqual(
            events.sync_active_events([self.event]), []
        )

    def test_duplicate_in_same_scan(self):
        self.assertEqual(
            len(events.sync_active_events(
                [self.event, self.event]
            )), 1
        )

    def test_resolution_and_recurrence(self):
        events.sync_active_events([self.event])
        events.sync_active_events([])

        self.assertEqual(
            len(events.sync_active_events([self.event])), 1
        )

    def test_persisted_state(self):
        events.sync_active_events([self.event])

        with events.sqlite3.connect(self.db) as conn:
            count = conn.execute(
                "SELECT COUNT(*) FROM active_events"
            ).fetchone()[0]

        self.assertEqual(count, 1)

        self.assertEqual(
            events.sync_active_events([self.event]), []
        )

    def test_transaction_rollback(self):
        invalid = dict(self.event)
        invalid["ip"] = "192.0.2.3"
        del invalid["severity"]

        with self.assertRaises(KeyError):
            events.sync_active_events(
                [self.event, invalid]
            )

        self.assertEqual(
            events.count_unfinished_events(), 0
        )

        self.assertEqual(
            len(events.sync_active_events([self.event])), 1
        )


if __name__ == "__main__":
    unittest.main()
