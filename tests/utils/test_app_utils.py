from http import HTTPStatus
from unittest.mock import MagicMock, patch

from rippling_cli.utils.app_utils import (
    delete_app_install_for_app,
    display_apps,
    get_app_install,
    get_app_install_by_app_id,
    get_app_install_by_spoke_handle_and_company,
    get_spoke_handle_and_company_for_app,
    get_starter_package_for_app,
    install_app_for_company,
)


class TestGetStarterPackageForApp:
    @patch("rippling_cli.utils.app_utils.get_app_config", return_value={"name": "my-app"})
    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_success(self, mock_client_cls, mock_config):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"link": "https://s3.example.com/pkg.zip"}
        mock_client_cls.return_value.post.return_value = mock_response

        result = get_starter_package_for_app("token")
        assert result == "https://s3.example.com/pkg.zip"

    @patch("rippling_cli.utils.app_utils.get_app_config", return_value={"name": "my-app"})
    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_failure(self, mock_client_cls, mock_config):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_client_cls.return_value.post.return_value = mock_response

        result = get_starter_package_for_app("token")
        assert result is None


class TestDisplayApps:
    def test_displays_apps(self, capsys):
        apps = [
            {"displayName": "App One", "id": "1"},
            {"displayName": "App Two", "id": "2"},
        ]
        display_apps(apps)
        output = capsys.readouterr().out
        assert "App One (1)" in output
        assert "App Two (2)" in output


class TestGetAppInstallBySpokeHandleAndCompany:
    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_success(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = [{"id": "install-1"}]
        mock_client_cls.return_value.post.return_value = mock_response

        result = get_app_install_by_spoke_handle_and_company("spoke", "company", "token")
        assert result == {"id": "install-1"}

    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_returns_none_on_error(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_response.json.return_value = []
        mock_client_cls.return_value.post.return_value = mock_response

        result = get_app_install_by_spoke_handle_and_company("spoke", "company", "token")
        assert result is None

    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_returns_none_on_empty(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = []
        mock_client_cls.return_value.post.return_value = mock_response

        result = get_app_install_by_spoke_handle_and_company("spoke", "company", "token")
        assert result is None


class TestGetSpokeHandleAndCompanyForApp:
    @patch("rippling_cli.utils.app_utils.get_data_by_id")
    def test_success(self, mock_get):
        mock_get.return_value = {"spoke": {"handle": "my-spoke", "company": "comp-1"}}
        result = get_spoke_handle_and_company_for_app("app-1", "token")
        assert result == ("my-spoke", "comp-1")

    @patch("rippling_cli.utils.app_utils.get_data_by_id", return_value=None)
    def test_returns_none_on_failure(self, mock_get):
        result = get_spoke_handle_and_company_for_app("app-1", "token")
        assert result is None


class TestGetAppInstallByAppId:
    @patch("rippling_cli.utils.app_utils.get_app_install_by_spoke_handle_and_company")
    @patch("rippling_cli.utils.app_utils.get_spoke_handle_and_company_for_app", return_value=("spoke", "company"))
    def test_success(self, mock_spoke, mock_install):
        mock_install.return_value = {"id": "install-1"}
        result = get_app_install_by_app_id("app-1", "token")
        assert result == {"id": "install-1"}

    @patch("rippling_cli.utils.app_utils.get_spoke_handle_and_company_for_app", return_value=(None, None))
    def test_returns_none_when_no_spoke(self, mock_spoke):
        result = get_app_install_by_app_id("app-1", "token")
        assert result is None


class TestDeleteAppInstallForApp:
    @patch("rippling_cli.utils.app_utils.delete_data_by_id", return_value=(True, None))
    @patch(
        "rippling_cli.utils.app_utils.get_app_install_by_spoke_handle_and_company",
        return_value={"id": "install-1"},
    )
    def test_success(self, mock_install, mock_delete):
        result = delete_app_install_for_app("spoke", "company", "token")
        assert result is True

    @patch(
        "rippling_cli.utils.app_utils.get_app_install_by_spoke_handle_and_company",
        return_value=None,
    )
    def test_returns_none_when_no_install(self, mock_install):
        result = delete_app_install_for_app("spoke", "company", "token")
        assert result is None


class TestInstallAppForCompany:
    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_successful_install(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {
            "message": "App my-app has installation steps in UI",
            "installation_url": "/install/my-app",
        }
        mock_client_cls.return_value.post.return_value = mock_response

        resp, continue_install = install_app_for_company("my-app", "token")
        assert continue_install is True
        assert resp["installation_url"] == "/install/my-app"

    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_bad_request_returns_json(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.BAD_REQUEST
        mock_response.json.return_value = {"message": "Already installed"}
        mock_client_cls.return_value.post.return_value = mock_response

        resp, continue_install = install_app_for_company("my-app", "token")
        assert continue_install is False
        assert resp["message"] == "Already installed"

    @patch("rippling_cli.utils.app_utils.APIClient")
    def test_server_error(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_client_cls.return_value.post.return_value = mock_response

        resp, continue_install = install_app_for_company("my-app", "token")
        assert resp is None
        assert continue_install is False


class TestGetAppInstall:
    @patch("rippling_cli.utils.app_utils.get_app_install_by_app_id", return_value={"id": "install-1"})
    @patch(
        "rippling_cli.utils.app_utils.get_app_config",
        return_value={"id": "app-1", "displayName": "App", "name": "app"},
    )
    def test_returns_install(self, mock_config, mock_install):
        result = get_app_install("token")
        assert result == {"id": "install-1"}

    @patch("rippling_cli.utils.app_utils.get_app_config", return_value={})
    def test_returns_none_when_no_config(self, mock_config):
        result = get_app_install("token")
        assert result is None
