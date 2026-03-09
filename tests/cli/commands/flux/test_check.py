from unittest.mock import patch

from click.testing import CliRunner

from rippling_cli.cli.commands.flux.check import check
from rippling_cli.core.rippling_context import RipplingContext


def _make_ctx(token="token"):
    ctx = RipplingContext()
    ctx.oauth_token = token
    ctx.oauth_credentials = "creds"
    return ctx


class TestCheckCommand:
    @patch("rippling_cli.cli.commands.flux.check.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.check.package_and_validate_bundle")
    @patch(
        "rippling_cli.cli.commands.flux.check.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "test-app"},
    )
    def test_check_success(self, mock_config, mock_validate, mock_login):
        runner = CliRunner()
        result = runner.invoke(check, [], obj=_make_ctx())
        assert result.exit_code == 0
        mock_validate.assert_called_once()

    @patch("rippling_cli.cli.commands.flux.check.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.check.get_app_config", return_value={})
    def test_check_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(check, [], obj=_make_ctx())
        assert "No app found" in result.output
