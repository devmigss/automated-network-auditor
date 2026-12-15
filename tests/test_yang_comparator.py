import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from yang_comparator import (
    compare_interfaces,
    format_discrepancies_markdown,
    load_baseline,
)


class TestYangComparator(unittest.TestCase):
    def setUp(self):
        self.baseline = {
            "device": "IOS-XE-Target-Router",
            "interfaces": {
                "GigabitEthernet1": {
                    "description": "MANAGEMENT-UPLINK",
                    "enabled": True,
                    "ip_address": "10.10.20.48",
                    "netmask": "255.255.255.0",
                },
                "Loopback0": {
                    "description": "ROUTER-ID-LOOPBACK",
                    "enabled": True,
                    "ip_address": "192.168.255.1",
                    "netmask": "255.255.255.255",
                },
            },
        }

    def test_no_drift_returns_empty_list(self):
        live_state = {
            "GigabitEthernet1": {
                "description": "MANAGEMENT-UPLINK",
                "enabled": True,
                "ip_address": "10.10.20.48",
                "netmask": "255.255.255.0",
            },
            "Loopback0": {
                "description": "ROUTER-ID-LOOPBACK",
                "enabled": True,
                "ip_address": "192.168.255.1",
                "netmask": "255.255.255.255",
            },
        }
        self.assertEqual(compare_interfaces(self.baseline, live_state), [])

    def test_detects_field_drift(self):
        live_state = {
            "GigabitEthernet1": {
                "description": "UNAUTHORIZED-CHANGE",
                "enabled": False,
                "ip_address": "10.10.20.48",
                "netmask": "255.255.255.0",
            },
            "Loopback0": {
                "description": "ROUTER-ID-LOOPBACK",
                "enabled": True,
                "ip_address": "192.168.255.1",
                "netmask": "255.255.255.255",
            },
        }
        drifts = compare_interfaces(self.baseline, live_state)
        self.assertEqual(len(drifts), 2)
        self.assertIn(
            {
                "interface": "GigabitEthernet1",
                "field": "description",
                "expected": "MANAGEMENT-UPLINK",
                "actual": "UNAUTHORIZED-CHANGE",
            },
            drifts,
        )
        self.assertIn(
            {
                "interface": "GigabitEthernet1",
                "field": "enabled",
                "expected": True,
                "actual": False,
            },
            drifts,
        )

    def test_detects_missing_interface(self):
        live_state = {
            "GigabitEthernet1": {
                "description": "MANAGEMENT-UPLINK",
                "enabled": True,
                "ip_address": "10.10.20.48",
                "netmask": "255.255.255.0",
            }
        }
        drifts = compare_interfaces(self.baseline, live_state)
        self.assertEqual(
            drifts,
            [
                {
                    "interface": "Loopback0",
                    "field": "presence",
                    "expected": "present",
                    "actual": "missing",
                }
            ],
        )

    def test_ignores_untracked_interfaces(self):
        live_state = {
            "GigabitEthernet1": {
                "description": "MANAGEMENT-UPLINK",
                "enabled": True,
                "ip_address": "10.10.20.48",
                "netmask": "255.255.255.0",
            },
            "Loopback0": {
                "description": "ROUTER-ID-LOOPBACK",
                "enabled": True,
                "ip_address": "192.168.255.1",
                "netmask": "255.255.255.255",
            },
            "GigabitEthernet2": {
                "description": "UNUSED-PORT",
                "enabled": False,
            },
        }
        self.assertEqual(compare_interfaces(self.baseline, live_state), [])

    def test_load_baseline_file_and_format_markdown(self):
        repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        baseline_file = os.path.join(repo_root, "config", "baseline_interfaces.json")
        loaded = load_baseline(baseline_file)
        self.assertIn("interfaces", loaded)

        markdown = format_discrepancies_markdown(
            "IOS-XE-Target-Router",
            [
                {
                    "interface": "GigabitEthernet1",
                    "field": "description",
                    "expected": "MANAGEMENT-UPLINK",
                    "actual": "DRIFTED",
                }
            ],
        )
        self.assertIn("Configuration Drift Detected", markdown)
        self.assertIn("GigabitEthernet1", markdown)


if __name__ == "__main__":
    unittest.main()