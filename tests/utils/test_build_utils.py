import os
from http import HTTPStatus
from unittest.mock import MagicMock, patch

from rippling_cli.core.s3 import S3UploadFileCredentials
from rippling_cli.utils.build_utils import (
    create_build,
    create_pyproject_toml,
    create_requirements_file,
    create_zip_file,
    deploy_build,
    display_builds,
    get_dependencies_from_pyproject,
    get_pyproject_toml_content,
    get_run_config_xml_content,
    install_dependencies,
    package_and_validate_bundle,
    remove_existing_starter_package,
    starter_package_already_extracted_on_current_directory,
    upload_zip_file_to_s3,
    validate_bundle,
)


def _make_s3_creds():
    return S3UploadFileCredentials(
        url="https://s3.example.com",
        key="uploads/test.zip",
        s3_build_url="https://s3.example.com/builds/test.zip",
        policy="policy",
        x_amz_algorithm="AWS4-HMAC-SHA256",
        x_amz_credential="cred",
        x_amz_date="20240101T000000Z",
        x_amz_security_token="token",
        x_amz_signature="sig",
    )


class TestStarterPackageAlreadyExtracted:
    def test_no_app_dir(self, tmp_cwd):
        assert starter_package_already_extracted_on_current_directory() is False

    def test_app_dir_no_manifest(self, tmp_cwd):
        (tmp_cwd / "app").mkdir()
        assert starter_package_already_extracted_on_current_directory() is False

    def test_app_dir_with_manifest(self, tmp_cwd):
        app_dir = tmp_cwd / "app"
        app_dir.mkdir()
        (app_dir / "manifest.json").write_text("{}")
        assert starter_package_already_extracted_on_current_directory() is True


class TestRemoveExistingStarterPackage:
    def test_removes_app_and_files(self, tmp_cwd):
        (tmp_cwd / "app").mkdir()
        (tmp_cwd / "app" / "manifest.json").write_text("{}")
        (tmp_cwd / "pyproject.toml").write_text("content")
        (tmp_cwd / "poetry.lock").write_text("content")
        (tmp_cwd / ".venv").mkdir()
        (tmp_cwd / ".idea").mkdir()

        remove_existing_starter_package()

        assert not (tmp_cwd / "app").exists()
        assert not (tmp_cwd / "pyproject.toml").exists()
        assert not (tmp_cwd / "poetry.lock").exists()
        assert not (tmp_cwd / ".venv").exists()
        assert not (tmp_cwd / ".idea").exists()

    def test_no_files_no_error(self, tmp_cwd):
        remove_existing_starter_package()


class TestGetRunConfigXmlContent:
    def test_contains_project_name(self):
        content = get_run_config_xml_content("my-project")
        assert "my-project" in content
        assert "flux_dev_tools.server.flask" in content
        assert "ProjectRunConfigurationManager" in content


class TestGetPyprojectTomlContent:
    def test_default_content(self):
        content = get_pyproject_toml_content()
        assert 'name = "my-project"' in content
        assert "developer <developer@example.com>" in content
        assert "poetry-core" in content

    def test_custom_content(self):
        content = get_pyproject_toml_content("app", "John <john@test.com>")
        assert 'name = "app"' in content
        assert "John <john@test.com>" in content


class TestCreatePyprojectToml:
    def test_creates_file(self, tmp_cwd):
        create_pyproject_toml("test-proj", "Dev <dev@test.com>")
        f = tmp_cwd / "pyproject.toml"
        assert f.exists()
        content = f.read_text()
        assert "test-proj" in content


class TestDisplayBuilds:
    def test_displays_builds(self, capsys):
        builds = [
            {"name": "build-1", "created_by": {"fullName": "Dev"}, "status": "deployed", "id": "b1"},
            {"name": "build-2", "created_by": {}, "status": "draft", "id": "b2"},
        ]
        display_builds(builds)
        output = capsys.readouterr().out
        assert "build-1" in output
        assert "build-2" in output


class TestGetDependenciesFromPyproject:
    def test_reads_dependencies(self, tmp_cwd):
        content = """[tool.poetry.dependencies]
python = "^3.10"
requests = "^2.31.0"
click = "^8.1.3"
"""
        (tmp_cwd / "pyproject.toml").write_text(content)
        deps = get_dependencies_from_pyproject(str(tmp_cwd / "pyproject.toml"))
        assert "requests" in deps
        assert "click" in deps
        assert "python" not in deps

    def test_no_section(self, tmp_cwd):
        (tmp_cwd / "pyproject.toml").write_text("[build-system]\n")
        deps = get_dependencies_from_pyproject(str(tmp_cwd / "pyproject.toml"))
        assert deps == {}


class TestCreateRequirementsFile:
    def test_creates_file(self, tmp_cwd):
        deps = {"requests": "^2.31.0", "click": "8.1.3"}
        req_file = str(tmp_cwd / "requirements.txt")
        create_requirements_file(deps, req_file)
        content = (tmp_cwd / "requirements.txt").read_text()
        assert "requests==2.31.0" in content
        assert "click==8.1.3" in content

    def test_handles_gte_constraint(self, tmp_cwd):
        deps = {"lib": ">=1.0"}
        req_file = str(tmp_cwd / "requirements.txt")
        create_requirements_file(deps, req_file)
        content = (tmp_cwd / "requirements.txt").read_text()
        assert "lib>=1.0" in content

    def test_handles_lt_constraint(self, tmp_cwd):
        deps = {"lib": "<2.0"}
        req_file = str(tmp_cwd / "requirements.txt")
        create_requirements_file(deps, req_file)
        content = (tmp_cwd / "requirements.txt").read_text()
        assert "lib,<2.0" in content


class TestInstallDependencies:
    @patch("rippling_cli.utils.build_utils.subprocess.run")
    def test_successful_install(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stdout="", stderr="")
        install_dependencies("/path/requirements.txt", "/path/target")
        mock_run.assert_called_once()
        cmd = mock_run.call_args[0][0]
        assert "pip" in cmd
        assert "/path/requirements.txt" in cmd

    @patch("rippling_cli.utils.build_utils.subprocess.run")
    def test_failed_install(self, mock_run, capsys):
        mock_run.return_value = MagicMock(returncode=1, stderr="error msg")
        install_dependencies("/path/requirements.txt", "/path/target")
        output = capsys.readouterr().out
        assert "Error" in output


class TestCreateZipFile:
    def test_creates_zip(self, tmp_cwd):
        app_dir = tmp_cwd / "app"
        app_dir.mkdir()
        (app_dir / "main.py").write_text("print('hello')")

        deps_dir = tmp_cwd / "deps"
        deps_dir.mkdir()
        (deps_dir / "lib.py").write_text("pass")

        zip_file = str(tmp_cwd / "output.zip")
        create_zip_file(str(app_dir), str(deps_dir), zip_file)

        import zipfile
        assert os.path.exists(zip_file)
        with zipfile.ZipFile(zip_file, "r") as zf:
            names = zf.namelist()
            assert len(names) >= 2


class TestUploadZipFileToS3:
    @patch("rippling_cli.utils.build_utils.APIClient")
    def test_successful_upload(self, mock_client_cls, tmp_cwd):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.NO_CONTENT
        mock_client_cls.return_value.post.return_value = mock_response

        test_file = tmp_cwd / "test.zip"
        test_file.write_text("zipdata")

        creds = _make_s3_creds()
        result = upload_zip_file_to_s3("application/zip", str(test_file), creds)
        assert result is True

    @patch("rippling_cli.utils.build_utils.APIClient")
    def test_failed_upload(self, mock_client_cls, tmp_cwd):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.FORBIDDEN
        mock_client_cls.return_value.post.return_value = mock_response

        test_file = tmp_cwd / "test.zip"
        test_file.write_text("zipdata")

        creds = _make_s3_creds()
        result = upload_zip_file_to_s3("application/zip", str(test_file), creds)
        assert result is False


class TestValidateBundle:
    @patch("rippling_cli.utils.build_utils.APIClient")
    def test_successful_validation(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {
            "validations": {
                "syntax": {
                    "is_successful": True,
                    "error_count": 0,
                    "warning_count": 0,
                    "errors": [],
                    "warnings": [],
                    "log_file_url": None,
                }
            },
            "suggested_build_name": "build-v1",
        }
        mock_client_cls.return_value.post.return_value = mock_response

        success, name, summary = validate_bundle("app", "s3://url", "token")
        assert success is True
        assert name == "build-v1"
        assert summary is not None

    @patch("rippling_cli.utils.build_utils.APIClient")
    def test_validation_failure(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.BAD_REQUEST
        mock_response.json.return_value = {
            "validations": {
                "syntax": {
                    "is_successful": False,
                    "error_count": 1,
                    "warning_count": 0,
                    "errors": [{"detail": {"message": "error"}}],
                    "warnings": [],
                    "log_file_url": None,
                }
            },
            "suggested_build_name": None,
        }
        mock_client_cls.return_value.post.return_value = mock_response

        success, name, summary = validate_bundle("app", "s3://url", "token")
        assert success is False

    @patch("rippling_cli.utils.build_utils.APIClient")
    def test_server_error(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_client_cls.return_value.post.return_value = mock_response

        success, name, summary = validate_bundle("app", "s3://url", "token")
        assert success is False
        assert name is None
        assert summary is None


class TestCreateBuild:
    @patch("rippling_cli.utils.build_utils.get_api_client_with_role_company")
    def test_successful_build(self, mock_get_client):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.CREATED
        mock_get_client.return_value.post.return_value = mock_response

        result = create_build("app", "s3://url", "build-v1", "token")
        assert result is True

    @patch("rippling_cli.utils.build_utils.get_api_client_with_role_company")
    def test_failed_build(self, mock_get_client):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.BAD_REQUEST
        mock_get_client.return_value.post.return_value = mock_response

        result = create_build("app", "s3://url", "build-v1", "token")
        assert result is False


class TestDeployBuild:
    @patch("rippling_cli.utils.build_utils.get_api_client_with_role_company")
    def test_successful_deploy(self, mock_get_client):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.ACCEPTED
        mock_get_client.return_value.post.return_value = mock_response

        result = deploy_build("app", "build-1", "token")
        assert result is True

    @patch("rippling_cli.utils.build_utils.get_api_client_with_role_company")
    def test_failed_deploy(self, mock_get_client):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.BAD_REQUEST
        mock_get_client.return_value.post.return_value = mock_response

        result = deploy_build("app", "build-1", "token")
        assert result is False


class TestPackageAndValidateBundle:
    @patch("rippling_cli.utils.build_utils.validate_bundle", return_value=(True, "build-v1", MagicMock()))
    @patch("rippling_cli.utils.build_utils.get_app_config", return_value={"name": "app"})
    @patch("rippling_cli.utils.build_utils.stop_loading_bar")
    @patch("rippling_cli.utils.build_utils.start_loading_bar", return_value=MagicMock())
    @patch("rippling_cli.utils.build_utils.start_circular_loading_bar", return_value=MagicMock())
    @patch("rippling_cli.utils.build_utils.package_and_upload_app_with_dependencies", return_value=True)
    @patch("rippling_cli.utils.build_utils.get_s3_upload_url_credentials")
    def test_successful_bundle(self, mock_creds, mock_upload, mock_circ, mock_bar, mock_stop, mock_config,
                               mock_validate):
        creds = _make_s3_creds()
        mock_creds.return_value = creds

        name, result_creds = package_and_validate_bundle("token")
        assert name == "build-v1"
        assert result_creds == creds

    @patch("rippling_cli.utils.build_utils.get_s3_upload_url_credentials", return_value=None)
    def test_no_s3_credentials(self, mock_creds):
        name, creds = package_and_validate_bundle("token")
        assert name is None
        assert creds is None

    @patch("rippling_cli.utils.build_utils.stop_loading_bar")
    @patch("rippling_cli.utils.build_utils.start_circular_loading_bar", return_value=MagicMock())
    @patch("rippling_cli.utils.build_utils.package_and_upload_app_with_dependencies", return_value=False)
    @patch("rippling_cli.utils.build_utils.get_s3_upload_url_credentials")
    def test_upload_failure(self, mock_creds, mock_upload, mock_circ, mock_stop):
        mock_creds.return_value = _make_s3_creds()
        name, creds = package_and_validate_bundle("token")
        assert name is None
        assert creds is None
