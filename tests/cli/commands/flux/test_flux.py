from unittest.mock import patch

from click.testing import CliRunner

from rippling_cli.cli.commands.flux.flux import flux
from rippling_cli.core.rippling_context import RipplingContext


class TestFluxCommandGroup:
    @patch("rippling_cli.cli.commands.flux.flux.ensure_logged_in")
    def test_flux_help(self, mock_login):
        ctx = RipplingContext()
        ctx.oauth_token = "token"
        ctx.oauth_credentials = "creds"

        runner = CliRunner()
        result = runner.invoke(flux, ["--help"], obj=ctx)
        assert result.exit_code == 0
        assert "Manage Rippling Flux apps" in result.output

    @patch("rippling_cli.cli.commands.flux.flux.ensure_logged_in")
    def test_flux_lists_subcommands(self, mock_login):
        ctx = RipplingContext()
        ctx.oauth_token = "token"
        ctx.oauth_credentials = "creds"

        runner = CliRunner()
        result = runner.invoke(flux, ["--help"], obj=ctx)
        assert "app" in result.output
        assert "build" in result.output
        assert "check" in result.output
        assert "server" in result.output
