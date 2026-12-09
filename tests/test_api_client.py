import unittest
from unittest.mock import patch, MagicMock
from src.api_client import get_pending_requests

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

if __name__ == "__main__":
    unittest.main()
