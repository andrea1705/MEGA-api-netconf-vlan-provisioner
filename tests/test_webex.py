import unittest
from unittest.mock import patch, MagicMock
from src.webex_notifier import send_deployment_summary

class TestWebexNotifier(unittest.TestCase):
    @patch("src.webex_notifier.requests.post")
    def test_send_deployment_summary(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_post.return_value = mock_resp

        sample_results = [{
            "ticket_id": "REQ-101", "interface": "2",
            "vlan_id": 20, "ip_address": "192.168.20.1", "success": True
        }]
        code = send_deployment_summary("fake-token", "fake-room", sample_results)
        self.assertEqual(code, 200)
        mock_post.assert_called_once()

    @patch("src.webex_notifier.requests.post")
    def test_summary_contains_ticket_details(self, mock_post):
        mock_post.return_value.status_code = 200

        send_deployment_summary("t", "r", [{
            "ticket_id": "REQ-101", "interface": "2",
            "vlan_id": 20, "ip_address": "192.168.20.1", "success": True
        }])

        markdown = mock_post.call_args.kwargs["json"]["markdown"]
        for expected in ("REQ-101", "20", "192.168.20.1", "SUCCESS"):
            self.assertIn(expected, markdown)

if __name__ == "__main__":
    unittest.main()