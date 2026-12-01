"""Standalone desktop application launcher for the local DevTutor workspace.

Wraps the loopback FastAPI desk server in a dedicated native desktop window:
1. Native OS WebView window via ``pywebview`` when ``careerforge[desktop]`` is installed.
2. Isolated Chromium/Edge/Brave ``--app`` standalone window (no tabs or address bar).
3. Graceful fallback to the system browser if neither runtime is available.
"""

from __future__ import annotations

import importlib
import os
import platform
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path
from typing import Literal

AppMode = Literal["auto", "webview", "app-window", "browser"]

APP_TITLE = "DevTutor"
DEFAULT_WIDTH = 1320
DEFAULT_HEIGHT = 860
MIN_WIDTH = 900
MIN_HEIGHT = 620


def pick_loopback_port(preferred: int = 0) -> int:
    """Return ``preferred`` if nonzero, else allocate a free loopback TCP port."""
    if preferred > 0:
        return preferred
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def find_chromium_app_binary() -> str | None:
    """Locate a Chromium-family browser supporting standalone ``--app`` windows."""
    system = platform.system()
    candidates: list[str] = []
    if system == "Windows":
        roots = [
            os.environ.get("PROGRAMFILES", r"C:\Program Files"),
            os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"),
            os.environ.get("LOCALAPPDATA", ""),
        ]
        relatives = [
            r"Microsoft\Edge\Application\msedge.exe",
            r"Google\Chrome\Application\chrome.exe",
            r"BraveSoftware\Brave-Browser\Application\brave.exe",
        ]
        for root in roots:
            if not root:
                continue
            for rel in relatives:
                candidate = Path(root) / rel
                if candidate.is_file():
                    return str(candidate)
        candidates = ["msedge", "chrome", "brave"]
    elif system == "Darwin":
        mac_apps = [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            "/Applications/Chromium.app/Contents/MacOS/Chromium",
        ]
        for app_path in mac_apps:
            if Path(app_path).is_file():
                return app_path
        candidates = ["google-chrome", "chromium", "microsoft-edge", "brave-browser"]
    else:
        candidates = [
            "chromium",
            "chromium-browser",
            "google-chrome",
            "google-chrome-stable",
            "microsoft-edge",
            "microsoft-edge-stable",
            "brave-browser",
        ]

    for name in candidates:
        found = shutil.which(name)
        if found:
            return found
    return None


def wait_for_server(url: str, timeout: float = 15.0) -> bool:
    """Wait until the loopback server responds with HTTP 200."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with opener.open(url, timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.1)
    return False


def has_pywebview() -> bool:
    try:
        importlib.import_module("webview")
    except ImportError:
        return False
    return True


def resolve_mode(mode: AppMode) -> Literal["webview", "app-window", "browser"]:
    if mode == "webview":
        if not has_pywebview():
            raise RuntimeError(
                "未安装 pywebview。请运行 `pip install -e '.[desktop]'` 或使用 `--mode auto`。"
            )
        return "webview"
    if mode == "app-window":
        if not find_chromium_app_binary():
            raise RuntimeError("未检测到支持 --app 独立窗口的 Chrome / Edge / Chromium 浏览器。")
        return "app-window"
    if mode == "browser":
        return "browser"
    if has_pywebview():
        return "webview"
    if find_chromium_app_binary():
        return "app-window"
    return "browser"


def install_desktop_shortcut(target_dir: Path | None = None) -> Path:
    """Create a native OS application launcher entry for DevTutor."""
    icon_path = Path(__file__).parent / "web" / "desk-512.png"
    exe = shutil.which("careerforge")
    exec_cmd = f'"{exe}" app' if exe else f'"{sys.executable}" -m careerforge.cli.main app'
    system = platform.system()

    if system == "Linux":
        apps_dir = target_dir or (Path.home() / ".local" / "share" / "applications")
        apps_dir.mkdir(parents=True, exist_ok=True)
        entry = apps_dir / "devtutor.desktop"
        entry.write_text(
            "\n".join(
                [
                    "[Desktop Entry]",
                    "Type=Application",
                    f"Name={APP_TITLE}",
                    "Comment=Evidence-grounded source code learning workbench",
                    f"Exec={exec_cmd}",
                    f"Icon={icon_path}",
                    "Terminal=false",
                    "Categories=Development;Education;",
                    "StartupWMClass=DevTutor",
                    "",
                ]
            ),
            encoding="utf-8",
        )
        entry.chmod(0o755)
        return entry

    if system == "Darwin":
        apps_dir = target_dir or (Path.home() / "Applications")
        apps_dir.mkdir(parents=True, exist_ok=True)
        launcher = apps_dir / "DevTutor.command"
        launcher.write_text(f"#!/bin/sh\nexec {exec_cmd}\n", encoding="utf-8")
        launcher.chmod(0o755)
        return launcher

    win_dir = target_dir or (Path.home() / "Desktop")
    win_dir.mkdir(parents=True, exist_ok=True)
    launcher = win_dir / "DevTutor.cmd"
    launcher.write_text(f'@echo off\r\nstart "" /B {exec_cmd}\r\n', encoding="utf-8")
    return launcher


def launch_desktop_app(
    app,
    *,
    state_dir: Path,
    port: int = 0,
    mode: AppMode = "auto",
) -> None:
    """Start the local FastAPI server and attach a standalone desktop window."""
    import uvicorn

    chosen_port = pick_loopback_port(port)
    chosen_mode = resolve_mode(mode)
    base_url = f"http://127.0.0.1:{chosen_port}"
    start_url = f"{base_url}/#chat"

    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=chosen_port,
        log_level="warning",
        access_log=False,
    )
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, name="devtutor-desk-server", daemon=True)
    thread.start()

    if not wait_for_server(base_url, timeout=15.0):
        server.should_exit = True
        thread.join(timeout=5.0)
        raise RuntimeError(f"DevTutor 本地服务启动超时：{base_url}")

    try:
        if chosen_mode == "webview":
            webview = importlib.import_module("webview")

            webview.create_window(
                APP_TITLE,
                start_url,
                width=DEFAULT_WIDTH,
                height=DEFAULT_HEIGHT,
                min_size=(MIN_WIDTH, MIN_HEIGHT),
                background_color="#F7F6F2",
            )
            webview.start()
        elif chosen_mode == "app-window":
            binary = find_chromium_app_binary()
            assert binary is not None
            profile_dir = state_dir / "desktop-app-profile"
            profile_dir.mkdir(parents=True, exist_ok=True)
            cmd = [
                binary,
                f"--app={start_url}",
                f"--user-data-dir={profile_dir}",
                f"--window-size={DEFAULT_WIDTH},{DEFAULT_HEIGHT}",
                "--class=DevTutor",
                "--no-first-run",
                "--no-default-browser-check",
            ]
            proc = subprocess.Popen(cmd)
            proc.wait()
        else:
            webbrowser.open(start_url)
            while thread.is_alive():
                time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.should_exit = True
        thread.join(timeout=5.0)
