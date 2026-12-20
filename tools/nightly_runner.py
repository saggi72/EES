"""Nightly quality runner — runs the full gate and logs until 06:00 (UTC+7).

Designed for Windows Task Scheduler (every 30 minutes). Each run:
    1. exits immediately when the local time is past 06:00,
    2. runs ruff check, ruff format --check, mypy, dependency rules, pytest,
    3. appends a timestamped summary to docs/status/logs/nightly/nightly.log.

Run manually: .venv\\Scripts\\python.exe tools\\nightly_runner.py
"""

from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PYTHON = REPO_ROOT / ".venv" / "Scripts" / "python.exe"
LOG_DIR = REPO_ROOT / "docs" / "status" / "logs" / "nightly"
LOG_FILE = LOG_DIR / "nightly.log"
STOP_HOUR = 6
NIGHT_START_HOUR = 21

CHECKS: tuple[tuple[str, list[str]], ...] = (
    ("ruff-check", [str(PYTHON), "-m", "ruff", "check", "."]),
    (
        "ruff-format",
        [
            str(PYTHON),
            "-m",
            "ruff",
            "format",
            "--check",
            "src",
            "tests",
            "tools",
            "alembic",
            "main.py",
        ],
    ),
    ("mypy", [str(PYTHON), "-m", "mypy"]),
    ("deps", [str(PYTHON), "tools/check_dependencies.py"]),
    ("pytest", [str(PYTHON), "-m", "pytest", "-q"]),
)


def main() -> int:
    """Run the gate once (no-op after 06:00)."""
    now = datetime.now()
    if STOP_HOUR <= now.hour < NIGHT_START_HOUR:
        print(f"{now:%H:%M} - daytime, nightly run finished")
        return 0
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    lines = [f"=== {now:%Y-%m-%d %H:%M:%S} nightly run ==="]
    failed = 0
    for name, command in CHECKS:
        result = subprocess.run(command, cwd=REPO_ROOT, capture_output=True, text=True, timeout=600)
        status = "PASSED" if result.returncode == 0 else "FAILED"
        if result.returncode != 0:
            failed += 1
        tail = (result.stdout or result.stderr).strip().splitlines()[-1:] or [""]
        lines.append(f"{name}: {status} - {tail[0][:160]}")
    lines.append(f"summary: {len(CHECKS) - failed}/{len(CHECKS)} passed")
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
