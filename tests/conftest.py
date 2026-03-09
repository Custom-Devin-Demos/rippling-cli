import json
import os
from unittest.mock import MagicMock

import pytest
from click.testing import CliRunner

from rippling_cli.core.rippling_context import RipplingContext


@pytest.fixture
def cli_runner():
    """Shared Click CLI test runner."""
    return CliRunner()


@pytest.fixture
def mock_oauth_token():
    """A fake OAuth token string."""
    return "fake-oauth-token-abc123"


@pytest.fixture
def mock_oauth_credentials():
    """A fake OAuth client ID."""
    return "AgvGDwoBRb0BJAnL2CQ8dNbE6J2fgCFIchEOyr5S"


@pytest.fixture
def rippling_context(mock_oauth_token, mock_oauth_credentials):
    """A RipplingContext pre-populated with fake credentials."""
    ctx = RipplingContext()
    ctx.auth_token = mock_oauth_token
    ctx.oauth_credentials = mock_oauth_credentials
    return ctx


@pytest.fixture
def mock_api_client(mocker):
    """A mocked APIClient instance."""
    client = MagicMock()
    client.get.return_value = MagicMock(status_code=200, json=MagicMock(return_value={}))
    client.post.return_value = MagicMock(status_code=200, json=MagicMock(return_value={}))
    client.put.return_value = MagicMock(status_code=200, json=MagicMock(return_value={}))
    client.delete.return_value = MagicMock(status_code=200, json=MagicMock(return_value={}))
    return client


@pytest.fixture
def tmp_home(tmp_path, monkeypatch):
    """Isolate home directory for config tests by patching the module-level global_config_dir."""
    monkeypatch.setattr("pathlib.Path.home", lambda: tmp_path)
    fake_config_dir = tmp_path / ".rippling_cli"
    monkeypatch.setattr("rippling_cli.config.config.global_config_dir", fake_config_dir)
    # Also patch the default argument of create_base_directory_if_not_exists
    def patched_create_base(config_dir=None):
        if config_dir is None:
            config_dir = fake_config_dir
        if not os.path.exists(config_dir):
            os.makedirs(config_dir)

    monkeypatch.setattr("rippling_cli.config.config.create_base_directory_if_not_exists", patched_create_base)
    return tmp_path


@pytest.fixture
def tmp_cwd(tmp_path, monkeypatch):
    """Isolate current working directory."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
def mock_app_config():
    """A fake app configuration dict."""
    return {
        "id": "test-app-id-123",
        "displayName": "Test App",
        "name": "test-app",
    }


@pytest.fixture
def app_config_dir(tmp_cwd):
    """Create a .rippling_cli directory with a valid app_config.json in tmp_cwd."""
    config_dir = tmp_cwd / ".rippling_cli"
    config_dir.mkdir()
    config_file = config_dir / "app_config.json"
    config_file.write_text(json.dumps({
        "id": "test-app-id-123",
        "displayName": "Test App",
        "name": "test-app",
    }))
    return config_dir


@pytest.fixture
def oauth_token_file(tmp_home):
    """Create a valid oauth_token.json in the fake home directory."""
    import time
    config_dir = tmp_home / ".rippling_cli"
    config_dir.mkdir(exist_ok=True)
    token_data = {
        "token": "fake-oauth-token-abc123",
        "expiration_timestamp": time.time() + 7200,
    }
    token_file = config_dir / "oauth_token.json"
    token_file.write_text(json.dumps(token_data))
    return token_file


@pytest.fixture
def expired_oauth_token_file(tmp_home):
    """Create an expired oauth_token.json in the fake home directory."""
    config_dir = tmp_home / ".rippling_cli"
    config_dir.mkdir(exist_ok=True)
    token_data = {
        "token": "expired-token",
        "expiration_timestamp": 0,
    }
    token_file = config_dir / "oauth_token.json"
    token_file.write_text(json.dumps(token_data))
    return token_file
