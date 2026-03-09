from unittest.mock import patch

from click.testing import CliRunner

from rippling_cli.cli.commands.logout import logout
from rippling_cli.core.rippling_context import RipplingContext


class TestLogoutCommand:
    @patch("rippling_cli.cli.commands.logout.remove_oauth_token")
    @patch("rippling_cli.cli.commands.logout.logout_api", return_value=True)
    def test_logout_success(self, mock_api, mock_remove):
        ctx = RipplingContext()
        ctx.oauth_token = "token"
        ctx.oauth_credentials = "creds"

        runner = CliRunner()
        result = runner.invoke(logout, [], obj=ctx)
        assert result.exit_code == 0
        assert "Logout successful!" in result.output
        mock_remove.assert_called_once()

    @patch("rippling_cli.cli.commands.logout.logout_api", return_value=False)
    def test_logout_api_failure(self, mock_api):
        ctx = RipplingContext()
        ctx.oauth_token = "token"
        ctx.oauth_credentials = "creds"

        runner = CliRunner()
        result = runner.invoke(logout, [], obj=ctx)
        assert result.exit_code == 0
        assert "Logout failed." in result.output

    def test_logout_not_logged_in(self):
        ctx = RipplingContext()
        ctx.oauth_token = None
        ctx.oauth_credentials = None

        runner = CliRunner()
        result = runner.invoke(logout, [], obj=ctx)
        assert result.exit_code == 0
        assert "You are not logged in." in result.output
