import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from main import run_audit


class TestMainOrchestrator(unittest.TestCase):
    @patch("main.notify_audit_results")
    @patch("main.fetch_interfaces")
    @patch("main.load_baseline")
    def test_run_audit_no_drift_skips_webex_alert(
        self, mock_load_baseline, mock_fetch_interfaces, mock_notify
    ):
        baseline_data = {
            "device": "IOS-XE-Target-Router",
            "interfaces": {
                "GigabitEthernet1": {
                    "description": "MANAGEMENT-UPLINK",
                    "enabled": True,
                    "ip_address": "10.10.20.48",
                    "netmask": "255.255.255.0",
                }
            },
        }
        mock_load_baseline.return_value = baseline_data
        mock_fetch_interfaces.return_value = baseline_data

        discrepancies = run_audit("config/baseline_interfaces.json")

        self.assertEqual(discrepancies, [])
        mock_notify.assert_not_called()

    @patch("main.notify_audit_results", return_value=True)
    @patch("main.fetch_interfaces")
    @patch("main.load_baseline")
    def test_run_audit_with_drift_dispatches_webex_alert(
        self, mock_load_baseline, mock_fetch_interfaces, mock_notify
    ):
        mock_load_baseline.return_value = {
            "device": "IOS-XE-Target-Router",
            "interfaces": {
                "GigabitEthernet1": {
                    "description": "MANAGEMENT-UPLINK",
                    "enabled": True,
                }
            },
        }
        mock_fetch_interfaces.return_value = {
            "device": "IOS-XE-Target-Router",
            "interfaces": {
                "GigabitEthernet1": {
                    "description": "UNAUTHORIZED-EDIT",
                    "enabled": True,
                }
            },
        }

        discrepancies = run_audit("config/baseline_interfaces.json")

        self.assertEqual(len(discrepancies), 1)
        mock_notify.assert_called_once_with("IOS-XE-Target-Router", discrepancies)


if __name__ == "__main__":
    unittest.main()