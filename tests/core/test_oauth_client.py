from unittest.mock import patch

from rippling_cli.core.oauth_client import OAuthClient


class TestOAuthClient:
    @patch("rippling_cli.core.oauth_client.get_client_id", return_value="test-client-id")
    def test_get_client_credentials(self, mock_get_client_id):
        result = OAuthClient.get_client_credentials()
        assert result == "test-client-id"
        mock_get_client_id.assert_called_once()
