from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from rippling_cli.cli.commands.flux.build import build
from rippling_cli.core.rippling_context import RipplingContext


def _make_ctx(token="token"):
    ctx = RipplingContext()
    ctx.oauth_token = token
    ctx.oauth_credentials = "creds"
    return ctx


class TestBuildGroup:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    def test_build_help(self, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["--help"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "Manage Flux builds" in result.output


class TestBuildInitCommand:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.setup_project")
    @patch("rippling_cli.cli.commands.flux.build.get_current_role_name_and_email", return_value=("Dev", "dev@test.com"))
    @patch("rippling_cli.cli.commands.flux.build.extract_zip_to_current_cwd")
    @patch("rippling_cli.cli.commands.flux.build.download_file_using_url", return_value=True)
    @patch("rippling_cli.cli.commands.flux.build.get_starter_package_for_app", return_value="https://s3.example.com/pkg.zip")
    @patch(
        "rippling_cli.cli.commands.flux.build.starter_package_already_extracted_on_current_directory",
        return_value=False,
    )
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "Test App", "name": "test-app"},
    )
    def test_init_success(self, mock_config, mock_extracted, mock_starter, mock_download,
                          mock_extract, mock_role, mock_setup, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["init"], obj=_make_ctx())
        assert result.exit_code == 0
        mock_setup.assert_called_once_with("Dev", "dev@test.com")

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.get_app_config", return_value={})
    def test_init_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["init"], obj=_make_ctx())
        assert "No app found" in result.output

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.get_starter_package_for_app", return_value=None)
    @patch(
        "rippling_cli.cli.commands.flux.build.starter_package_already_extracted_on_current_directory",
        return_value=False,
    )
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "Test App", "name": "test-app"},
    )
    def test_init_no_starter_package(self, mock_config, mock_extracted, mock_starter, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["init"], obj=_make_ctx())
        assert "No starter package found" in result.output


class TestBuildListCommand:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.paginate_data")
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "test-app"},
    )
    def test_list_builds(self, mock_config, mock_paginate, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["list"], obj=_make_ctx())
        assert result.exit_code == 0
        mock_paginate.assert_called_once()

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.get_app_config", return_value={})
    def test_list_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["list"], obj=_make_ctx())
        assert "No app found" in result.output


class TestBuildDeleteCommand:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.delete_data_by_id", return_value=(True, None))
    def test_delete_success(self, mock_delete, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["delete", "--build_id", "b-123"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "deleted successfully" in result.output

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.delete_data_by_id", return_value=(False, "Cannot delete"))
    def test_delete_failure(self, mock_delete, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["delete", "--build_id", "b-123"], obj=_make_ctx())
        assert "Cannot delete" in result.output


class TestBuildUploadCommand:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.create_build", return_value=True)
    @patch("rippling_cli.cli.commands.flux.build.package_and_validate_bundle")
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "test-app"},
    )
    def test_upload_success(self, mock_config, mock_validate, mock_create, mock_login):
        mock_creds = MagicMock()
        mock_creds.s3_build_url = "s3://url"
        mock_validate.return_value = ("build-v1", mock_creds)

        runner = CliRunner()
        result = runner.invoke(build, ["upload"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "created successfully" in result.output

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.get_app_config", return_value={})
    def test_upload_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["upload"], obj=_make_ctx())
        assert "No app found" in result.output

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.package_and_validate_bundle", return_value=(None, None))
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "test-app"},
    )
    def test_upload_validation_failure(self, mock_config, mock_validate, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["upload"], obj=_make_ctx())
        assert result.exit_code == 0


class TestBuildDeployCommand:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.deploy_build", return_value=True)
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "test-app"},
    )
    def test_deploy_success(self, mock_config, mock_deploy, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["deploy", "--build_id", "b-123"], obj=_make_ctx())
        assert result.exit_code == 0
        assert "deployed successfully" in result.output

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.deploy_build", return_value=False)
    @patch(
        "rippling_cli.cli.commands.flux.build.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "test-app"},
    )
    def test_deploy_failure(self, mock_config, mock_deploy, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["deploy", "--build_id", "b-123"], obj=_make_ctx())
        assert "Failed to deploy" in result.output

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.get_app_config", return_value={})
    def test_deploy_no_app(self, mock_config, mock_login):
        runner = CliRunner()
        result = runner.invoke(build, ["deploy", "--build_id", "b-123"], obj=_make_ctx())
        assert "No app found" in result.output


class TestBuildDownloadCommand:
    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.download_file_using_url", return_value=True)
    @patch("rippling_cli.cli.commands.flux.build.get_data_by_id")
    def test_download_success(self, mock_get, mock_download, mock_login):
        mock_get.return_value = {"build_file": "https://s3.example.com/build.zip", "name": "build-v1"}
        runner = CliRunner()
        result = runner.invoke(build, ["download", "--build_id", "b-123"], obj=_make_ctx())
        assert result.exit_code == 0

    @patch("rippling_cli.cli.commands.flux.build.ensure_logged_in")
    @patch("rippling_cli.cli.commands.flux.build.download_file_using_url", return_value=False)
    @patch("rippling_cli.cli.commands.flux.build.get_data_by_id")
    def test_download_failure(self, mock_get, mock_download, mock_login):
        mock_get.return_value = {"build_file": "https://s3.example.com/build.zip", "name": "build-v1"}
        runner = CliRunner()
        result = runner.invoke(build, ["download", "--build_id", "b-123"], obj=_make_ctx())
        assert "Failed to download" in result.output
