import threading
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from rippling_cli.core.oauth_token import OAuthToken


class TestOAuthTokenInit:
    def test_default_initialization(self):
        token = OAuthToken()
        assert token.client_id is None
        assert token.code_challenge is None
        assert token.code_challenge_method is None
        assert token.authorization_code is None
        assert token.server_thread is None
        assert isinstance(token.authorization_code_received, threading.Event)
        assert token.authorization_code_timeout == 300
        assert token.expires_in == 3600
        assert token.httpd is None

    def test_initialization_with_params(self):
        token = OAuthToken(client_id="cid", code_challenge="cc", code_challenge_method="S256")
        assert token.client_id == "cid"
        assert token.code_challenge == "cc"
        assert token.code_challenge_method == "S256"


class TestStartAuthorizationFlow:
    def test_missing_client_id_raises(self):
        token = OAuthToken(code_challenge="cc", code_challenge_method="S256")
        with pytest.raises(ValueError, match="Missing required parameters"):
            token.start_authorization_flow()

    def test_missing_code_challenge_raises(self):
        token = OAuthToken(client_id="cid", code_challenge_method="S256")
        with pytest.raises(ValueError, match="Missing required parameters"):
            token.start_authorization_flow()

    def test_missing_code_challenge_method_raises(self):
        token = OAuthToken(client_id="cid", code_challenge="cc")
        with pytest.raises(ValueError, match="Missing required parameters"):
            token.start_authorization_flow()

    @patch("rippling_cli.core.oauth_token.click.launch")
    @patch("rippling_cli.core.oauth_token.socketserver.TCPServer")
    def test_successful_authorization_flow(self, mock_tcp_server, mock_launch):
        token = OAuthToken(client_id="cid", code_challenge="cc", code_challenge_method="S256")
        token.authorization_code = ["test-code"]

        # Simulate the authorization code being received immediately
        def simulate_auth(*args, **kwargs):
            token.authorization_code_received.set()

        mock_tcp_server.return_value.__enter__ = MagicMock(return_value=MagicMock())
        mock_tcp_server.return_value.__exit__ = MagicMock(return_value=False)

        with patch.object(token, "run_server", side_effect=simulate_auth):
            result = token.start_authorization_flow()

        mock_launch.assert_called_once()
        assert result == ["test-code"]

    @patch("rippling_cli.core.oauth_token.click.launch")
    def test_timeout_raises(self, mock_launch):
        token = OAuthToken(client_id="cid", code_challenge="cc", code_challenge_method="S256")
        token.authorization_code_timeout = 0.01  # very short timeout

        with patch.object(token, "run_server"):
            with pytest.raises(TimeoutError, match="Authorization code not received"):
                token.start_authorization_flow()


class TestExchangeForToken:
    @patch("rippling_cli.core.oauth_token.requests.post")
    def test_successful_exchange(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"access_token": "at-123", "expires_in": 7200}
        mock_post.return_value = mock_response

        token = OAuthToken(client_id="cid")
        token.authorization_code = "auth-code"
        result = token.exchange_for_token("verifier")

        assert result == "at-123"
        assert token.expires_in == 7200
        mock_post.assert_called_once()

    @patch("rippling_cli.core.oauth_token.requests.post")
    def test_failed_exchange_raises(self, mock_post):
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request"
        mock_post.return_value = mock_response

        token = OAuthToken(client_id="cid")
        token.authorization_code = "auth-code"
        with pytest.raises(Exception, match="Failed to exchange authorization code"):
            token.exchange_for_token("verifier")


class TestIsTokenExpired:
    @patch("rippling_cli.core.oauth_token.get_oauth_token_data")
    def test_no_token_data_returns_expired(self, mock_get_data):
        mock_get_data.return_value = None
        assert OAuthToken.is_token_expired() is True

    @patch("rippling_cli.core.oauth_token.get_oauth_token_data")
    def test_no_expiration_returns_expired(self, mock_get_data):
        mock_get_data.return_value = {"token": "abc"}
        assert OAuthToken.is_token_expired() is True

    @patch("rippling_cli.core.oauth_token.get_oauth_token_data")
    def test_future_expiration_returns_not_expired(self, mock_get_data):
        future_ts = datetime.now().timestamp() + 7200
        mock_get_data.return_value = {"token": "abc", "expiration_timestamp": future_ts}
        assert OAuthToken.is_token_expired() is False

    @patch("rippling_cli.core.oauth_token.get_oauth_token_data")
    def test_past_expiration_returns_expired(self, mock_get_data):
        mock_get_data.return_value = {"token": "abc", "expiration_timestamp": 0}
        assert OAuthToken.is_token_expired() is True


class TestStopServer:
    def test_stop_server_no_httpd(self):
        token = OAuthToken()
        # Should not raise
        token.stop_server()

    def test_stop_server_with_httpd(self):
        token = OAuthToken()
        mock_httpd = MagicMock()
        token.httpd = mock_httpd
        token.server_thread = MagicMock()
        token.stop_server()
        mock_httpd.shutdown.assert_called_once()
        mock_httpd.server_close.assert_called_once()
        token.server_thread.join.assert_called_once()
