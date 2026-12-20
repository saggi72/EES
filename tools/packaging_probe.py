"""SPK-006 packaging probe: minimal console entry point for PyInstaller."""

import sys

sys.path.insert(0, "src")

import msees  # noqa: E402
from msees.shared.wires.units import mm_to_inch  # noqa: E402


def main() -> int:
    """Print version and a conversion result (proves imports work in the exe)."""
    print(f"msees_version={msees.__version__}")
    print(f"25.4mm_in_inch={mm_to_inch(25.4)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
