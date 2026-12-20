"""SC-11 Export engine (M09.4 · WP9.4.1-WP9.4.5; REQ-EXP-001..010).

Export Profile, Adapter Registry, Export Orchestrator, Package Builder and
Manifest Generator with SHA-256 checksums. Export never changes engineering
data (REQ-EXP-008); the manifest records revision, profile and checksums.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from msees.shared.drawing.models import Sheet


@dataclass(frozen=True)
class ExportProfile:
    """An export profile: format, version and mapping rules."""

    name: str
    version: str
    format: str
    layer_map: dict[str, str] = field(default_factory=dict)


@dataclass
class ExportResult:
    """Result of exporting one file."""

    path: Path
    format: str
    level: str
    checksum: str
    warnings: list[str] = field(default_factory=list)


class AdapterRegistry:
    """Registry of export adapters by format."""

    def __init__(self) -> None:
        self._adapters: dict[str, Callable[..., Path]] = {}

    def register(self, format_name: str, adapter: Callable[..., Path]) -> None:
        """Register an adapter for *format_name*."""
        self._adapters[format_name] = adapter

    def get(self, format_name: str) -> Callable[..., Path]:
        """Return the adapter for *format_name*."""
        if format_name not in self._adapters:
            raise KeyError(f"No adapter registered for format: {format_name}")
        return self._adapters[format_name]

    def formats(self) -> list[str]:
        """Return registered format names."""
        return sorted(self._adapters)


def sha256_file(path: Path) -> str:
    """Return the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ExportOrchestrator:
    """Run exports per sheet and collect results (one failure does not stop the batch)."""

    def __init__(self, registry: AdapterRegistry) -> None:
        self._registry = registry

    def export_sheet(
        self, session: Session, sheet: Sheet, profile: ExportProfile, target_dir: Path
    ) -> ExportResult:
        """Export one sheet with *profile* into *target_dir*."""
        adapter = self._registry.get(profile.format)
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"{sheet.name}.{profile.format}"
        if profile.format == "dxf":
            adapter(session, sheet, target, profile.layer_map)
        else:
            adapter(session, sheet, target)
        return ExportResult(
            path=target,
            format=profile.format,
            level="L1",
            checksum=sha256_file(target),
        )


class PackageBuilder:
    """Build a project package folder with manifest.json and checksums."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def build(
        self,
        project_name: str,
        revision: int,
        profile: ExportProfile,
        results: list[ExportResult],
    ) -> Path:
        """Copy exported files into the package and write manifest.json."""
        import shutil

        self._root.mkdir(parents=True, exist_ok=True)
        for result in results:
            shutil.copy2(result.path, self._root / result.path.name)
        manifest: dict[str, Any] = {
            "project_name": project_name,
            "revision": revision,
            "export_timestamp": datetime.now(UTC).isoformat(),
            "ms_eess_version": "0.0.0",
            "profile": profile.name,
            "profile_version": profile.version,
            "files": [
                {
                    "path": result.path.name,
                    "format": result.format,
                    "level": result.level,
                    "checksum": result.checksum,
                }
                for result in results
            ],
            "validation_status": "NOT_VERIFIED",
        }
        (self._root / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8"
        )
        return self._root


def verify_manifest(package_root: Path) -> bool:
    """Verify every checksum in manifest.json against the files on disk."""
    manifest = json.loads((package_root / "manifest.json").read_text(encoding="utf-8"))
    for entry in manifest["files"]:
        path = package_root / entry["path"]
        if not path.exists() or sha256_file(path) != entry["checksum"]:
            return False
    return True
