"""UI-1 constants — every size, grid step and colour lives here."""

GRID_MM = 10.0
SNAP_MM = 5.0
NODE_MIN_W = 36.0
NODE_HEADER_H = 9.0
PIN_ROW_H = 7.0
NODE_PADDING = 3.0
CHAR_W = 2.4
PIN_RADIUS = 1.6
DROP_MARGIN = 4.0
INITIAL_SCALE = 2.5
ZOOM_STEP = 1.15
ZOOM_MIN = 0.05
ZOOM_MAX = 50.0
WIRE_PEN_MM = 0.8
# minimum click width for wires: at low zoom the 0.8 mm pen is sub-pixel thin,
# so hit-testing uses a wider stroke (selection only, drawing stays 0.8 mm)
WIRE_HIT_MM = 2.5
LABEL_FONT_MM = 3.5
NODE_FONT_MM = 4.0

COLOR_BG = "#f5f5f5"
COLOR_GRID = "#dcdcdc"
COLOR_NODE_FILL = "#ffffff"
COLOR_NODE_BORDER = "#37474f"
COLOR_NODE_HEADER = "#e3f2fd"
COLOR_PIN = "#1565c0"
COLOR_PIN_ACTIVE = "#e53935"
COLOR_WIRE = "#2e7d32"
COLOR_TEXT = "#212121"
COLOR_SELECTED = "#ff8f00"
COLOR_PANEL = "#fafafa"
COLOR_PAIR = "#6a1b9a"
COLOR_ZONE_TEXT = "#90a4ae"
COLOR_CROSSHAIR = "#b0bec5"
COLOR_SELECT_WINDOW = "#1565c0"
COLOR_SELECT_CROSSING = "#2e7d32"
COLOR_BEND_HANDLE = "#ff8f00"
BEND_HANDLE_MM = 2.2
COLOR_LOCKED = "#78909c"
COLOR_ERROR = "#c62828"
COLOR_HOVER = "#42a5f5"
ZONE_COL_MM = 200.0
ZONE_ROW_MM = 150.0

NODE_MIME = "application/x-msees-ui1-node"

# QSettings layout schema: bump when the dock arrangement changes so a state
# saved by an older arrangement is not restored over the new default layout
LAYOUT_VERSION = 2

# Wire colour codes (TBD convention) -> pen colours
WIRE_COLOR_MAP = {
    "B": "#212121",
    "BK": "#212121",
    "R": "#c62828",
    "W": "#f5f5f5",
    "G": "#2e7d32",
    "Y": "#f9a825",
    "BL": "#1565c0",
    "BR": "#6d4c41",
    "GR": "#757575",
    "O": "#ef6c00",
    "P": "#6a1b9a",
}
DEFAULT_WIRE_COLOR = "#2e7d32"
PIN_HOVER_RADIUS = 2.6
