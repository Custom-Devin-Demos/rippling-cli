from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from rippling_cli.cli.commands.flux.server import server
from rippling_cli.core.rippling_context import RipplingContext


def _make_ctx(token="token"):
    ctx = RipplingContext()
    ctx.oauth_token = token
    ctx.oauth_credentials = "creds"
    return ctx


class TestServerGroup:
    @patch("rippling_cli.cli.commands.flux.server.ensure_logged_in")
    def test_server_help(self, mock_login):
        runner = CliRunner()
        result = runner.invoke(server, ["--help"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Manage the server" in result.output


class TestServerStartCommand:
    @patch("rippling_cli.cli.commands.flux.server.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.server.FlaskServer")
    @patch("rippling_cli.cli.commands.flux.server.get_app_install", return_value={"id": "install-1"})
    def test_start_success(self, mock_install, mock_flask_cls, mock_login):
        mock_server = MagicMock()
        mock_process = MagicMock()
        mock_process.wait.return_value = None
        mock_server.start.return_value = mock_process
        mock_flask_cls.return_value = mock_server

        runner = CliRunner()
        result = runner.invoke(server, ["start"], obj=_make_ctx())
        assert result.exit_code == 0
        mock_server.start.assert_called_once()
        mock_server.stop.assert_called_once()

    @patch("rippling_cli.cli.commands.flux.server.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.server.get_app_install", return_value=None)
    def test_start_no_install(self, mock_install, mock_login):
        runner = CliRunner()
        result = runner.invoke(server, ["start"], obj=_make_ctx())
        assert "No app install found" in result.output

    @patch("rippling_cli.cli.commands.flux.server.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.server.FlaskServer")
    @patch("rippling_cli.cli.commands.flux.server.get_app_install", return_value={"id": "install-1"})
    def test_start_keyboard_interrupt(self, mock_install, mock_flask_cls, mock_login):
        mock_server = MagicMock()
        mock_process = MagicMock()
        mock_process.wait.side_effect = KeyboardInterrupt
        mock_server.start.return_value = mock_process
        mock_flask_cls.return_value = mock_server

        runner = CliRunner()
        runner.invoke(server, ["start"], obj=_make_ctx())
        mock_server.stop.assert_called_once()

    @patch("rippling_cli.cli.commands.flux.server.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.server.FlaskServer")
    @patch("rippling_cli.cli.commands.flux.server.get_app_install", return_value={"id": "install-1"})
    def test_start_with_debug_and_port(self, mock_install, mock_flask_cls, mock_login):
        mock_server = MagicMock()
        mock_process = MagicMock()
        mock_process.wait.return_value = None
        mock_server.start.return_value = mock_process
        mock_flask_cls.return_value = mock_server

        runner = CliRunner()
        result = runner.invoke(server, ["start", "--debug", "--port", "8080"], obj=_make_ctx())
        assert result.exit_code == 0
        mock_flask_cls.assert_called_once_with(True, 8080)
