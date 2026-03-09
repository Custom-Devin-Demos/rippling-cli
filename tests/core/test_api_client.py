from http import HTTPStatus
from unittest.mock import MagicMock, patch

from rippling_cli.core.api_client import APIClient


class TestAPIClientInit:
    def test_default_headers(self):
        client = APIClient(base_url="https://example.com")
        assert client.base_url == "https://example.com"
        assert client.headers == {}

    def test_custom_headers(self):
        headers = {"Authorization": "Bearer token"}
        client = APIClient(base_url="https://example.com", headers=headers)
        assert client.headers == headers


class TestAPIClientMakeRequest:
    @patch("rippling_cli.core.api_client.requests.request")
    def test_make_request_constructs_url(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com/api")
        client.make_request("GET", "/endpoint")
        mock_request.assert_called_once_with(
            "GET", "https://example.com/api/endpoint",
            params=None, json=None, data=None, headers={},
            stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_make_request_strips_slashes(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com/api/")
        client.make_request("GET", "/endpoint")
        mock_request.assert_called_once_with(
            "GET", "https://example.com/api/endpoint",
            params=None, json=None, data=None, headers={},
            stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_make_request_with_params(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com")
        client.make_request("POST", "/data", json={"key": "value"}, params={"q": "test"})
        mock_request.assert_called_once_with(
            "POST", "https://example.com/data",
            params={"q": "test"}, json={"key": "value"}, data=None,
            headers={}, stream=False, files=None,
        )


class TestAPIClientHTTPMethods:
    @patch("rippling_cli.core.api_client.requests.request")
    def test_get(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com")
        client.get("/items", params={"page": 1})
        mock_request.assert_called_once_with(
            "GET", "https://example.com/items",
            params={"page": 1}, json=None, data=None,
            headers={}, stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_get_stream(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com")
        client.get("/items", stream=True)
        mock_request.assert_called_once_with(
            "GET", "https://example.com/items",
            params=None, json=None, data=None,
            headers={}, stream=True, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_post(self, mock_request):
        mock_request.return_value = MagicMock(status_code=201)
        client = APIClient(base_url="https://example.com")
        client.post("/items", json={"name": "test"})
        mock_request.assert_called_once_with(
            "POST", "https://example.com/items",
            params=None, json={"name": "test"}, data=None,
            headers={}, stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_post_with_data(self, mock_request):
        mock_request.return_value = MagicMock(status_code=201)
        client = APIClient(base_url="https://example.com")
        client.post("/items", data={"name": "test"})
        mock_request.assert_called_once_with(
            "POST", "https://example.com/items",
            params=None, json=None, data={"name": "test"},
            headers={}, stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_post_with_files(self, mock_request):
        mock_request.return_value = MagicMock(status_code=201)
        client = APIClient(base_url="https://example.com")
        files = {"file": b"data"}
        client.post("/upload", files=files)
        mock_request.assert_called_once_with(
            "POST", "https://example.com/upload",
            params=None, json=None, data=None,
            headers={}, stream=False, files=files,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_put(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com")
        client.put("/items/1", data={"name": "updated"})
        mock_request.assert_called_once_with(
            "PUT", "https://example.com/items/1",
            params=None, json=None, data={"name": "updated"},
            headers={}, stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_delete(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com")
        client.delete("/items/1")
        mock_request.assert_called_once_with(
            "DELETE", "https://example.com/items/1",
            params=None, json=None, data=None,
            headers={}, stream=False, files=None,
        )

    @patch("rippling_cli.core.api_client.requests.request")
    def test_delete_with_params(self, mock_request):
        mock_request.return_value = MagicMock(status_code=200)
        client = APIClient(base_url="https://example.com")
        client.delete("/items/1", params={"force": True})
        mock_request.assert_called_once_with(
            "DELETE", "https://example.com/items/1",
            params={"force": True}, json=None, data=None,
            headers={}, stream=False, files=None,
        )


class TestAPIClientFindPaginated:
    @patch("rippling_cli.core.api_client.requests.request")
    def test_single_page(self, mock_request):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {
            "cursor": None,
            "data": [{"id": 1}, {"id": 2}],
        }
        mock_request.return_value = mock_response

        client = APIClient(base_url="https://example.com")
        pages = list(client.find_paginated("/items"))
        assert len(pages) == 1
        assert pages[0] == [{"id": 1}, {"id": 2}]

    @patch("rippling_cli.core.api_client.requests.request")
    def test_multiple_pages(self, mock_request):
        response1 = MagicMock()
        response1.status_code = HTTPStatus.OK
        response1.json.return_value = {"cursor": "abc", "data": [{"id": 1}]}

        response2 = MagicMock()
        response2.status_code = HTTPStatus.OK
        response2.json.return_value = {"cursor": None, "data": [{"id": 2}]}

        mock_request.side_effect = [response1, response2]

        client = APIClient(base_url="https://example.com")
        pages = list(client.find_paginated("/items"))
        assert len(pages) == 2
        assert pages[0] == [{"id": 1}]
        assert pages[1] == [{"id": 2}]

    @patch("rippling_cli.core.api_client.requests.request")
    def test_error_response_breaks(self, mock_request):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.INTERNAL_SERVER_ERROR
        mock_request.return_value = mock_response

        client = APIClient(base_url="https://example.com")
        pages = list(client.find_paginated("/items"))
        assert len(pages) == 0

    @patch("rippling_cli.core.api_client.requests.request")
    def test_search_query_param(self, mock_request):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"cursor": None, "data": []}
        mock_request.return_value = mock_response

        client = APIClient(base_url="https://example.com")
        list(client.find_paginated("/items", search_query="test"))
        call_kwargs = mock_request.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert payload["paginationParams"]["searchQuery"] == "test"

    @patch("rippling_cli.core.api_client.requests.request")
    def test_custom_page_size(self, mock_request):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"cursor": None, "data": []}
        mock_request.return_value = mock_response

        client = APIClient(base_url="https://example.com")
        list(client.find_paginated("/items", page_size=25))
        call_kwargs = mock_request.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert payload["pageSize"] == 25

    @patch("rippling_cli.core.api_client.requests.request")
    def test_additional_data_merged(self, mock_request):
        mock_response = MagicMock()
        mock_response.status_code = HTTPStatus.OK
        mock_response.json.return_value = {"cursor": None, "data": []}
        mock_request.return_value = mock_response

        client = APIClient(base_url="https://example.com")
        list(client.find_paginated("/items", data={"app_name": "test"}))
        call_kwargs = mock_request.call_args
        payload = call_kwargs.kwargs.get("json") or call_kwargs[1].get("json")
        assert payload["app_name"] == "test"
