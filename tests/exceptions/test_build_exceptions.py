import pytest

from rippling_cli.exceptions.build_exceptions import DirectoryCreationFailed, PythonCreationFailed


class TestPythonCreationFailed:
    def test_default_message(self):
        exc = PythonCreationFailed()
        assert "Failed to install Python" in str(exc)
        assert exc.message == "Failed to install Python. Please install Python manually."

    def test_custom_message(self):
        exc = PythonCreationFailed("Custom error")
        assert str(exc) == "Custom error"

    def test_is_exception(self):
        with pytest.raises(PythonCreationFailed):
            raise PythonCreationFailed()


class TestDirectoryCreationFailed:
    def test_default_message(self):
        exc = DirectoryCreationFailed()
        assert "Failed to create directory" in str(exc)
        assert exc.message == "Failed to create directory."

    def test_custom_message(self):
        exc = DirectoryCreationFailed("Custom dir error")
        assert str(exc) == "Custom dir error"

    def test_is_exception(self):
        with pytest.raises(DirectoryCreationFailed):
            raise DirectoryCreationFailed()
