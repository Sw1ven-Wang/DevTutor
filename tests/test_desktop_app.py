"""Tests for the standalone DevTutor desktop application wrapper."""

from __future__ import annotations

import platform
from pathlib import Path

import pytest

from careerforge import desktop_app


def test_pick_loopback_port_allocates_ephemeral_and_preserves_explicit():
    assert desktop_app.pick_loopback_port(8123) == 8123
    port = desktop_app.pick_loopback_port(0)
    assert 1024 <= port <= 65535


def test_resolve_mode_auto_prefers_webview_then_app_window_then_browser(monkeypatch):
    monkeypatch.setattr(desktop_app, "has_pywebview", lambda: True)
    monkeypatch.setattr(desktop_app, "find_chromium_app_binary", lambda: "/usr/bin/chromium")
    assert desktop_app.resolve_mode("auto") == "webview"

    monkeypatch.setattr(desktop_app, "has_pywebview", lambda: False)
    assert desktop_app.resolve_mode("auto") == "app-window"

    monkeypatch.setattr(desktop_app, "find_chromium_app_binary", lambda: None)
    assert desktop_app.resolve_mode("auto") == "browser"


def test_resolve_mode_explicit_raises_when_runtime_missing(monkeypatch):
    monkeypatch.setattr(desktop_app, "has_pywebview", lambda: False)
    monkeypatch.setattr(desktop_app, "find_chromium_app_binary", lambda: None)
    with pytest.raises(RuntimeError):
        desktop_app.resolve_mode("webview")
    with pytest.raises(RuntimeError):
        desktop_app.resolve_mode("app-window")


def test_install_desktop_shortcut_writes_os_launcher(tmp_path: Path):
    created = desktop_app.install_desktop_shortcut(target_dir=tmp_path)
    assert created.is_file()
    content = created.read_text(encoding="utf-8")
    assert "app" in content
    if platform.system() == "Linux":
        assert created.name == "devtutor.desktop"
        assert "StartupWMClass=DevTutor" in content
        assert "desk-512.png" in content
