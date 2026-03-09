import threading
import time

from rippling_cli.utils.loading_bar import (
    LoadingBar,
    get_total_bar_length,
    start_circular_loading_bar,
    start_loading_bar,
    stop_loading_bar,
)


class TestLoadingBar:
    def test_default_initialization(self):
        bar = LoadingBar()
        assert bar.label is None
        assert bar.loader == "circular"
        assert bar.char == "#"
        assert bar.length == 20
        assert isinstance(bar.stop_event, threading.Event)

    def test_custom_initialization(self):
        bar = LoadingBar(label="Test", char="*", loader="bar", length=10)
        assert bar.label == "Test"
        assert bar.char == "*"
        assert bar.loader == "bar"
        assert bar.length == 10

    def test_stop_sets_event(self):
        bar = LoadingBar()
        assert not bar.stop_event.is_set()
        bar.stop()
        assert bar.stop_event.is_set()

    def test_circular_loader_runs_and_stops(self):
        bar = LoadingBar(length=3, loader="circular")
        bar.start()
        time.sleep(0.15)
        bar.stop()
        bar.join(timeout=2)
        assert not bar.is_alive()

    def test_bar_loader_runs_and_stops(self):
        bar = LoadingBar(length=3, loader="bar", label="Test")
        bar.start()
        time.sleep(0.15)
        bar.stop()
        bar.join(timeout=2)
        assert not bar.is_alive()


class TestGetTotalBarLength:
    def test_no_label(self):
        bar = LoadingBar(length=20)
        assert get_total_bar_length(bar) == 20

    def test_with_label(self):
        bar = LoadingBar(length=20, label="Test")
        assert get_total_bar_length(bar) == 20 + len("Test") + 2


class TestStartCircularLoadingBar:
    def test_starts_and_returns_bar(self):
        bar = start_circular_loading_bar(length=3)
        assert bar.is_alive()
        bar.stop()
        bar.join(timeout=2)


class TestStartLoadingBar:
    def test_starts_and_returns_bar(self):
        bar = start_loading_bar(label="Test", length=10, char="#")
        assert bar.is_alive()
        assert bar.label == "Test"
        bar.stop()
        bar.join(timeout=2)


class TestStopLoadingBar:
    def test_stops_bar(self):
        bar = start_circular_loading_bar(length=3)
        stop_loading_bar(bar)
        assert not bar.is_alive()

    def test_stops_with_message(self, capsys):
        bar = start_circular_loading_bar(length=3)
        stop_loading_bar(bar, success_message="Done!")
        output = capsys.readouterr().out
        assert "Done!" in output
