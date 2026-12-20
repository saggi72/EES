"""M01 · WP1.2: dependency rule checker tests (REQ-NFR-007)."""

import subprocess
import sys
from pathlib import Path

from tools.check_dependencies import check

REPO_ROOT = Path(__file__).resolve().parents[2]
CHECKER = REPO_ROOT / "tools" / "check_dependencies.py"


def test_skeleton_has_no_violations() -> None:
    assert check() == []


def test_cli_exit_code_zero() -> None:
    result = subprocess.run(
        [sys.executable, str(CHECKER)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_detects_cross_domain_import(tmp_path: Path) -> None:
    pkg = tmp_path / "src" / "msees"
    (pkg / "automotive" / "ecu").mkdir(parents=True)
    (pkg / "industrial" / "cabinet").mkdir(parents=True)
    (pkg / "automotive" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "industrial" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "industrial" / "cabinet" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "automotive" / "ecu" / "__init__.py").write_text(
        "from msees.industrial.cabinet import thing\n", encoding="utf-8"
    )
    violations = check(pkg)
    assert any(v.rule == "R1" for v in violations)


def test_type_checking_imports_ignored(tmp_path: Path) -> None:
    pkg = tmp_path / "src" / "msees"
    (pkg / "automotive" / "ecu").mkdir(parents=True)
    (pkg / "industrial" / "cabinet").mkdir(parents=True)
    (pkg / "automotive" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "industrial" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "industrial" / "cabinet" / "__init__.py").write_text("", encoding="utf-8")
    (pkg / "automotive" / "ecu" / "__init__.py").write_text(
        "from typing import TYPE_CHECKING\n"
        "if TYPE_CHECKING:\n"
        "    from msees.industrial.cabinet import thing\n",
        encoding="utf-8",
    )
    assert check(pkg) == []
