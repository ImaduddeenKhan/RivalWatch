#!/usr/bin/env python3
"""
RivalWatch — One-Command Local Launcher (No Docker Required)

Works on Windows, macOS, and Linux with only Python 3.11+ and Node.js 20+.
Automatically prepares .env, Python venv, Playwright Chromium, and dashboard
dependencies on first run, then launches both servers together.
"""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT / "backend"
DASHBOARD_DIR = ROOT / "dashboard"
IS_WINDOWS = os.name == "nt"


def venv_python() -> Path:
    if IS_WINDOWS:
        return BACKEND_DIR / ".venv" / "Scripts" / "python.exe"
    return BACKEND_DIR / ".venv" / "bin" / "python"


def log(prefix: str, message: str) -> None:
    print(f"[{prefix}] {message}", flush=True)


def check_prerequisites() -> str:
    if sys.version_info < (3, 11):
        sys.exit(
            f"ERROR: Python 3.11+ is required (found {sys.version.split()[0]}). "
            "Install from https://python.org/downloads/"
        )

    npm_cmd = shutil.which("npm.cmd" if IS_WINDOWS else "npm") or shutil.which("npm")
    if not npm_cmd:
        sys.exit(
            "ERROR: Node.js / npm is not installed or not on PATH. "
            "Install Node.js 20+ from https://nodejs.org/"
        )
    return npm_cmd


def ensure_env_file() -> None:
    env_file = ROOT / ".env"
    example_file = ROOT / ".env.example"
    if not env_file.exists() and example_file.exists():
        shutil.copyfile(example_file, env_file)
        log("setup", "Created .env from .env.example.")
        log(
            "setup",
            "Tip: RivalWatch works immediately in diff-fallback mode. "
            "Add an AI API key to .env anytime to unlock AI summaries & chat.",
        )


def ensure_backend(skip_install: bool) -> Path:
    py = venv_python()
    if not py.exists():
        log("setup", "Creating backend virtual environment (.venv)...")
        subprocess.check_call([sys.executable, "-m", "venv", str(BACKEND_DIR / ".venv")])

    if not skip_install:
        marker = BACKEND_DIR / ".venv" / ".rivalwatch_installed"
        req_file = BACKEND_DIR / "requirements.txt"
        needs_install = not marker.exists() or req_file.stat().st_mtime > marker.stat().st_mtime
        if needs_install:
            log("setup", "Installing backend Python dependencies (first run may take a minute)...")
            subprocess.check_call([str(py), "-m", "pip", "install", "-r", str(req_file)])
            log("setup", "Ensuring Playwright Chromium browser is installed...")
            subprocess.check_call([str(py), "-m", "playwright", "install", "chromium"])
            marker.write_text("ok\n", encoding="utf-8")

    return py


def ensure_dashboard(npm_cmd: str, skip_install: bool) -> None:
    if not skip_install and not (DASHBOARD_DIR / "node_modules").exists():
        log("setup", "Installing dashboard npm packages...")
        subprocess.check_call([npm_cmd, "install"], cwd=DASHBOARD_DIR)


def stream_output(name: str, pipe) -> None:
    try:
        for line in iter(pipe.readline, ""):
            if line:
                print(f"[{name}] {line}", end="", flush=True)
    finally:
        pipe.close()


def wait_for_url(url: str, timeout_s: int = 60) -> bool:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if 200 <= resp.status < 500:
                    return True
        except Exception:
            time.sleep(0.75)
    return False


def terminate_process(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is not None:
        return
    try:
        if IS_WINDOWS:
            subprocess.call(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        else:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
            proc.wait(timeout=5)
    except Exception:
        try:
            proc.kill()
        except Exception:
            pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Start RivalWatch locally without Docker")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open browser")
    parser.add_argument("--skip-install", action="store_true", help="Skip dependency checks")
    args = parser.parse_args()

    print("\n  RivalWatch — Local Launcher (No Docker)")
    print("  =======================================\n")

    npm_cmd = check_prerequisites()
    ensure_env_file()
    py = ensure_backend(skip_install=args.skip_install)
    ensure_dashboard(npm_cmd=npm_cmd, skip_install=args.skip_install)

    env = os.environ.copy()
    env.setdefault("PYTHONUNBUFFERED", "1")
    env.setdefault("NEXT_PUBLIC_API_URL", "http://localhost:8000")

    popen_kwargs: dict = {
        "stdout": subprocess.PIPE,
        "stderr": subprocess.STDOUT,
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "env": env,
    }
    if not IS_WINDOWS:
        popen_kwargs["preexec_fn"] = os.setsid

    log("start", "Launching FastAPI backend on http://localhost:8000 ...")
    backend_proc = subprocess.Popen(
        [str(py), "-m", "uvicorn", "app.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000"],
        cwd=BACKEND_DIR,
        **popen_kwargs,
    )

    log("start", "Launching Next.js dashboard on http://localhost:3000 ...")
    dashboard_proc = subprocess.Popen(
        [npm_cmd, "run", "dev"],
        cwd=DASHBOARD_DIR,
        **popen_kwargs,
    )

    threads = [
        threading.Thread(target=stream_output, args=("backend", backend_proc.stdout), daemon=True),
        threading.Thread(target=stream_output, args=("dashboard", dashboard_proc.stdout), daemon=True),
    ]
    for t in threads:
        t.start()

    try:
        api_ready = wait_for_url("http://127.0.0.1:8000/health", timeout_s=45)
        ui_ready = wait_for_url("http://127.0.0.1:3000", timeout_s=60)

        print()
        if api_ready:
            log("ready", "API Docs:  http://localhost:8000/docs")
        else:
            log("warn", "Backend health check timed out; check [backend] logs above.")
        if ui_ready:
            log("ready", "Dashboard: http://localhost:3000")
        else:
            log("warn", "Dashboard check timed out; check [dashboard] logs above.")
        log("ready", "Press Ctrl+C to stop both servers.\n")

        if ui_ready and not args.no_browser:
            webbrowser.open("http://localhost:3000")

        while True:
            if backend_proc.poll() is not None:
                log("error", f"Backend exited with code {backend_proc.returncode}")
                return backend_proc.returncode or 1
            if dashboard_proc.poll() is not None:
                log("error", f"Dashboard exited with code {dashboard_proc.returncode}")
                return dashboard_proc.returncode or 1
            time.sleep(0.5)
    except KeyboardInterrupt:
        print()
        log("stop", "Shutting down RivalWatch...")
    finally:
        terminate_process(dashboard_proc)
        terminate_process(backend_proc)
        log("stop", "All servers stopped cleanly.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
