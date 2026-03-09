from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from rippling_cli.cli.commands.login import login
from rippling_cli.core.rippling_context import RipplingContext


class TestLoginCommand:
    @patch("rippling_cli.cli.commands.login.save_oauth_token")
    @patch("rippling_cli.cli.commands.login.OAuthToken")
    @patch("rippling_cli.cli.commands.login.PKCE.generate_pkce_pair", return_value=("verifier", "challenge"))
    def test_login_success(self, mock_pkce, mock_oauth_cls, mock_save):
        mock_token = MagicMock()
        mock_token.exchange_for_token.return_value = "access-token"
        mock_token.expires_in = 3600
        mock_oauth_cls.return_value = mock_token

        ctx = RipplingContext()
        ctx.oauth_credentials = "client-id"
        ctx.oauth_token = None

        runner = CliRunner()
        result = runner.invoke(login, [], obj=ctx)
        assert result.exit_code == 0
        assert "Login successful!" in result.output
        mock_save.assert_called_once_with("access-token", 3600)

    def test_login_already_logged_in(self):
        ctx = RipplingContext()
        ctx.oauth_credentials = "client-id"
        ctx.oauth_token = "existing-token"

        runner = CliRunner()
        result = runner.invoke(login, [], obj=ctx)
        assert result.exit_code == 0
        assert "Already logged in" in result.output

    def test_login_no_credentials(self):
        ctx = RipplingContext()
        ctx.oauth_credentials = None
        ctx.oauth_token = None

        runner = CliRunner()
        result = runner.invoke(login, [], obj=ctx)
        assert result.exit_code == 0
        assert "OAuth credentials not configured" in result.output
