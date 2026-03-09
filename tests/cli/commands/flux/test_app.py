from unittest.mock import patch

from click.testing import CliRunner

from rippling_cli.cli.commands.flux.app import app
from rippling_cli.core.rippling_context import RipplingContext


def _make_ctx(token="token"):
    ctx = RipplingContext()
    ctx.oauth_token = token
    ctx.oauth_credentials = "creds"
    return ctx


class TestAppGroup:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    def test_app_help(self, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["--help"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Manage Flux apps" in result.output


class TestAppListCommand:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.paginate_data")
    def test_list_apps(self, mock_paginate, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["list"], obj=_make_ctx())
        assert result.exit_code == 0
        mock_paginate.assert_called_once()

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.paginate_data")
    def test_list_apps_with_search(self, mock_paginate, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["list", "--search_query", "test"], obj=_make_ctx())
        assert result.exit_code == 0
        assert mock_paginate.called


class TestAppSetCommand:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.save_app_config")
    @patch("rippling_cli.cli.commands.flux.app.get_data_by_id")
    def test_set_app(self, mock_get, mock_save, mock_login):
        mock_get.return_value = {"displayName": "Test App", "name": "test-app"}
        runner = CliRunner()
        result = runner.invoke(app, ["set", "--app_id", "app-123"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Current app set to Test App" in result.output
        mock_save.assert_called_once_with("app-123", "Test App", "test-app")

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_data_by_id", return_value=None)
    def test_set_invalid_app(self, mock_get, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["set", "--app_id", "bad-id"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Invalid app id" in result.output


class TestAppCurrentCommand:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_app_config")
    def test_current_app(self, mock_config, mock_login):
        mock_config.return_value = {"displayName": "Test App", "id": "app-123"}
        runner = CliRunner()
        result = runner.invoke(app, ["current"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Test App (app-123)" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_app_config", return_value={})
    def test_no_app_selected(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["current"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "No app selected" in result.output


class TestAppInstallCommand:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.click.launch")
    @patch("rippling_cli.cli.commands.flux.app.install_app_for_company")
    @patch("rippling_cli.cli.commands.flux.app.get_app_config")
    def test_install_success(self, mock_config, mock_install, mock_launch, mock_login):
        mock_config.return_value = {"id": "app-1", "displayName": "App", "name": "my-app"}
        mock_install.return_value = (
            {"message": "App my-app has installation steps in UI", "installation_url": "/install"},
            True,
        )
        runner = CliRunner()
        result = runner.invoke(app, ["install"], obj=_make_ctx())
        assert result.exit_code == 0
        mock_launch.assert_called_once()

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_app_config", return_value={})
    def test_install_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["install"], obj=_make_ctx())
        assert "No app found" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.install_app_for_company", return_value=(None, False))
    @patch(
        "rippling_cli.cli.commands.flux.app.get_app_config",
        return_value={"name": "my-app", "id": "1", "displayName": "A"},
    )
    def test_install_failure(self, mock_config, mock_install, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["install"], obj=_make_ctx())
        assert "Failed to install" in result.output


class TestAppUninstallCommand:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.delete_app_install_for_app", return_value=True)
    @patch("rippling_cli.cli.commands.flux.app.get_data_by_id")
    @patch("rippling_cli.cli.commands.flux.app.get_app_config")
    def test_uninstall_success(self, mock_config, mock_get, mock_delete, mock_login):
        mock_config.return_value = {"id": "app-1", "displayName": "App", "name": "my-app"}
        mock_get.return_value = {"spoke": {"handle": "spoke-1", "company": "comp-1"}}
        runner = CliRunner()
        result = runner.invoke(app, ["uninstall"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Successfully uninstalled" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_app_config", return_value={})
    def test_uninstall_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["uninstall"], obj=_make_ctx())
        assert "No app found" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_data_by_id", return_value=None)
    @patch(
        "rippling_cli.cli.commands.flux.app.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "my-app"},
    )
    def test_uninstall_api_failure(self, mock_config, mock_get, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["uninstall"], obj=_make_ctx())
        assert "Failed to uninstall" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_data_by_id")
    @patch(
        "rippling_cli.cli.commands.flux.app.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "my-app"},
    )
    def test_uninstall_no_spoke(self, mock_config, mock_get, mock_login):
        mock_get.return_value = {"spoke": {}}
        runner = CliRunner()
        result = runner.invoke(app, ["uninstall"], obj=_make_ctx())
        assert "Failed to uninstall" in result.output


class TestAppConnectCommand:
    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.set_forwarding_url", return_value=(True, None))
    @patch("rippling_cli.cli.commands.flux.app.validate_forwarding_url_set", return_value=True)
    @patch("rippling_cli.cli.commands.flux.app.get_app_install", return_value={"id": "install-1"})
    def test_connect_success(self, mock_install, mock_validate, mock_set, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["connect", "--forwarding_url", "http://localhost:5000"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Successfully set the forwarding URL" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.get_app_install", return_value=None)
    def test_connect_no_install(self, mock_install, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["connect", "--forwarding_url", "http://localhost:5000"], obj=_make_ctx())
        assert "No app install found" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.validate_forwarding_url_set", return_value=False)
    @patch("rippling_cli.cli.commands.flux.app.get_app_install", return_value={"id": "install-1"})
    def test_connect_invalid_url(self, mock_install, mock_validate, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["connect", "--forwarding_url", "http://bad-url"], obj=_make_ctx())
        assert "Url not forwarding" in result.output

    @patch("rippling_cli.cli.commands.flux.app.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.app.set_forwarding_url", return_value=(False, "Error message"))
    @patch("rippling_cli.cli.commands.flux.app.validate_forwarding_url_set", return_value=True)
    @patch("rippling_cli.cli.commands.flux.app.get_app_install", return_value={"id": "install-1"})
    def test_connect_set_failure(self, mock_install, mock_validate, mock_set, mock_login):
        runner = CliRunner()
        result = runner.invoke(app, ["connect", "--forwarding_url", "http://localhost:5000"], obj=_make_ctx())
        assert "Error message" in result.output
