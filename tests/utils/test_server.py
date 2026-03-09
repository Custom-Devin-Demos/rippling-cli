import os
import sys
from http import HTTPStatus
from unittest.mock import MagicMock, patch

import pytest

from rippling_cli.utils.server import set_forwarding_url, source_venv, validate_forwarding_url_set


class TestSourceVenv:
    def test_linux(self, monkeypatch, tmp_cwd):
        monkeypatch.setattr(sys, "platform", "linux")
        source_venv()
        venv_path = os.path.join(str(tmp_cwd), ".venv/bin")
        assert venv_path in os.environ["PATH"]

    def test_darwin(self, monkeypatch, tmp_cwd):
        monkeypatch.setattr(sys, "platform", "darwin")
        source_venv()
        venv_path = os.path.join(str(tmp_cwd), ".venv/bin")
        assert venv_path in os.environ["PATH"]

    def test_win32(self, monkeypatch, tmp_cwd):
        monkeypatch.setattr(sys, "platform", "win32")
        source_venv()
        venv_path = os.path.join(str(tmp_cwd), ".venv/Scripts")
        assert venv_path in os.environ["PATH"]

    def test_unsupported_platform(self, monkeypatch, tmp_cwd):
        monkeypatch.setattr(sys, "platform", "freebsd")
        with pytest.raises(RuntimeError, match="Unsupported platform"):
            source_venv()


class TestSetForwardingUrl:
    @patch("rippling_cli.utils.server.APIClient")
    def test_success(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_client_cls.return_value.post.return_value = mock_response

        success, message = set_forwarding_url("install-1", "http://localhost:5000", 3600, "token")
        assert success is True
        assert message is None

    @patch("rippling_cli.utils.server.APIClient")
    def test_bad_request(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.BAD_REQUEST
        mock_response.json.return_value = {"message": "Invalid URL"}
        mock_client_cls.return_value.post.return_value = mock_response

        success, message = set_forwarding_url("install-1", "http://bad-url", 3600, "token")
        assert success is False
        assert message == "Invalid URL"

    @patch("rippling_cli.utils.server.APIClient")
    def test_server_error(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_client_cls.return_value.post.return_value = mock_response

        success, message = set_forwarding_url("install-1", "http://localhost:5000", 3600, "token")
        assert success is False
        assert message is None


class TestValidateForwardingUrlSet:
    @patch("rippling_cli.utils.server.APIClient")
    def test_valid_url(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"app": "Rippling Flux Server"}
        mock_client_cls.return_value.get.return_value = mock_response

        assert validate_forwarding_url_set("http://localhost:5000") is True

    @patch("rippling_cli.utils.server.APIClient")
    def test_invalid_app_name(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"app": "Other App"}
        mock_client_cls.return_value.get.return_value = mock_response

        assert validate_forwarding_url_set("http://localhost:5000") is False

    @patch("rippling_cli.utils.server.APIClient")
    def test_error_response(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.NOT_FOUND
        mock_client_cls.return_value.get.return_value = mock_response

        assert validate_forwarding_url_set("http://localhost:5000") is False
