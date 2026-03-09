import zipfile
from unittest.mock import MagicMock, patch

import pytest

from rippling_cli.exceptions.build_exceptions import DirectoryCreationFailed
from rippling_cli.utils.file_utils import (
    create_directory_inside_path,
    delete_zip_file,
    download_file_using_url,
    extract_zip_to_current_cwd,
)


class TestCreateDirectoryInsidePath:
    def test_creates_directory(self, tmp_path):
        create_directory_inside_path(str(tmp_path), "new_dir")
        assert (tmp_path / "new_dir").exists()

    def test_existing_directory_no_error(self, tmp_path):
        (tmp_path / "existing").mkdir()
        create_directory_inside_path(str(tmp_path), "existing")
        assert (tmp_path / "existing").exists()

    @patch("rippling_cli.utils.file_utils.os.mkdir", side_effect=PermissionError)
    def test_permission_error_raises(self, mock_mkdir):
        with pytest.raises(DirectoryCreationFailed):
            create_directory_inside_path("/tmp", "forbidden")


class TestExtractZipToCurrentCwd:
    def test_extracts_zip(self, tmp_cwd):
        # Create a test zip file
        zip_path = tmp_cwd / "test.zip"
        with zipfile.ZipFile(str(zip_path), "w") as zf:
            zf.writestr("hello.txt", "world")

        extract_zip_to_current_cwd("test.zip")
        assert (tmp_cwd / "hello.txt").exists()
        assert not zip_path.exists()  # zip should be deleted

    def test_non_zip_file_still_deletes(self, tmp_cwd):
        file_path = tmp_cwd / "test.tar.gz"
        file_path.write_text("not a zip")
        extract_zip_to_current_cwd("test.tar.gz")
        assert not file_path.exists()


class TestDownloadFileUsingUrl:
    @patch("rippling_cli.utils.file_utils.requests.get")
    def test_successful_download(self, mock_get, tmp_cwd):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.iter_content.return_value = [b"file content"]
        mock_get.return_value = mock_response

        result = download_file_using_url("https://example.com/file.zip", "file.zip")
        assert result is True
        assert (tmp_cwd / "file.zip").exists()

    @patch("rippling_cli.utils.file_utils.requests.get")
    def test_failed_download_status(self, mock_get, tmp_cwd):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        result = download_file_using_url("https://example.com/file.zip", "file.zip")
        assert result is False

    @patch("rippling_cli.utils.file_utils.requests.get", side_effect=Exception("Network error"))
    def test_exception_returns_false(self, mock_get, tmp_cwd):
        result = download_file_using_url("https://example.com/file.zip", "file.zip")
        assert result is False

    @patch("rippling_cli.utils.file_utils.requests.get")
    def test_uses_url_filename_if_none(self, mock_get, tmp_cwd):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.iter_content.return_value = [b"content"]
        mock_get.return_value = mock_response

        result = download_file_using_url("https://example.com/path/myfile.zip")
        assert result is True
        assert (tmp_cwd / "myfile.zip").exists()


class TestDeleteZipFile:
    def test_deletes_existing_file(self, tmp_path):
        f = tmp_path / "test.zip"
        f.write_text("zip")
        delete_zip_file(str(f))
        assert not f.exists()

    def test_no_error_missing_file(self, tmp_path):
        delete_zip_file(str(tmp_path / "nonexistent.zip"))
