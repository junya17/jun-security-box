import unittest

from unittest.mock import patch

import harness


class TestShutdown(unittest.TestCase):

    def setUp(self):

        mocks = {
            "load_trusted_baseline": {
                "return_value": {"gateway": {}}
            },
            "load_trusted_devices": {
                "return_value": set()
            },
            "start_worker": {},
            "stop_worker": {
                "return_value": True
            },
            "scan_once": {}
        }

        for name, options in mocks.items():

            patcher = patch.object(
                harness, name, **options
            )

            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)

    def test_keyboard_interrupt(self):

        self.scan_once.side_effect = KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            harness.main()

        self.start_worker.assert_called_once()
        self.stop_worker.assert_called_once_with(
            timeout=130
        )

    def test_monitor_exception(self):

        self.scan_once.side_effect = RuntimeError(
            "Simulated monitor failure"
        )

        with self.assertRaisesRegex(
            RuntimeError, "Simulated monitor failure"
        ):
            harness.main()

        self.stop_worker.assert_called_once_with(
            timeout=130
        )

    def test_shutdown_timeout(self):

        self.scan_once.side_effect = KeyboardInterrupt
        self.stop_worker.return_value = False

        with self.assertRaises(SystemExit) as error:
            harness.main()

        self.assertEqual(error.exception.code, 1)

        self.stop_worker.assert_called_once_with(
            timeout=130
        )

    def test_startup_denied(self):

        self.load_trusted_baseline.side_effect = (
            ValueError("Invalid signature")
        )

        with self.assertRaises(SystemExit) as error:
            harness.main()

        self.assertEqual(error.exception.code, 1)

        self.start_worker.assert_not_called()
        self.stop_worker.assert_not_called()
        self.scan_once.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
