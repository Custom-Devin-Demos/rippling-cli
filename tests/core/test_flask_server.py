import signal
import subprocess
from unittest.mock import MagicMock, patch

from rippling_cli.core.flask_server import FlaskServer


class TestFlaskServerInit:
    def test_default_initialization(self):
        server = FlaskServer()
        assert server.debug is None
        assert server.port == 5000
        assert server.process is None

    def test_custom_initialization(self):
        server = FlaskServer(debug=True, port=8080)
        assert server.debug is True
        assert server.port == 8080


class TestFlaskServerStart:
    @patch("rippling_cli.core.flask_server.source_venv")
    @patch("rippling_cli.core.flask_server.subprocess.Popen")
    def test_start_default(self, mock_popen, mock_source_venv):
        mock_process = MagicMock()
        mock_popen.return_value = mock_process

        server = FlaskServer()
        result = server.start()

        mock_source_venv.assert_called_once()
        mock_popen.assert_called_once()
        call_args = mock_popen.call_args
        cmd = call_args[0][0]
        assert "flask" in cmd
        assert "--port" in cmd
        assert "5000" in cmd
        assert "--debug" not in cmd
        assert result == mock_process

    @patch("rippling_cli.core.flask_server.source_venv")
    @patch("rippling_cli.core.flask_server.subprocess.Popen")
    def test_start_with_debug(self, mock_popen, mock_source_venv):
        mock_process = MagicMock()
        mock_popen.return_value = mock_process

        server = FlaskServer(debug=True, port=3000)
        server.start()

        call_args = mock_popen.call_args
        cmd = call_args[0][0]
        assert "--debug" in cmd
        assert "3000" in cmd

    @patch("rippling_cli.core.flask_server.source_venv")
    @patch("rippling_cli.core.flask_server.subprocess.Popen")
    def test_start_sets_flask_app_env(self, mock_popen, mock_source_venv):
        mock_popen.return_value = MagicMock()

        server = FlaskServer()
        server.start()

        call_kwargs = mock_popen.call_args[1]
        env = call_kwargs["env"]
        assert env["FLASK_APP"] == "flux_dev_tools.server.flask"


class TestFlaskServerStop:
    def test_stop_no_process(self):
        server = FlaskServer()
        # Should not raise
        server.stop()

    @patch("rippling_cli.core.flask_server.os.killpg")
    @patch("rippling_cli.core.flask_server.os.getpgid", return_value=12345)
    def test_stop_graceful(self, mock_getpgid, mock_killpg):
        mock_process = MagicMock()
        mock_process.poll.return_value = 0  # process already terminated
        mock_process.wait.return_value = None
        mock_process.stdin = None
        mock_process.stdout = None
        mock_process.stderr = None

        server = FlaskServer()
        server.process = mock_process
        server.stop()

        mock_killpg.assert_called_with(12345, signal.SIGTERM)
        mock_process.wait.assert_called_once_with(timeout=5)

    @patch("rippling_cli.core.flask_server.os.killpg")
    @patch("rippling_cli.core.flask_server.os.getpgid", return_value=12345)
    def test_stop_force_kill_on_timeout(self, mock_getpgid, mock_killpg):
        mock_process = MagicMock()
        mock_process.wait.side_effect = subprocess.TimeoutExpired(cmd="flask", timeout=5)
        mock_process.stdin = None
        mock_process.stdout = None
        mock_process.stderr = None

        server = FlaskServer()
        server.process = mock_process
        server.stop()

        # Should attempt SIGTERM, then SIGKILL on timeout
        assert mock_killpg.call_count == 2
        calls = mock_killpg.call_args_list
        assert calls[0][0] == (12345, signal.SIGTERM)
        assert calls[1][0] == (12345, signal.SIGKILL)

    @patch("rippling_cli.core.flask_server.os.killpg")
    @patch("rippling_cli.core.flask_server.os.getpgid", return_value=12345)
    def test_stop_closes_file_descriptors(self, mock_getpgid, mock_killpg):
        mock_stdin = MagicMock()
        mock_stdout = MagicMock()
        mock_stderr = MagicMock()
        mock_process = MagicMock()
        mock_process.poll.return_value = 0
        mock_process.stdin = mock_stdin
        mock_process.stdout = mock_stdout
        mock_process.stderr = mock_stderr

        server = FlaskServer()
        server.process = mock_process
        server.stop()

        mock_stdin.close.assert_called_once()
        mock_stdout.close.assert_called_once()
        mock_stderr.close.assert_called_once()

    @patch("rippling_cli.core.flask_server.os.killpg")
    @patch("rippling_cli.core.flask_server.os.getpgid", return_value=12345)
    def test_stop_force_kill_still_running(self, mock_getpgid, mock_killpg):
        mock_process = MagicMock()
        mock_process.poll.return_value = None  # still running after SIGTERM
        mock_process.wait.return_value = None
        mock_process.stdin = None
        mock_process.stdout = None
        mock_process.stderr = None

        server = FlaskServer()
        server.process = mock_process
        server.stop()

        assert mock_killpg.call_count == 2
        calls = mock_killpg.call_args_list
        assert calls[1][0] == (12345, signal.SIGKILL)
