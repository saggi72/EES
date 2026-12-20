"""Module dependency rule checker for MS EES (M01 · WP1.2).

Enforces the dependency rules from MSEES-PP-001 §10.1 on the ``src/msees``
skeleton. Standard library only (``ast``); no third-party dependency needed.
Imports inside ``if TYPE_CHECKING:`` blocks are ignored (not runtime deps).

Rules:
    R1  Domain isolation: ``msees.automotive`` and ``msees.industrial`` must
        not import each other.
    R2  Shared core independence: ``msees.shared`` must not import domain
        modules (``msees.automotive``, ``msees.industrial``).
    R3  UI/persistence separation: ``msees.presentation`` must not import
        ``msees.persistence`` directly (REQ-NFR-007).
    R4  No import cycles between second-level modules.

Exit code 0 when no violations are found, 1 otherwise.
"""

from __future__ import annotations

import ast
import sys
from dataclasses import dataclass
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent / "src" / "msees"
DOMAIN_PACKAGES = ("automotive", "industrial")


@dataclass(frozen=True)
class Violation:
    """A single dependency rule violation."""

    file: str
    line: int
    rule: str
    detail: str

    def __str__(self) -> str:
        return f"{self.file}:{self.line}: [{self.rule}] {self.detail}"


def iter_python_files(root: Path) -> list[Path]:
    """Return all Python files under *root*, sorted for deterministic output."""
    return sorted(root.rglob("*.py"))


def module_parts(path: Path, src_root: Path) -> tuple[str, ...]:
    """Return dotted module parts of *path* relative to *src_root*."""
    relative = path.relative_to(src_root).with_suffix("")
    parts = list(relative.parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return tuple(parts)


def second_level(parts: tuple[str, ...]) -> str | None:
    """Return the second-level module name (e.g. ``shared.project``)."""
    if len(parts) < 2 or parts[0] != "msees":
        return None
    if len(parts) >= 3:
        return f"{parts[1]}.{parts[2]}"
    return parts[1]


def resolve_imports(
    node: ast.Import | ast.ImportFrom, current_package: tuple[str, ...]
) -> list[tuple[str, int]]:
    """Resolve an import node to ``(dotted name, line)`` pairs."""
    resolved: list[tuple[str, int]] = []
    if isinstance(node, ast.Import):
        for alias in node.names:
            resolved.append((alias.name, node.lineno))
        return resolved
    if node.level == 0:
        base = node.module or ""
    else:
        if node.level > len(current_package):
            return resolved
        kept = current_package[: len(current_package) - (node.level - 1)]
        base = ".".join(kept)
        if node.module:
            base = f"{base}.{node.module}" if base else node.module
    if base:
        resolved.append((base, node.lineno))
        for alias in node.names:
            if alias.name != "*":
                resolved.append((f"{base}.{alias.name}", node.lineno))
    return resolved


def check_import(
    importer: tuple[str, ...], imported: str, line: int, file: str
) -> Violation | None:
    """Apply rules R1-R3 to one resolved import."""
    importer_top = importer[1] if len(importer) > 1 else ""
    imported_parts = imported.split(".")
    imported_top = imported_parts[1] if len(imported_parts) > 1 else ""
    if (
        importer_top in DOMAIN_PACKAGES
        and imported_top in DOMAIN_PACKAGES
        and importer_top != imported_top
    ):
        return Violation(file, line, "R1", f"{importer_top} must not import {imported_top}")
    if importer_top == "shared" and imported_top in DOMAIN_PACKAGES:
        return Violation(file, line, "R2", f"shared must not import {imported_top}")
    if importer_top == "presentation" and imported_top == "persistence":
        return Violation(file, line, "R3", "presentation must not import persistence directly")
    return None


def find_cycles(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return import cycles between second-level modules (each cycle once)."""
    cycles: list[list[str]] = []
    visiting: set[str] = set()
    visited: set[str] = set()
    stack: list[str] = []

    def visit(node: str) -> None:
        if node in visited:
            return
        if node in visiting:
            start = stack.index(node)
            cycles.append([*stack[start:], node])
            return
        visiting.add(node)
        stack.append(node)
        for neighbour in sorted(graph.get(node, set())):
            visit(neighbour)
        stack.pop()
        visiting.discard(node)
        visited.add(node)

    for node in sorted(graph):
        visit(node)
    return cycles


def _is_type_checking(test: ast.expr) -> bool:
    """Return True when *test* is the ``TYPE_CHECKING`` flag."""
    if isinstance(test, ast.Name):
        return test.id == "TYPE_CHECKING"
    if isinstance(test, ast.Attribute):
        return test.attr == "TYPE_CHECKING"
    return False


class _ImportCollector(ast.NodeVisitor):
    """Collect import nodes, skipping ``if TYPE_CHECKING:`` blocks."""

    def __init__(self) -> None:
        self.imports: list[ast.Import | ast.ImportFrom] = []
        self._type_checking_depth = 0

    def visit_If(self, node: ast.If) -> None:
        if _is_type_checking(node.test):
            self._type_checking_depth += 1
            for child in node.body:
                self.visit(child)
            self._type_checking_depth -= 1
            for child in node.orelse:
                self.visit(child)
        else:
            self.generic_visit(node)

    def visit_Import(self, node: ast.Import) -> None:
        if self._type_checking_depth == 0:
            self.imports.append(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if self._type_checking_depth == 0:
            self.imports.append(node)


def check(root: Path = PACKAGE_ROOT) -> list[Violation]:
    """Run all dependency rules on *root* and return the violations found."""
    violations: list[Violation] = []
    graph: dict[str, set[str]] = {}
    src_root = root.parent
    for path in iter_python_files(root):
        parts = module_parts(path, src_root)
        current_package = parts if path.name == "__init__.py" else parts[:-1]
        importer_second = second_level(current_package)
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as exc:
            violations.append(Violation(str(path), exc.lineno or 0, "SYNTAX", str(exc)))
            continue
        collector = _ImportCollector()
        collector.visit(tree)
        for node in collector.imports:
            for imported, line in resolve_imports(node, current_package):
                if imported != "msees" and not imported.startswith("msees."):
                    continue
                violation = check_import(current_package, imported, line, str(path))
                if violation is not None:
                    violations.append(violation)
                imported_second = second_level(tuple(imported.split(".")))
                if (
                    importer_second is not None
                    and imported_second is not None
                    and importer_second != imported_second
                ):
                    graph.setdefault(importer_second, set()).add(imported_second)
    for cycle in find_cycles(graph):
        violations.append(Violation("(graph)", 0, "R4", "import cycle: " + " -> ".join(cycle)))
    return violations


def main() -> int:
    """Run the checker and print a summary; return the process exit code."""
    violations = check()
    files = iter_python_files(PACKAGE_ROOT)
    print(f"Scanned {len(files)} Python files under {PACKAGE_ROOT}")
    if violations:
        print(f"FAILED: {len(violations)} violation(s)")
        for violation in violations:
            print(f"  {violation}")
        return 1
    print("OK: no dependency rule violations (R1-R4)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
