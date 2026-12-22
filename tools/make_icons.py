"""Generate the UI-1 SVG icon set (self-drawn, no download needed).

Every icon is a 24x24 stroke drawing with the same style (stroke 2, round
caps/joins, colour #37474f) so the toolbar and the palette look consistent.
Run: .venv/Scripts/python.exe tools/make_icons.py
"""

from __future__ import annotations

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "src" / "msees" / "ui1" / "ui" / "icons"

HEADER = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
    'stroke="#37474f" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
)

ICONS: dict[str, str] = {
    # ---- file / edit
    "file-new": (
        '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>'
        '<path d="M14 3v6h6"/><path d="M12 12v6"/><path d="M9 15h6"/>'
    ),
    "file-open": (
        '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v1H3z"/>'
        '<path d="M3 10h18l-2 8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>'
    ),
    "file-save": (
        '<path d="M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/>'
        '<path d="M8 3v5h7V3"/><rect x="7" y="13" width="10" height="8"/>'
    ),
    "edit-undo": '<path d="M9 14 4 9l5-5"/><path d="M4 9h11a5 5 0 0 1 0 10h-3"/>',
    "edit-redo": '<path d="m15 14 5-5-5-5"/><path d="M20 9H9a5 5 0 0 0 0 10h3"/>',
    "edit-copy": (
        '<rect x="9" y="9" width="12" height="12" rx="2"/>'
        '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>'
    ),
    "edit-paste": (
        '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
        '<rect x="8" y="2" width="8" height="4" rx="1"/>'
    ),
    "edit-duplicate": (
        '<rect x="8" y="8" width="13" height="13" rx="2"/>'
        '<path d="M4 16V5a2 2 0 0 1 2-2h11"/>'
    ),
    "edit-delete": (
        '<path d="M3 6h18"/><path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2"/>'
        '<path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/>'
        '<path d="M10 11v6"/><path d="M14 11v6"/>'
    ),
    # ---- drawing / view
    "wire": (
        '<circle cx="5" cy="19" r="2"/><circle cx="19" cy="5" r="2"/>'
        '<path d="M7 19h6a4 4 0 0 0 4-4V7"/>'
    ),
    "fit": (
        '<path d="M8 3H5a2 2 0 0 0-2 2v3"/><path d="M21 8V5a2 2 0 0 0-2-2h-3"/>'
        '<path d="M3 16v3a2 2 0 0 0 2 2h3"/><path d="M16 21h3a2 2 0 0 0 2-2v-3"/>'
        '<rect x="8" y="8" width="8" height="8"/>'
    ),
    "zoom-select": (
        '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>'
        '<path d="M8 11h6"/><path d="M11 8v6"/>'
    ),
    "grid": (
        '<rect x="3" y="3" width="18" height="18" rx="2"/>'
        '<path d="M3 9h18"/><path d="M3 15h18"/><path d="M9 3v18"/><path d="M15 3v18"/>'
    ),
    "snap": (
        '<path d="M12 3v4"/><path d="M12 17v4"/><path d="M3 12h4"/><path d="M17 12h4"/>'
        '<rect x="9" y="9" width="6" height="6"/>'
    ),
    "ortho": '<path d="M4 20V4"/><path d="M4 20h16"/><path d="M4 12h8v8"/>',
    # ---- tools
    "validate": (
        '<path d="M9 11l3 3 8-8"/>'
        '<path d="M20 12v6a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h9"/>'
    ),
    "align-left": (
        '<path d="M4 3v18"/><rect x="8" y="5" width="12" height="5" rx="1"/>'
        '<rect x="8" y="14" width="8" height="5" rx="1"/>'
    ),
    "align-top": (
        '<path d="M3 4h18"/><rect x="5" y="8" width="5" height="12" rx="1"/>'
        '<rect x="14" y="8" width="5" height="8" rx="1"/>'
    ),
    "auto-layout": (
        '<rect x="3" y="3" width="7" height="7" rx="1"/>'
        '<rect x="14" y="3" width="7" height="7" rx="1"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1"/>'
        '<rect x="14" y="14" width="7" height="7" rx="1"/>'
    ),
    "jig": (
        '<path d="M4 17h16"/><path d="M7 17V9"/><path d="M17 17V9"/>'
        '<path d="M5 9h14"/><path d="M12 9V5"/><circle cx="12" cy="4" r="1"/>'
    ),
    "export": (
        '<path d="M12 3v12"/><path d="m7 10 5 5 5-5"/>'
        '<path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>'
    ),
    "import": (
        '<path d="M12 15V3"/><path d="m7 8 5-5 5 5"/>'
        '<path d="M4 17v2a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-2"/>'
    ),
    "help": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 2.5-3 4"/><path d="M12 17h.01"/>'
    ),
    "lock": (
        '<rect x="5" y="11" width="14" height="10" rx="2"/>'
        '<path d="M8 11V7a4 4 0 0 1 8 0v4"/><path d="M12 15v2"/>'
    ),
    # ---- node kinds (10)
    "node-ecu": (
        '<rect x="5" y="5" width="14" height="14" rx="2"/>'
        '<path d="M9 2v3"/><path d="M15 2v3"/><path d="M9 19v3"/><path d="M15 19v3"/>'
        '<path d="M2 9h3"/><path d="M2 15h3"/><path d="M19 9h3"/><path d="M19 15h3"/>'
    ),
    "node-connector": (
        '<rect x="3" y="7" width="12" height="10" rx="2"/>'
        '<path d="M15 10h3"/><path d="M15 14h3"/><path d="M18 10v4"/>'
    ),
    "node-splice": (
        '<circle cx="12" cy="12" r="3"/><path d="M12 3v6"/><path d="M12 15v6"/>'
        '<path d="M3 12h6"/><path d="M15 12h6"/>'
    ),
    "node-fuse": (
        '<rect x="3" y="9" width="18" height="6" rx="1"/>'
        '<path d="M7 9v6"/><path d="M17 9v6"/><path d="M9 12h6"/>'
    ),
    "node-mass": '<path d="M12 3v9"/><path d="M5 12h14"/><path d="M8 16h8"/><path d="M10 20h4"/>',
    "node-cross-ref": '<path d="M4 12h12"/><path d="m12 7 5 5-5 5"/><path d="M20 4v16"/>',
    "node-breakout": (
        '<path d="M12 21V9"/><path d="M12 9 5 3"/><path d="M12 9l7-6"/>'
        '<circle cx="12" cy="9" r="1.5"/>'
    ),
    "node-load": '<circle cx="12" cy="12" r="6"/><path d="m9 9 6 6"/><path d="m15 9-6 6"/>',
    "node-battery": (
        '<path d="M3 8h18v8H3z"/><path d="M7 8v8"/><path d="M21 10v4"/>'
        '<path d="M10 12h4"/><path d="M12 10v4"/>'
    ),
    "node-ground": (
        '<path d="M12 3v8"/><path d="M4 11h16"/><path d="M7 15h10"/><path d="M10 19h4"/>'
    ),
}

LICENSE = """MS EES UI-1 icon set — LICENSE

These SVG icons are self-drawn for the MS EES project (no third-party icon
pack was downloaded). They follow the visual language of common open icon
sets (Lucide/Tabler style: 24x24 grid, 2px stroke, round caps) but the
geometry is original.

License: MIT (same as the MS EES repository). You may use, copy, modify and
redistribute them freely with this notice.
"""


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, body in ICONS.items():
        (OUT_DIR / f"{name}.svg").write_text(HEADER + body + "</svg>\n", encoding="utf-8")
    (OUT_DIR / "LICENSE").write_text(LICENSE, encoding="utf-8")
    print(f"wrote {len(ICONS)} icons + LICENSE to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
