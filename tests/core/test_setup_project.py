from unittest.mock import patch

import pytest

from rippling_cli.core.setup_project import (
    check_pip_installed,
    check_poetry_installed,
    check_python_installed,
    create_run_configurations,
    install_pip,
    install_poetry,
    install_python,
    setup_project,
)
from rippling_cli.exceptions.build_exceptions import PythonCreationFailed


class TestCheckPythonInstalled:
    @patch("rippling_cli.core.setup_project.subprocess.check_output")
    def test_python_installed(self, mock_check):
        mock_check.return_value = b"Python 3.10.0"
        assert check_python_installed() is True

    @patch("rippling_cli.core.setup_project.subprocess.check_output", side_effect=FileNotFoundError)
    def test_python_not_installed(self, mock_check):
        assert check_python_installed() is False


class TestInstallPip:
    @patch("rippling_cli.core.setup_project.subprocess.run")
    def test_install_pip(self, mock_run):
        install_pip()
        mock_run.assert_called_once()


class TestCheckPipInstalled:
    @patch("rippling_cli.core.setup_project.subprocess.check_output")
    def test_pip_installed(self, mock_check):
        mock_check.return_value = b"pip 23.0"
        check_pip_installed()
        mock_check.assert_called_once_with(["pip", "--version"])

    @patch("rippling_cli.core.setup_project.install_pip")
    @patch("rippling_cli.core.setup_project.subprocess.check_output", side_effect=FileNotFoundError)
    def test_pip_not_installed(self, mock_check, mock_install):
        check_pip_installed()
        mock_install.assert_called_once()


class TestInstallPoetry:
    @patch("rippling_cli.core.setup_project.subprocess.run")
    def test_install_poetry(self, mock_run):
        install_poetry()
        mock_run.assert_called_once_with(["pip", "install", "poetry"])


class TestCheckPoetryInstalled:
    @patch("rippling_cli.core.setup_project.subprocess.check_output")
    def test_poetry_installed(self, mock_check):
        mock_check.return_value = b"Poetry 1.5.0"
        assert check_poetry_installed() is True

    @patch("rippling_cli.core.setup_project.subprocess.check_output", side_effect=FileNotFoundError)
    def test_poetry_not_installed(self, mock_check):
        assert check_poetry_installed() is False


class TestCreateRunConfigurations:
    def test_creates_run_config_files(self, tmp_cwd):
        create_run_configurations("my-project")
        xml_path = tmp_cwd / ".idea" / "runConfigurations" / "Flask__flux_dev_tools_server_flask_.xml"
        assert xml_path.exists()
        content = xml_path.read_text()
        assert "my-project" in content
        assert "flux_dev_tools.server.flask" in content


class TestInstallPython:
    @patch("rippling_cli.core.setup_project.sys")
    @patch("rippling_cli.core.setup_project.subprocess.run")
    def test_macos_with_homebrew(self, mock_run, mock_sys):
        mock_sys.platform = "darwin"
        install_python()
        mock_run.assert_called_once_with(["brew", "install", "python"])

    @patch("rippling_cli.core.setup_project.sys")
    @patch("rippling_cli.core.setup_project.subprocess.run", side_effect=FileNotFoundError)
    def test_macos_no_homebrew_raises(self, mock_run, mock_sys):
        mock_sys.platform = "darwin"
        with pytest.raises(PythonCreationFailed):
            install_python()

    @patch("rippling_cli.core.setup_project.sys")
    @patch("rippling_cli.core.setup_project.subprocess.run")
    def test_linux(self, mock_run, mock_sys):
        mock_sys.platform = "linux"
        install_python()
        assert mock_run.call_count == 2

    @patch("rippling_cli.core.setup_project.sys")
    def test_windows_raises(self, mock_sys):
        mock_sys.platform = "win32"
        with pytest.raises(PythonCreationFailed):
            install_python()

    @patch("rippling_cli.core.setup_project.sys")
    def test_unsupported_platform_raises(self, mock_sys):
        mock_sys.platform = "freebsd"
        with pytest.raises(PythonCreationFailed):
            install_python()


class TestSetupProject:
    @patch("rippling_cli.core.setup_project.subprocess.run")
    @patch("rippling_cli.core.setup_project.check_poetry_installed", return_value=True)
    @patch("rippling_cli.core.setup_project.check_pip_installed")
    @patch("rippling_cli.core.setup_project.check_python_installed", return_value=True)
    def test_setup_project_creates_pyproject(self, mock_python, mock_pip, mock_poetry, mock_run, tmp_cwd):
        setup_project(name="Test", email="test@example.com")
        pyproject = tmp_cwd / "pyproject.toml"
        assert pyproject.exists()
        content = pyproject.read_text()
        assert "Test <test@example.com>" in content

    @patch("rippling_cli.core.setup_project.check_python_installed", return_value=False)
    @patch("rippling_cli.core.setup_project.install_python")
    def test_setup_project_python_install_fails(self, mock_install, mock_check, tmp_cwd):
        # check_python_installed returns False both times
        setup_project()
        # Should return early, no pyproject.toml created
        assert not (tmp_cwd / "pyproject.toml").exists()

    @patch("rippling_cli.core.setup_project.subprocess.run")
    @patch("rippling_cli.core.setup_project.check_poetry_installed", return_value=True)
    @patch("rippling_cli.core.setup_project.check_pip_installed")
    @patch("rippling_cli.core.setup_project.check_python_installed", return_value=True)
    def test_setup_project_existing_pyproject_aborts(self, mock_python, mock_pip, mock_poetry, mock_run, tmp_cwd):
        (tmp_cwd / "pyproject.toml").write_text("existing")
        setup_project()
        # Should not overwrite
        assert (tmp_cwd / "pyproject.toml").read_text() == "existing"

    @patch("rippling_cli.core.setup_project.subprocess.run")
    @patch("rippling_cli.core.setup_project.check_poetry_installed", return_value=False)
    @patch("rippling_cli.core.setup_project.install_poetry")
    @patch("rippling_cli.core.setup_project.check_pip_installed")
    @patch("rippling_cli.core.setup_project.check_python_installed", return_value=True)
    def test_setup_project_installs_poetry_if_missing(
        self, mock_python, mock_pip, mock_install_poetry, mock_poetry, mock_run, tmp_cwd
    ):
        # Poetry not installed, then not installed again after attempt
        setup_project()
        mock_install_poetry.assert_called_once()
