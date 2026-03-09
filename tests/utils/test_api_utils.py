from http import HTTPStatus
from unittest.mock import MagicMock, patch

from rippling_cli.utils.api_utils import delete_data_by_id, get_data_by_id


class TestGetDataById:
    @patch("rippling_cli.utils.api_utils.APIClient")
    def test_returns_data_on_success(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = [{"id": "123", "name": "test"}]
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_data_by_id("token", "/endpoint/123")
        assert result == [{"id": "123", "name": "test"}]

    @patch("rippling_cli.utils.api_utils.APIClient")
    def test_returns_none_on_error(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.NOT_FOUND
        mock_response.json.return_value = []
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_data_by_id("token", "/endpoint/999")
        assert result is None

    @patch("rippling_cli.utils.api_utils.APIClient")
    def test_returns_none_on_empty_list(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = []
        mock_client_cls.return_value.get.return_value = mock_response

        result = get_data_by_id("token", "/endpoint/123")
        assert result is None


class TestDeleteDataById:
    @patch("rippling_cli.utils.api_utils.APIClient")
    def test_successful_delete(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_client_cls.return_value.delete.return_value = mock_response

        success, message = delete_data_by_id("token", "/endpoint/123")
        assert success is True
        assert message is None

    @patch("rippling_cli.utils.api_utils.APIClient")
    def test_bad_request_returns_message(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.BAD_REQUEST
        mock_response.json.return_value = {"message": "Cannot delete"}
        mock_client_cls.return_value.delete.return_value = mock_response

        success, message = delete_data_by_id("token", "/endpoint/123")
        assert success is False
        assert message == "Cannot delete"

    @patch("rippling_cli.utils.api_utils.APIClient")
    def test_server_error(self, mock_client_cls):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_client_cls.return_value.delete.return_value = mock_response

        success, message = delete_data_by_id("token", "/endpoint/123")
        assert success is False
        assert message is None
