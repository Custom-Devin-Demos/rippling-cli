from http import HTTPStatus
from unittest.mock import MagicMock, patch

from rippling_cli.utils.login_utils import (
    get_account_info,
    get_api_client_with_role_company,
    get_current_role_name_and_email,
    get_employee_details,
    get_role_and_company_id,
)


class TestGetAccountInfo:
    @patch("rippling_cli.utils.login_utils.APIClient")
    def test_success(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = [{"id": "role-1", "company": {"_id": {"$oid": "comp-1"}}}]
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_account_info("token")
        assert result == [{"id": "role-1", "company": {"_id": {"$oid": "comp-1"}}}]

    @patch("rippling_cli.utils.login_utils.APIClient")
    def test_failure(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.UNAUTHORIZED
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_account_info("token")
        assert result == {}


class TestGetEmployeeDetails:
    @patch("rippling_cli.utils.login_utils.APIClient")
    def test_success(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"fullName": "Test User", "workEmail": "test@example.com"}
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_employee_details("role-1", "token")
        assert result["fullName"] == "Test User"

    @patch("rippling_cli.utils.login_utils.APIClient")
    def test_failure(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.NOT_FOUND
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_employee_details("role-1", "token")
        assert result == {}


class TestGetCurrentRoleNameAndEmail:
    @patch("rippling_cli.utils.login_utils.get_employee_details")
    @patch("rippling_cli.utils.login_utils.get_account_info")
    def test_success(self, mock_info, mock_details):
        mock_info.return_value = [{"id": "role-1"}]
        mock_details.return_value = {"fullName": "Dev", "workEmail": "dev@test.com"}

        name, email = get_current_role_name_and_email("token")
        assert name == "Dev"
        assert email == "dev@test.com"

    @patch("rippling_cli.utils.login_utils.get_account_info", return_value={})
    def test_no_account_info(self, mock_info):
        name, email = get_current_role_name_and_email("token")
        assert name is None
        assert email is None


class TestGetRoleAndCompanyId:
    @patch("rippling_cli.utils.login_utils.get_account_info")
    def test_success(self, mock_info):
        mock_info.return_value = [{"id": "role-1", "company": {"_id": {"$oid": "comp-1"}}}]
        role, company = get_role_and_company_id("token")
        assert role == "role-1"
        assert company == "comp-1"

    @patch("rippling_cli.utils.login_utils.get_account_info", return_value={})
    def test_no_account_info(self, mock_info):
        role, company = get_role_and_company_id("token")
        assert role is None
        assert company is None


class TestGetApiClientWithRoleCompany:
    @patch("rippling_cli.utils.login_utils.get_role_and_company_id", return_value=("role-1", "comp-1"))
    def test_success(self, mock_ids):
        client = get_api_client_with_role_company("token")
        assert client is not None
        assert client.headers["role"] == "role-1"
        assert client.headers["company"] == "comp-1"

    @patch("rippling_cli.utils.login_utils.get_role_and_company_id", return_value=(None, None))
    def test_returns_none(self, mock_ids):
        client = get_api_client_with_role_company("token")
        assert client is None
