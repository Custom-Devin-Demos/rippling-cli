from unittest.mock import MagicMock, patch

from rippling_cli.utils.pagination_utils import paginate_data


class TestPaginateData:
    @patch("rippling_cli.utils.pagination_utils.APIClient")
    def test_displays_single_page(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.find_paginated.return_value = iter([[{"id": 1}, {"id": 2}]])

        display_fn = MagicMock()
        paginate_data("/endpoint", "token", display_fn)
        display_fn.assert_called_once_with([{"id": 1}, {"id": 2}])

    @patch("rippling_cli.utils.pagination_utils.click.confirm", return_value=True)
    @patch("rippling_cli.utils.pagination_utils.APIClient")
    def test_paginates_with_confirm(self, mock_client_cls, mock_confirm):
        page1 = [{"id": i} for i in range(10)]
        page2 = [{"id": 10 + i} for i in range(5)]
        mock_client = mock_client_cls.return_value
        mock_client.find_paginated.return_value = iter([page1, page2])

        display_fn = MagicMock()
        paginate_data("/endpoint", "token", display_fn)
        assert display_fn.call_count == 2

    @patch("rippling_cli.utils.pagination_utils.click.confirm", return_value=False)
    @patch("rippling_cli.utils.pagination_utils.APIClient")
    def test_stops_on_no_confirm(self, mock_client_cls, mock_confirm):
        page1 = [{"id": i} for i in range(10)]
        page2 = [{"id": 10}]
        mock_client = mock_client_cls.return_value
        mock_client.find_paginated.return_value = iter([page1, page2])

        display_fn = MagicMock()
        paginate_data("/endpoint", "token", display_fn)
        assert display_fn.call_count == 1

    @patch("rippling_cli.utils.pagination_utils.APIClient")
    def test_empty_page_breaks(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.find_paginated.return_value = iter([[]])

        display_fn = MagicMock()
        paginate_data("/endpoint", "token", display_fn)
        display_fn.assert_not_called()

    @patch("rippling_cli.utils.pagination_utils.APIClient")
    def test_passes_data_and_search_query(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.find_paginated.return_value = iter([])

        display_fn = MagicMock()
        paginate_data("/endpoint", "token", display_fn, data={"app_name": "test"}, search_query="query")
        mock_client.find_paginated.assert_called_once_with(
            "/endpoint", data={"app_name": "test"}, search_query="query"
        )
