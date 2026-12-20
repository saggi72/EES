"""SPK-009 benchmark: schematic editor with many symbol instances.

Measures symbol placement and layout query time for a large schematic.
Run: .venv\\Scripts\\python.exe tools\\benchmark_schematic.py
"""

from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from msees.shared.drawing.schematic import SchematicEditorService  # noqa: E402
from msees.shared.drawing.service import DrawingService  # noqa: E402
from msees.shared.drawing.symbol_service import SymbolService  # noqa: E402
from msees.shared.project.service import ProjectService  # noqa: E402

SYMBOL_COUNT = 2000


def main() -> int:
    """Place SYMBOL_COUNT symbols and measure time."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="msees-spk009-"))
    service = ProjectService()
    handle = service.create(tmp_dir / "bench.msees", "SPK-009")
    session = handle.session
    sheet = DrawingService().create_sheet(session, handle.project_id, "S1")
    editor = SchematicEditorService()
    start = time.perf_counter()
    for index in range(SYMBOL_COUNT):
        editor.drop_symbol(session, sheet, "ECU", (index % 50) * 20.0, (index // 50) * 20.0)
    session.commit()
    place_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    instances = SymbolService().list_instances(session, sheet)
    list_ms = (time.perf_counter() - start) * 1000
    print(f"symbols={len(instances)}")
    print(f"place_total_ms={place_ms:.1f}")
    print(f"place_per_symbol_ms={place_ms / SYMBOL_COUNT:.3f}")
    print(f"list_ms={list_ms:.1f}")
    service.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
