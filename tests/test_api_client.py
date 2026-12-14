import unittest
from unittest.mock import patch, MagicMock
from src.api_client import get_pending_requests, update_ticket_status

class TestApiClient(unittest.TestCase):
    @patch("src.api_client.requests.get")
    def test_filters_only_pending_tickets(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.json.return_value = [
            {"id": "1", "ticket_id": "REQ-1", "status": "pending"},
            {"id": "2", "ticket_id": "REQ-2", "status": "provisioned"}
        ]
        mock_get.return_value = mock_resp

        result = get_pending_requests("https://example.com/requests")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["ticket_id"], "REQ-1")

    @patch("src.api_client.requests.put")
    def test_update_ticket_status_sends_put(self, mock_put):
        mock_put.return_value.json.return_value = {"id": "1", "status": "provisioned"}

        result = update_ticket_status("https://example.com/requests", "1")

        mock_put.assert_called_once_with(
            "https://example.com/requests/1",
            json={"status": "provisioned"},
            timeout=10
        )
        self.assertEqual(result["status"], "provisioned")

if __name__ == "__main__":
    unittest.main()