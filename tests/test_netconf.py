import unittest
from unittest.mock import patch, MagicMock
from src.netconf_manager import build_vlan_payload, apply_vlan_config

class TestNetconfManager(unittest.TestCase):
    def test_build_vlan_payload_contains_vlan_and_ip(self):
        xml = build_vlan_payload("2", 20, "192.168.20.1", "255.255.255.0", "Eng-VLAN")
        self.assertIn("<name>1/0/2</name>", xml)
        self.assertIn("<vlan>20</vlan>", xml)
        self.assertIn("Eng-VLAN", xml)

    @patch("src.netconf_manager.manager.connect")
    def test_apply_vlan_config_calls_edit_config(self, mock_connect):
        mock_session = MagicMock()
        mock_session.edit_config.return_value.ok = True
        mock_connect.return_value.__enter__.return_value = mock_session

        ticket = {
            "interface": "2", "vlan_id": 20,
            "ip_address": "192.168.20.1", "subnet_mask": "255.255.255.0",
            "description": "Eng-VLAN"
        }
        status = apply_vlan_config("10.0.0.1", 830, "admin", "pass", ticket)
        self.assertTrue(status)
        mock_session.edit_config.assert_called_once()

if __name__ == "__main__":
    unittest.main()