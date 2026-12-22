"""T21 tests — file open/save robustness: missing files and invalid paths are
reported on the status bar instead of raising.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _status(window: MainWindow) -> str:
    bar = window.statusBar()
    assert bar is not None
    return bar.currentMessage()


def test_open_missing_file_reports(window: MainWindow, tmp_path: Path) -> None:
    missing = tmp_path / "missing.msees"
    window.open_from(missing)
    assert "Lỗi mở" in _status(window)


def test_open_broken_json_reports(window: MainWindow, tmp_path: Path) -> None:
    broken = tmp_path / "broken.msees"
    broken.write_text("{not json", encoding="utf-8")
    window.open_from(broken)
    assert "Lỗi mở" in _status(window)


def test_open_unsupported_version_reports(window: MainWindow, tmp_path: Path) -> None:
    import json

    bad = tmp_path / "bad_version.msees"
    bad.write_text(json.dumps({"format_version": 99}), encoding="utf-8")
    window.open_from(bad)
    assert "Lỗi mở" in _status(window)


def test_save_to_missing_directory_reports(window: MainWindow, tmp_path: Path) -> None:
    target = tmp_path / "no_such_dir" / "file.msees"
    window.save_to(target)
    assert "Lỗi lưu" in _status(window)


def test_open_after_failed_open_keeps_project(window: MainWindow, tmp_path: Path) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    window.open_from(tmp_path / "missing.msees")
    # the failed open must not wipe the current project
    assert node_id in window.project.nodes
