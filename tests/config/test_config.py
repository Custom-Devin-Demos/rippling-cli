import json
import time

from rippling_cli.config.config import (
    create_base_directory_if_not_exists,
    get_app_config,
    get_app_config_dir,
    get_client_id,
    get_oauth_token_data,
    remove_oauth_token,
    save_app_config,
    save_oauth_token,
)


class TestGetClientId:
    def test_returns_client_id(self):
        result = get_client_id()
        assert isinstance(result, str)
        assert len(result) > 0


class TestCreateBaseDirectoryIfNotExists:
    def test_creates_directory(self, tmp_path):
        new_dir = tmp_path / "new_config"
        create_base_directory_if_not_exists(new_dir)
        assert new_dir.exists()
        assert new_dir.is_dir()

    def test_existing_directory_no_error(self, tmp_path):
        existing_dir = tmp_path / "existing"
        existing_dir.mkdir()
        create_base_directory_if_not_exists(existing_dir)
        assert existing_dir.exists()


class TestGetOAuthTokenData:
    def test_returns_none_when_no_token(self, tmp_home):
        result = get_oauth_token_data()
        assert result is None

    def test_returns_token_data(self, oauth_token_file):
        result = get_oauth_token_data()
        assert result is not None
        assert "token" in result
        assert result["token"] == "fake-oauth-token-abc123"
        assert "expiration_timestamp" in result


class TestSaveOAuthToken:
    def test_saves_token(self, tmp_home):
        save_oauth_token("my-token", expires_in=3600)
        token_file = tmp_home / ".rippling_cli" / "oauth_token.json"
        assert token_file.exists()
        data = json.loads(token_file.read_text())
        assert data["token"] == "my-token"
        assert "expiration_timestamp" in data

    def test_saves_with_default_expiration(self, tmp_home):
        save_oauth_token("my-token")
        token_file = tmp_home / ".rippling_cli" / "oauth_token.json"
        data = json.loads(token_file.read_text())
        assert data["expiration_timestamp"] > time.time()

    def test_caps_expiration_at_max(self, tmp_home):
        # DEFAULT_ACCESS_TOKEN_EXPIRATION = 4 * 3600 = 14400
        save_oauth_token("my-token", expires_in=999999)
        token_file = tmp_home / ".rippling_cli" / "oauth_token.json"
        data = json.loads(token_file.read_text())
        # Should be capped at ~4 hours from now
        max_expected = time.time() + 14400 + 10
        assert data["expiration_timestamp"] < max_expected


class TestRemoveOAuthToken:
    def test_removes_existing_token(self, oauth_token_file):
        assert oauth_token_file.exists()
        remove_oauth_token()
        assert not oauth_token_file.exists()

    def test_no_error_when_token_missing(self, tmp_home):
        # Should not raise
        remove_oauth_token()


class TestGetAppConfigDir:
    def test_finds_config_in_current_dir(self, tmp_path):
        config_dir = tmp_path / ".rippling_cli"
        config_dir.mkdir()
        (config_dir / "app_config.json").write_text("{}")
        result = get_app_config_dir(str(tmp_path))
        assert result == str(config_dir)

    def test_finds_config_in_parent_dir(self, tmp_path):
        config_dir = tmp_path / ".rippling_cli"
        config_dir.mkdir()
        (config_dir / "app_config.json").write_text("{}")
        child = tmp_path / "subdir"
        child.mkdir()
        result = get_app_config_dir(str(child))
        assert result == str(config_dir)

    def test_returns_none_when_not_found(self, tmp_path):
        result = get_app_config_dir(str(tmp_path))
        assert result is None


class TestGetAppConfig:
    def test_returns_config(self, app_config_dir):
        config = get_app_config()
        assert config["id"] == "test-app-id-123"
        assert config["displayName"] == "Test App"
        assert config["name"] == "test-app"

    def test_returns_empty_when_no_config(self, tmp_cwd):
        config = get_app_config()
        assert config == {}


class TestSaveAppConfig:
    def test_saves_config(self, tmp_cwd):
        save_app_config("app-123", "My App", "my-app")
        config_file = tmp_cwd / ".rippling_cli" / "app_config.json"
        assert config_file.exists()
        data = json.loads(config_file.read_text())
        assert data["id"] == "app-123"
        assert data["displayName"] == "My App"
        assert data["name"] == "my-app"
