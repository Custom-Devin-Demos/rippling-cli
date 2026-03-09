from unittest.mock import patch

from click.testing import CliRunner

from rippling_cli.cli.main import cli, initialize_cli


class TestCLI:
    def test_help(self):
        runner = CliRunner()
        initialize_cli()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "rippling cli" in result.output

    def test_version(self):
        runner = CliRunner()
        initialize_cli()
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0

    @patch("rippling_cli.cli.main.OAuthToken.is_token_expired", return_value=True)
    @patch("rippling_cli.cli.main.get_oauth_token_data", return_value=None)
    @patch("rippling_cli.cli.main.get_client_id", return_value="test-client-id")
    def test_cli_initializes_context_with_expired_token(self, mock_client_id, mock_token_data, mock_expired):
        runner = CliRunner()
        initialize_cli()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0

    @patch("rippling_cli.cli.main.OAuthToken.is_token_expired", return_value=False)
    @patch(
        "rippling_cli.cli.main.get_oauth_token_data",
        return_value={"token": "abc", "expiration_timestamp": 9999999999},
    )
    @patch("rippling_cli.cli.main.get_client_id", return_value="test-client-id")
    def test_cli_initializes_context_with_valid_token(self, mock_client_id, mock_token_data, mock_expired):
        runner = CliRunner()
        initialize_cli()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0


class TestInitializeCLI:
    def test_registers_commands(self):
        initialize_cli()
        commands = cli.commands
        assert "login" in commands
        assert "logout" in commands
        assert "flux" in commands
