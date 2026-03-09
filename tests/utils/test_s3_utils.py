from http import HTTPStatus
from unittest.mock import MagicMock, patch

from rippling_cli.utils.s3_utils import get_s3_upload_url_credentials


class TestGetS3UploadUrlCredentials:
    @patch("rippling_cli.utils.s3_utils.get_api_client_with_role_company")
    def test_success(self, mock_get_client):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {
            "data": {
                "url": "https://s3.example.com",
                "fields": {
                    "key": "uploads/file.zip",
                    "policy": "base64policy",
                    "x-amz-algorithm": "AWS4-HMAC-SHA256",
                    "x-amz-credential": "AKIA.../s3/aws4_request",
                    "x-amz-date": "20240101T000000Z",
                    "x-amz-security-token": "security-token",
                    "x-amz-signature": "signature",
                },
                "finalUrl": {"url": "https://s3.example.com/builds/file.zip"},
            }
        }
        mock_get_client.return_value.get.return_value = mock_response

        result = get_s3_upload_url_credentials("application/zip", "MODULE", "token")
        assert result is not None
        assert result.url == "https://s3.example.com"
        assert result.key == "uploads/file.zip"
        assert result.s3_build_url == "https://s3.example.com/builds/file.zip"
        assert result.x_amz_algorithm == "AWS4-HMAC-SHA256"

    @patch("rippling_cli.utils.s3_utils.get_api_client_with_role_company")
    def test_failure(self, mock_get_client):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.FORBIDDEN
        mock_get_client.return_value.get.return_value = mock_response

        result = get_s3_upload_url_credentials("application/zip", "MODULE", "token")
        assert result is None
