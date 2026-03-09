from unittest.mock import MagicMock, patch

from rippling_cli.utils.logout import logout_api


class TestLogoutApi:
    @patch("rippling_cli.utils.logout.APIClient")
    def test_successful_logout(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"logout": True}
        mock_client_cls.return_value.post.return_value = mock_response

        result = logout_api("token")
        assert result is True

    @patch("rippling_cli.utils.logout.APIClient")
    def test_failed_logout(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"logout": False}
        mock_client_cls.return_value.post.return_value = mock_response

        result = logout_api("token")
        assert result is False

    @patch("rippling_cli.utils.logout.APIClient")
    def test_error_response(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = 0
        mock_client_cls.return_value.post.return_value = mock_response

        result = logout_api("token")
        assert result is None
