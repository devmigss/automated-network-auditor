import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))
from netconf_client import fetch_interfaces, parse_interfaces_xml

SAMPLE_NETCONF_XML = """<?xml version="1.0" encoding="UTF-8"?>
<rpc-reply xmlns="urn:ietf:params:xml:ns:netconf:base:1.0" message-id="101">
  <data>
    <interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">
      <interface>
        <name>GigabitEthernet1</name>
        <description>MANAGEMENT-UPLINK</description>
        <type xmlns:ianaift="urn:ietf:params:xml:ns:yang:iana-if-type">ianaift:ethernetCsmacd</type>
        <enabled>true</enabled>
        <ipv4 xmlns="urn:ietf:params:xml:ns:yang:ietf-ip">
          <address>
            <ip>10.10.20.48</ip>
            <netmask>255.255.255.0</netmask>
          </address>
        </ipv4>
      </interface>
      <interface>
        <name>Loopback0</name>
        <enabled>false</enabled>
      </interface>
    </interfaces>
  </data>
</rpc-reply>
"""


class TestNetconfClient(unittest.TestCase):
    def test_parse_interfaces_xml_extracts_fields(self):
        parsed = parse_interfaces_xml(SAMPLE_NETCONF_XML)
        self.assertEqual(
            parsed["GigabitEthernet1"],
            {
                "description": "MANAGEMENT-UPLINK",
                "enabled": True,
                "ip_address": "10.10.20.48",
                "netmask": "255.255.255.0",
            },
        )
        self.assertEqual(
            parsed["Loopback0"],
            {
                "description": "UNCONFIGURED",
                "enabled": False,
            },
        )

    @patch("netconf_client.manager.connect")
    def test_fetch_interfaces_calls_ncclient_and_parses_response(self, mock_connect):
        mock_reply = MagicMock()
        mock_reply.data_xml = SAMPLE_NETCONF_XML

        mock_session = MagicMock()
        mock_session.get_config.return_value = mock_reply
        mock_connect.return_value.__enter__.return_value = mock_session

        result = fetch_interfaces(
            host="10.10.20.48",
            port=830,
            username="developer",
            password="mock_password",
        )

        mock_connect.assert_called_once()
        mock_session.get_config.assert_called_once()
        self.assertEqual(result["device"], "10.10.20.48")
        self.assertIn("GigabitEthernet1", result["interfaces"])
        self.assertEqual(result["interfaces"]["GigabitEthernet1"]["ip_address"], "10.10.20.48")

    @patch.dict(os.environ, {}, clear=True)
    def test_fetch_interfaces_raises_on_missing_credentials(self):
        with self.assertRaises(ValueError):
            fetch_interfaces()


if __name__ == "__main__":
    unittest.main()