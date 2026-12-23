"""UI-1 main window (F1–F10) — palette, canvas, properties, tables, undo/redo.

The window owns the models (Project, LayoutModel, wire bends) and the
QUndoStack. Commands call the model-level methods below; Qt items are only
rendered from the models.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QRectF, QSettings, QSize, Qt
from PyQt6.QtGui import QAction, QColor, QImage, QKeySequence, QPainter, QUndoStack
from PyQt6.QtWidgets import (
    QDialog,
    QDockWidget,
    QFileDialog,
    QGraphicsScene,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMenu,
    QMessageBox,
    QSplitter,
    QTabBar,
    QTabWidget,
    QToolBar,
    QToolButton,
    QVBoxLayout,
    QWidget,
)

from msees.ui1.commands.commands import (
    AddConnectorPairCommand,
    AddNodeCommand,
    AddWireCommand,
    AlignNodesCommand,
    DeleteSelectionCommand,
    DuplicateNodeCommand,
    EditNodeNameCommand,
    EditWireFieldCommand,
    MoveNodeCommand,
    PasteCommand,
    SetNodeLayerCommand,
    SetNodeLockedCommand,
    SetWireBendCommand,
)
from msees.ui1.constants import COLOR_BG, COLOR_PANEL, LAYOUT_VERSION
from msees.ui1.domain.book import PAGE_SIZES, ProjectBook, Sheet
from msees.ui1.domain.files import (
    ROLE_EXPORT,
    ROLE_IMPORT,
    ROLE_IMPORT_CAD,
    ROLE_SCHEMATIC,
    FileRegistry,
)
from msees.ui1.domain.jig import derive_jig
from msees.ui1.domain.label import format_wire_label
from msees.ui1.domain.model import (
    DEFAULT_PINS,
    ConnectorPair,
    Endpoint,
    Node,
    Pin,
    Project,
    Wire,
    new_id,
)
from msees.ui1.domain.validation import load_validation_config, validate_project
from msees.ui1.io.bom_io import export_bom
from msees.ui1.io.column_mapping import ImportResult
from msees.ui1.io.db_io import load_project_db, save_project_db
from msees.ui1.io.dxf_io import export_dxf, import_dxf
from msees.ui1.io.excel_io import export_xlsx, import_xlsx
from msees.ui1.io.label_config import (
    DEFAULT_CONFIG_PATH,
    load_label_template,
    save_label_template,
)
from msees.ui1.io.netlist_io import export_netlist
from msees.ui1.io.pdf_io import export_book_pdf
from msees.ui1.io.project_io import load_book, save_book
from msees.ui1.scene.geometry import find_free_position, mirror_point, node_size, rotate_point
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.scene.layout_engine import compute_auto_layout
from msees.ui1.scene.routes import route_points, wire_length
from msees.ui1.scene.snap import (
    SnapCandidate,
    find_snap,
    polyline_intersections,
    polyline_midpoint,
)
from msees.ui1.ui.canvas import CanvasView
from msees.ui1.ui.column_mapping_dialog import ColumnMappingDialog
from msees.ui1.ui.command_line import CommandLine, parse_command, parse_number, parse_point
from msees.ui1.ui.connector_pair_dialog import ConnectorPairDialog
from msees.ui1.ui.cross_ref_dialog import CrossRefDialog
from msees.ui1.ui.files_window import FilesWindow
from msees.ui1.ui.find_replace_dialog import FindReplaceDialog
from msees.ui1.ui.icons import icon
from msees.ui1.ui.items import (
    NodeItem,
    PairItem,
    PinItem,
    SheetFrameItem,
    TitleBlockItem,
    WireItem,
)
from msees.ui1.ui.jig_dialog import JigDialog
from msees.ui1.ui.jig_window import JigWindow
from msees.ui1.ui.label_format_dialog import LabelFormatDialog
from msees.ui1.ui.new_project_dialog import NewProjectDialog
from msees.ui1.ui.panels import (
    LayersPanel,
    PaletteWidget,
    PinTable,
    ProjectTree,
    PropertiesPanel,
    ValidationPanel,
    WireTable,
    fill_pin_table,
    fill_validation_panel,
    fill_wire_table,
    row_for_id,
)
from msees.ui1.ui.theme import canvas_palette, qss_for
from msees.ui1.ui.title_block_dialog import TitleBlockDialog
from msees.ui1.ui.topology_view import TopologyView


class MainWindow(QMainWindow):
    """Topology/schematic editor window."""

    def __init__(self, settings: QSettings | None = None) -> None:
        super().__init__()
        self._settings = settings if settings is not None else QSettings("MSEES", "UI1")
        self._theme = "light"
        self._icon_actions: list[tuple[QAction, str]] = []
        self.project = Project()
        self.layout_model = LayoutModel()
        self.wire_bends: dict[str, float] = {}
        self.undo_stack = QUndoStack(self)
        self._node_items: dict[str, NodeItem] = {}
        self._wire_items: dict[str, WireItem] = {}
        self._pair_items: dict[str, PairItem] = {}
        self._current_path: Path | None = None
        self._project_name = "Project_Moi"
        self.label_template = load_label_template(DEFAULT_CONFIG_PATH)
        self.validation_config = load_validation_config(Path("validation_config.json"))
        self._registry = FileRegistry(self._project_name)
        self._registry.add("Sheet-01", ROLE_SCHEMATIC, ".msees")
        self._clipboard: tuple[list[tuple[Node, tuple[float, float]]], list[Wire]] | None = None
        self._pinned_nodes: set[str] = set()
        self._active_command: str | None = None
        self._command_points: list[tuple[float, float]] = []
        self._last_command = ""
        self._ortho = False
        self._object_snap = True
        self.book = ProjectBook()
        self.book.sheets.append(
            Sheet(
                id="sheet-1",
                name="Sheet-01",
                project=self.project,
                layout=self.layout_model,
                wire_bends=self.wire_bends,
            )
        )
        self.setWindowTitle("MS EES — Trình soạn sơ đồ (UI-1)")
        self.resize(1100, 750)
        self.setStyleSheet(f"QWidget {{ background: {COLOR_PANEL}; }}")
        self._palette = PaletteWidget()
        self._palette.setMaximumWidth(170)
        self._project_tree = ProjectTree(self)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(2)
        left_split = QSplitter(Qt.Orientation.Vertical)
        left_split.addWidget(self._palette)
        tree_container = QWidget()
        tree_layout = QVBoxLayout(tree_container)
        tree_layout.setContentsMargins(0, 0, 0, 0)
        tree_layout.setSpacing(2)
        tree_layout.addWidget(QLabel("Dự án"))
        tree_layout.addWidget(self._project_tree)
        left_split.addWidget(tree_container)
        left_split.setStretchFactor(0, 3)
        left_split.setStretchFactor(1, 2)
        left_split.setSizes([310, 140])
        left_layout.addWidget(left_split)
        left_panel.setMaximumWidth(190)
        self._canvas = CanvasView(self)
        self._canvas.node_dropped.connect(self.on_drop)
        self._canvas.coords_changed.connect(self._on_coords)
        self._sheet_frame = SheetFrameItem()
        self._sheet_frame.setPos(0.0, 0.0)
        self._scene().addItem(self._sheet_frame)
        self._title_block_item = TitleBlockItem()
        self._title_block_item.setPos(40.0, 980.0)
        self._scene().addItem(self._title_block_item)
        self._update_title_block()
        self._properties = PropertiesPanel(self)
        self._properties.setMinimumWidth(250)
        self._pin_table = PinTable(self)
        self._wire_table = WireTable(self)
        self._validation_panel = ValidationPanel(self)
        tables = QTabWidget()
        tables.addTab(self._pin_table, "Bảng pin")
        tables.addTab(self._wire_table, "Bảng dây")
        tables.addTab(self._validation_panel, "Kiểm tra")
        self._tables = tables
        tables_dock = QDockWidget("Bảng dữ liệu", self)
        tables_dock.setObjectName("tables_dock")
        tables_dock.setWidget(tables)
        tables_dock.setFeatures(
            QDockWidget.DockWidgetFeature.DockWidgetMovable
            | QDockWidget.DockWidgetFeature.DockWidgetFloatable
            | QDockWidget.DockWidgetFeature.DockWidgetClosable
        )
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, tables_dock)
        self._tables_dock = tables_dock
        self._history_list = QListWidget()
        history_dock = QDockWidget("Lịch sử thao tác", self)
        history_dock.setObjectName("history_dock")
        history_dock.setWidget(self._history_list)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, history_dock)
        history_dock.hide()
        self._history_dock = history_dock
        self._layers_panel = LayersPanel(self)
        self._layers_panel.setMinimumWidth(230)
        layers_dock = QDockWidget("Layer", self)
        layers_dock.setObjectName("layers_dock")
        layers_dock.setWidget(self._layers_panel)
        layers_dock.setMinimumWidth(250)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, layers_dock)
        self.resizeDocks([layers_dock], [260], Qt.Orientation.Horizontal)
        self._layers_dock = layers_dock
        self.undo_stack.indexChanged.connect(self._refresh_history)
        self._sheet_tabs = QTabBar()
        self._sheet_tabs.setExpanding(False)
        self._sheet_tabs.setDrawBase(False)
        self._sheet_tabs.currentChanged.connect(self.switch_sheet)
        self._sheet_tabs.addTab("Sheet-01")
        self._topology_view = TopologyView()
        self._view_tabs = QTabWidget()
        self._view_tabs.setDocumentMode(True)
        self._view_tabs.addTab(self._canvas, "Schematic")
        self._view_tabs.addTab(self._topology_view, "Topology")
        self._view_tabs.currentChanged.connect(self._on_view_tab_changed)
        canvas_container = QWidget()
        canvas_layout = QVBoxLayout(canvas_container)
        canvas_layout.setContentsMargins(0, 0, 0, 0)
        canvas_layout.setSpacing(0)
        canvas_layout.addWidget(self._sheet_tabs)
        canvas_layout.addWidget(self._view_tabs)
        top = QSplitter(Qt.Orientation.Horizontal)
        top.addWidget(left_panel)
        top.addWidget(canvas_container)
        top.addWidget(self._properties)
        top.setStretchFactor(1, 1)
        # the canvas gets the free space; the side panels keep their minimum
        # widths instead of growing to their size hints (drawing area first)
        top.setSizes([190, 600, 260])
        self._command_prompt = QLabel("Lệnh:")
        self._command_prompt.setMinimumWidth(70)
        self._command_line = CommandLine()
        self._command_line.command_entered.connect(self.run_command)
        command_bar = QWidget()
        command_layout = QHBoxLayout(command_bar)
        command_layout.setContentsMargins(4, 2, 4, 2)
        command_layout.setSpacing(6)
        command_layout.addWidget(self._command_prompt)
        command_layout.addWidget(self._command_line, 1)
        self.setCentralWidget(top)
        command_dock = QDockWidget("Lệnh", self)
        command_dock.setObjectName("command_dock")
        command_dock.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
        command_dock.setTitleBarWidget(QWidget())
        command_dock.setWidget(command_bar)
        command_dock.setFixedHeight(command_bar.sizeHint().height())
        self.addDockWidget(Qt.DockWidgetArea.BottomDockWidgetArea, command_dock)
        self._command_dock = command_dock
        self.splitDockWidget(self._tables_dock, command_dock, Qt.Orientation.Vertical)
        self.resizeDocks([self._tables_dock], [200], Qt.Orientation.Vertical)
        self._build_menu_bar()
        self._build_toolbar()
        self._coords_label = QLabel("x: 0.0 mm  y: 0.0 mm")
        self._stats_label = QLabel("0 nút · 0 dây · 0 mm")
        self._zoom_label = QLabel("Zoom: 250%")
        bar = self.statusBar()
        if bar is not None:
            self._snap_button = self._status_toggle(
                "SNAP", self.set_object_snap, "Bắt điểm đối tượng (F3)"
            )
            self._grid_button = self._status_toggle("GRID", self.set_grid_visible, "Lưới (F7)")
            self._ortho_button = self._status_toggle(
                "ORTHO", self.set_ortho, "Trực giao (F8)", checked=False
            )
            bar.addPermanentWidget(self._snap_button)
            bar.addPermanentWidget(self._grid_button)
            bar.addPermanentWidget(self._ortho_button)
            bar.addPermanentWidget(self._stats_label)
            bar.addPermanentWidget(self._zoom_label)
            bar.addPermanentWidget(self._coords_label)
        self._canvas.point_picked.connect(self._on_point_picked)
        self._canvas.zoom_changed.connect(self._on_zoom_changed)
        self._status(
            "Sẵn sàng — kéo nút từ palette vào canvas; "
            "giữ chuột trái kéo nền để di chuyển; Ctrl+kéo để chọn khung"
        )
        self._scene().selectionChanged.connect(self._on_selection_changed)
        self._refresh_tables()
        self._refresh_layers_panel()
        saved_theme = self._settings.value("theme", "light")
        self.apply_theme(str(saved_theme))
        self.restore_layout()

    # ------------------------------------------------------------------ UI
    def _build_menu_bar(self) -> None:
        """Menu bar per the mockup: MS EES | project | Sơ đồ | Dữ liệu | Kiểm tra | Cài đặt."""
        bar = self.menuBar()
        if bar is None:
            return
        app_menu = bar.addMenu("MS EES")
        if app_menu is None:
            return
        new_action = app_menu.addAction("Tạo dự án mới")
        if new_action is not None:
            new_action.triggered.connect(self.open_new_project_dialog)
        open_action = app_menu.addAction("Mở")
        if open_action is not None:
            open_action.triggered.connect(self.open_dialog)
        save_action = app_menu.addAction("Lưu")
        if save_action is not None:
            save_action.triggered.connect(self.save_dialog)
        project_menu = bar.addMenu(self._project_name)
        if project_menu is None:
            return
        files_action = project_menu.addAction("Quản lý dự án và tệp")
        if files_action is not None:
            files_action.triggered.connect(self.open_files_window)
        schematic_menu = bar.addMenu("Sơ đồ")
        if schematic_menu is None:
            return
        jig_action = schematic_menu.addAction("Tạo JIG")
        if jig_action is not None:
            jig_action.triggered.connect(self.open_jig_dialog)
        auto_action = schematic_menu.addAction("Tự sắp xếp")
        if auto_action is not None:
            auto_action.triggered.connect(self.auto_layout)
        pin_action = schematic_menu.addAction("Ghim/Bỏ ghim vị trí nút")
        if pin_action is not None:
            pin_action.triggered.connect(self.toggle_pin_selected)
        lock_action = schematic_menu.addAction("Khoá/Mở khoá nút")
        if lock_action is not None:
            lock_action.setShortcut(QKeySequence("Ctrl+L"))
            lock_action.triggered.connect(self.toggle_lock_selected)
        number_action = schematic_menu.addAction("Đánh số dây tự động")
        if number_action is not None:
            number_action.triggered.connect(self.auto_number_wires)
        replace_action = schematic_menu.addAction("Tìm & thay thế tín hiệu")
        if replace_action is not None:
            replace_action.triggered.connect(self.open_find_replace_dialog)
        pair_action = schematic_menu.addAction("Nối cặp connector...")
        if pair_action is not None:
            pair_action.triggered.connect(self.open_connector_pair_dialog)
        sheet_action = schematic_menu.addAction("Thêm sheet")
        if sheet_action is not None:
            sheet_action.triggered.connect(self.add_sheet)
        page_a3_action = schematic_menu.addAction("Khổ giấy A3")
        if page_a3_action is not None:
            page_a3_action.triggered.connect(lambda: self.set_page_size("A3"))
        page_a4_action = schematic_menu.addAction("Khổ giấy A4")
        if page_a4_action is not None:
            page_a4_action.triggered.connect(lambda: self.set_page_size("A4"))
        layer_action = schematic_menu.addAction("Chuyển nút sang layer...")
        if layer_action is not None:
            layer_action.triggered.connect(self.open_layer_dialog)
        title_action = schematic_menu.addAction("Thông tin khung tên...")
        if title_action is not None:
            title_action.triggered.connect(self.open_title_block_dialog)
        cross_action = schematic_menu.addAction("Đặt tham chiếu CROSS_REF...")
        if cross_action is not None:
            cross_action.triggered.connect(self.open_cross_ref_dialog)
        data_menu = bar.addMenu("Dữ liệu")
        if data_menu is None:
            return
        for label, handler in (
            ("Nhập DXF", self.import_dxf_dialog),
            ("Nhập Excel", self.import_excel_dialog),
            ("Nhập CSV", self.import_csv_dialog),
            ("Xuất DXF", self.export_dxf_dialog),
            ("Xuất Excel", self.export_excel_dialog),
            ("Lưu DB", self.save_db_dialog),
            ("Mở DB", self.open_db_dialog),
            ("Xuất Netlist", self.export_netlist_dialog),
            ("Xuất BOM", self.export_bom_dialog),
            ("Xuất PDF", self.export_pdf_dialog),
        ):
            action = data_menu.addAction(label)
            if action is not None:
                action.triggered.connect(handler)
        check_menu = bar.addMenu("Kiểm tra")
        if check_menu is None:
            return
        validate_action = check_menu.addAction("Kiểm tra dữ liệu")
        if validate_action is not None:
            validate_action.triggered.connect(self.run_validation)
        view_menu = bar.addMenu("Hiển thị")
        if view_menu is not None:
            self._panel_actions = {}
            for label, widget in (
                ("Bảng công cụ (trái)", self._palette),
                ("Thuộc tính (phải)", self._properties),
            ):
                action = view_menu.addAction(label)
                if action is not None:
                    action.setCheckable(True)
                    action.setChecked(True)
                    action.toggled.connect(widget.setVisible)
                    self._panel_actions[label] = action
            tables_action = self._tables_dock.toggleViewAction()
            if tables_action is not None:
                tables_action.setText("Bảng dữ liệu")
                view_menu.addAction(tables_action)
                self._panel_actions["Bảng dữ liệu"] = tables_action
            history_action = view_menu.addAction("Lịch sử thao tác")
            if history_action is not None:
                history_action.setCheckable(True)
                history_action.setChecked(False)
                history_action.toggled.connect(self._history_dock.setVisible)
                self._panel_actions["Lịch sử thao tác"] = history_action
            view_menu.addSeparator()
            light_action = view_menu.addAction("Theme sáng")
            if light_action is not None:
                light_action.setCheckable(True)
                light_action.setChecked(True)
                light_action.triggered.connect(lambda: self.apply_theme("light"))
                self._theme_actions = {"light": light_action}
            dark_action = view_menu.addAction("Theme tối")
            if dark_action is not None:
                dark_action.setCheckable(True)
                dark_action.triggered.connect(lambda: self.apply_theme("dark"))
                self._theme_actions["dark"] = dark_action
            view_menu.addSeparator()
            reset_layout_action = view_menu.addAction("Khôi phục bố cục mặc định")
            if reset_layout_action is not None:
                reset_layout_action.triggered.connect(self.reset_layout)
        settings_menu = bar.addMenu("Cài đặt")
        if settings_menu is None:
            return
        label_action = settings_menu.addAction("Quy ước nhãn dây...")
        if label_action is not None:
            label_action.triggered.connect(self.open_label_format_dialog)
        help_action = settings_menu.addAction("Trợ giúp")
        if help_action is not None:
            help_action.triggered.connect(self.show_help)

    def createPopupMenu(self) -> QMenu | None:
        """Dock context menu without the fixed command dock (it cannot be hidden)."""
        menu = super().createPopupMenu()
        if menu is not None:
            command_action = self._command_dock.toggleViewAction()
            if command_action is not None:
                menu.removeAction(command_action)
        return menu

    def _tool_action(
        self,
        toolbar: QToolBar,
        text: str,
        icon_name: str,
        shortcut: str | None,
        handler: Any,
        tip: str | None = None,
        checkable: bool = False,
    ) -> QAction:
        """Add one toolbar action with icon, shortcut and a name+shortcut tooltip."""
        action = QAction(icon(icon_name, self._theme), text, self)
        if shortcut is not None:
            action.setShortcut(QKeySequence(shortcut))
        if checkable:
            action.setCheckable(True)
            action.toggled.connect(handler)
        else:
            action.triggered.connect(handler)
        action.setToolTip(tip or (f"{text} ({shortcut})" if shortcut else text))
        toolbar.addAction(action)
        self._icon_actions.append((action, icon_name))
        return action

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("Chính")
        toolbar.setIconSize(QSize(18, 18))
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.addToolBar(toolbar)
        io_button = QToolButton()
        io_button.setText("Nhập/Xuất")
        io_button.setIcon(icon("import"))
        io_button.setToolTip("Nhập/Xuất DXF, Excel, DB")
        io_menu = QMenu(self)
        for label, handler in (
            ("Xuất DXF", self.export_dxf_dialog),
            ("Nhập DXF", self.import_dxf_dialog),
            ("Xuất Excel", self.export_excel_dialog),
            ("Nhập Excel", self.import_excel_dialog),
            ("Lưu DB", self.save_db_dialog),
            ("Mở DB", self.open_db_dialog),
        ):
            action = io_menu.addAction(label)
            if action is not None:
                action.triggered.connect(handler)
        io_button.setMenu(io_menu)
        io_button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        toolbar.addWidget(io_button)
        self._tool_action(toolbar, "Mở", "file-open", "Ctrl+O", self.open_dialog)
        self._tool_action(toolbar, "Lưu", "file-save", "Ctrl+S", self.save_dialog)
        toolbar.addSeparator()
        undo_action = self.undo_stack.createUndoAction(self, "Undo")
        if undo_action is not None:
            undo_action.setShortcut(QKeySequence.StandardKey.Undo)
            undo_action.setIcon(icon("edit-undo"))
            undo_action.setToolTip("Hoàn tác (Ctrl+Z)")
            toolbar.addAction(undo_action)
        redo_action = self.undo_stack.createRedoAction(self, "Redo")
        if redo_action is not None:
            redo_action.setShortcut(QKeySequence.StandardKey.Redo)
            redo_action.setIcon(icon("edit-redo"))
            redo_action.setToolTip("Làm lại (Ctrl+Y)")
            toolbar.addAction(redo_action)
        self._tool_action(toolbar, "Sao chép", "edit-copy", "Ctrl+C", self.copy_selection)
        self._tool_action(toolbar, "Dán", "edit-paste", "Ctrl+V", self.paste_clipboard)
        self._tool_action(toolbar, "Nhân đôi", "edit-duplicate", "Ctrl+D", self.duplicate_selection)
        self._tool_action(toolbar, "Xoá", "edit-delete", "Delete", self.delete_selection)
        self._tool_action(
            toolbar, "Khoá", "lock", "Ctrl+L", self.toggle_lock_selected,
            tip="Khoá/mở khoá nút đang chọn (Ctrl+L)",
        )
        toolbar.addSeparator()
        wire_action = self._tool_action(
            toolbar, "Wire mode", "wire", "W", self.set_wire_mode,
            tip="Nối dây: bật rồi click pin → pin (W)", checkable=True,
        )
        self._wire_action = wire_action
        self._tool_action(toolbar, "Fit", "fit", "Home", self._canvas.fit)
        self._tool_action(toolbar, "Zoom chọn", "zoom-select", None, self._canvas.zoom_to_selection)
        toolbar.addSeparator()
        grid_action = self._tool_action(
            toolbar, "Lưới", "grid", "F7", self.set_grid_visible,
            tip="Bật/tắt lưới mm (F7)", checkable=True,
        )
        grid_action.setChecked(True)
        self._grid_action = grid_action
        snap_action = self._tool_action(
            toolbar, "Bắt điểm", "snap", "F3", self.set_object_snap,
            tip="Bắt điểm đối tượng (F3)", checkable=True,
        )
        snap_action.setChecked(True)
        self._snap_action = snap_action
        ortho_action = self._tool_action(
            toolbar, "Trực giao", "ortho", "F8", self.set_ortho,
            tip="Ràng buộc trực giao (F8)", checkable=True,
        )
        self._ortho_action = ortho_action
        toolbar.addSeparator()
        self._tool_action(toolbar, "Kiểm tra", "validate", "F5", self.run_validation)
        self._tool_action(
            toolbar, "Căn trái", "align-left", None, lambda: self.align_selected("left")
        )
        self._tool_action(
            toolbar, "Căn trên", "align-top", None, lambda: self.align_selected("top")
        )
        self._tool_action(toolbar, "Tự sắp xếp", "auto-layout", None, self.auto_layout)
        self._tool_action(toolbar, "JIG", "jig", None, self.open_jig_dialog)
        toolbar.addSeparator()
        self._tool_action(toolbar, "Xuất PNG", "export", None, self.export_png_dialog)
        self._tool_action(toolbar, "Xuất CSV", "export", None, self.export_csv_dialog)
        toolbar.addSeparator()
        self._find_edit = QLineEdit()
        self._find_edit.setPlaceholderText("Tìm nút...")
        self._find_edit.setMaximumWidth(150)
        self._find_edit.returnPressed.connect(self.find_node)
        toolbar.addWidget(self._find_edit)
        self._tool_action(toolbar, "Trợ giúp", "help", "F1", self.show_help)

    def _on_coords(self, x: float, y: float) -> None:
        self._coords_label.setText(f"x: {x:.1f} mm  y: {y:.1f} mm")

    def _on_zoom_changed(self, scale: float) -> None:
        self._zoom_label.setText(f"Zoom: {scale * 100:.0f}%")

    def _wire_length(self, wire: Wire) -> float:
        """Return the routed length of a wire in millimetres."""
        start = self._pin_scene_pos(wire.endpoint_a)
        end = self._pin_scene_pos(wire.endpoint_b)
        if start is None or end is None:
            return 0.0
        points = route_points(start, end, self.wire_bends.get(wire.id))
        return wire_length(points)

    def _scene(self) -> QGraphicsScene:
        """Return the canvas scene (never None after construction)."""
        scene = self._canvas.scene()
        assert scene is not None
        return scene

    def _status(self, message: str) -> None:
        """Show a message in the status bar when it exists."""
        bar = self.statusBar()
        if bar is not None:
            bar.showMessage(message)

    def status_message(self, message: str) -> None:
        """Public alias of ``_status`` for the canvas (selection feedback)."""
        self._status(message)

    def _status_toggle(
        self, text: str, handler: Any, tooltip: str, checked: bool = True
    ) -> QToolButton:
        """Build a checkable status-bar toggle button wired to *handler*."""
        button = QToolButton()
        button.setText(text)
        button.setCheckable(True)
        button.setChecked(checked)
        button.setToolTip(tooltip)
        button.setStyleSheet(
            "QToolButton { border: 1px solid #b0bec5; border-radius: 3px;"
            " padding: 1px 6px; color: #78909c; background: #eceff1; }"
            "QToolButton:checked { color: #ffffff; background: #1565c0;"
            " border-color: #0d47a1; font-weight: bold; }"
            "QToolButton:hover { border-color: #1565c0; }"
        )
        button.toggled.connect(handler)
        return button

    # ---------------------------------------------------------- command line
    def command_active(self) -> bool:
        """Return True while a command waits for input (canvas picks points)."""
        return self._active_command is not None

    def run_command(self, text: str) -> None:
        """Handle one command-line entry (alias, point, angle or repeat)."""
        stripped = text.strip()
        if not stripped:
            if self._active_command is not None:
                return
            if self._last_command:
                self.run_command(self._last_command)
            return
        if self._active_command is not None:
            if self._feed_active_command(stripped):
                return
            self.cancel_command()
        parsed = parse_command(stripped)
        if parsed is None:
            self._status(f"Lệnh không hợp lệ: {stripped} (F1 để xem trợ giúp)")
            return
        name, args = parsed
        self._last_command = stripped
        self._dispatch_command(name, args)

    def _feed_active_command(self, text: str) -> bool:
        """Feed typed input (point/angle) to the running command; False if invalid."""
        command = self._active_command
        if command in ("MOVE", "COPY", "MIRROR"):
            point = parse_point(text)
            if point is None:
                return False
            x, y, relative = point
            if relative and self._command_points:
                base_x, base_y = self._command_points[-1]
                x, y = base_x + x, base_y + y
            self._on_point_picked(x, y)
            return True
        if command == "ROTATE":
            if not self._command_points:
                point = parse_point(text)
                if point is None:
                    return False
                x, y, relative = point
                if relative and self._command_points:
                    base_x, base_y = self._command_points[-1]
                    x, y = base_x + x, base_y + y
                self._on_point_picked(x, y)
                return True
            angle = parse_number(text)
            if angle is None:
                return False
            self._command_rotate(angle)
            return True
        return False

    def _dispatch_command(self, name: str, args: list[str]) -> None:
        """Run a canonical command (aliases already resolved)."""
        if name == "MOVE":
            self._start_command("MOVE", "M — Chọn điểm gốc:")
        elif name == "COPY":
            self._start_command("COPY", "CO — Chọn điểm gốc:")
        elif name == "ROTATE":
            self._start_command("ROTATE", "RO — Chọn tâm xoay:")
        elif name == "MIRROR":
            self._start_command("MIRROR", "MI — Chọn điểm thứ nhất của trục:")
        elif name == "WIRE":
            self.set_wire_mode(not self._canvas.wire_mode())
            self._status(
                "Wire mode: BẬT — click pin → click pin" if self._canvas.wire_mode()
                else "Wire mode: TẮT"
            )
        elif name == "ERASE":
            self.delete_selection()
        elif name == "UNDO":
            self.undo_stack.undo()
        elif name == "REDO":
            self.undo_stack.redo()
        elif name == "FIT":
            self._canvas.fit()
        elif name == "GRID":
            self.set_grid_visible(not self._canvas.grid_visible())
        elif name == "ORTHO":
            self.set_ortho(not self._ortho)
        elif name == "SNAP":
            self.set_object_snap(not self._object_snap)
        elif name == "ALIGN":
            self.align_selected("left")
        elif name == "DISTRIBUTE":
            self.distribute_selected()
        elif name == "VALIDATE":
            self.run_validation()
        elif name == "HELP":
            self.show_help()

    def _start_command(self, name: str, prompt: str) -> None:
        """Begin a multi-step command and show its first prompt."""
        self._active_command = name
        self._command_points = []
        self._command_prompt.setText(prompt)
        self._status(prompt)
        self._canvas.setFocus()

    def _finish_command(self) -> None:
        """End the running command and reset the prompt."""
        self._active_command = None
        self._command_points = []
        self._command_prompt.setText("Lệnh:")

    def cancel_command(self) -> None:
        """Esc: cancel the running command (no-op when idle)."""
        if self._active_command is None:
            return
        self._status(f"Đã huỷ {self._active_command}")
        self._finish_command()

    def _on_point_picked(self, x: float, y: float) -> None:
        """Feed a picked point (mouse or typed) to the running command."""
        if self._active_command is None:
            return
        if self._ortho and self._command_points:
            prev_x, prev_y = self._command_points[-1]
            if abs(x - prev_x) >= abs(y - prev_y):
                y = prev_y
            else:
                x = prev_x
        self._command_points.append((x, y))
        command = self._active_command
        if command in ("MOVE", "COPY"):
            if len(self._command_points) == 1:
                self._command_prompt.setText(f"{command} — Chọn điểm đích:")
                self._status(f"{command} — Chọn điểm đích:")
            else:
                base, dest = self._command_points[0], self._command_points[1]
                if command == "MOVE":
                    self._command_move(base, dest)
                else:
                    self._command_copy(base, dest)
                self._finish_command()
        elif command == "ROTATE":
            if len(self._command_points) == 1:
                self._command_prompt.setText("RO — Nhập góc xoay (độ):")
                self._status("RO — Nhập góc xoay (độ), ví dụ 90")
        elif command == "MIRROR":
            if len(self._command_points) == 1:
                self._command_prompt.setText("MI — Chọn điểm thứ hai của trục:")
                self._status("MI — Chọn điểm thứ hai của trục:")
            else:
                self._command_mirror(self._command_points[0], self._command_points[1])
                self._finish_command()

    def _selected_node_ids(self) -> list[str]:
        """Return the ids of the selected node items."""
        return [
            item.node_id for item in self._scene().selectedItems() if isinstance(item, NodeItem)
        ]

    def _movable_node_ids(self) -> list[str]:
        """Return the selected node ids that are not locked (node or layer lock)."""
        movable: list[str] = []
        for item in self._scene().selectedItems():
            if not isinstance(item, NodeItem):
                continue
            node = self.project.nodes.get(item.node_id)
            if node is None:
                continue
            if node.locked or self.project.layer(node.layer).locked:
                continue
            movable.append(item.node_id)
        return movable

    def _command_move(self, base: tuple[float, float], dest: tuple[float, float]) -> None:
        """Move the selected nodes by the base->dest vector (undoable)."""
        node_ids = self._movable_node_ids()
        if not node_ids:
            self._status("Chọn đối tượng trước khi di chuyển")
            return
        dx = dest[0] - base[0]
        dy = dest[1] - base[1]
        moves: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
        for node_id in node_ids:
            old = self.layout_model.get(node_id)
            moves.append((node_id, old, (old[0] + dx, old[1] + dy)))
        self.undo_stack.push(AlignNodesCommand(self, moves, "Di chuyển"))
        self._status(f"Đã di chuyển {len(moves)} nút")

    def _command_copy(self, base: tuple[float, float], dest: tuple[float, float]) -> None:
        """Copy the selected nodes (and wires between them) by base->dest (undoable)."""
        node_ids = self._selected_node_ids()
        if not node_ids:
            self._status("Chọn đối tượng trước khi sao chép")
            return
        dx = dest[0] - base[0]
        dy = dest[1] - base[1]
        id_map: dict[str, str] = {}
        pin_map: dict[str, str] = {}
        new_nodes: list[tuple[Node, float, float]] = []
        for node_id in node_ids:
            node = self.project.nodes.get(node_id)
            if node is None:
                continue
            clone = Node(id=new_id(), kind=node.kind, name=f"{node.name} (copy)", pins=[])
            id_map[node.id] = clone.id
            for pin in node.pins:
                new_pin = Pin(id=new_id(), code=pin.code, signal_name=pin.signal_name)
                pin_map[pin.id] = new_pin.id
                clone.pins.append(new_pin)
            x, y = self.layout_model.get(node_id)
            new_nodes.append((clone, x + dx, y + dy))
        new_wires: list[Wire] = []
        for wire in self.project.wires.values():
            if wire.endpoint_a.node_id in id_map and wire.endpoint_b.node_id in id_map:
                new_wires.append(
                    Wire(
                        id=new_id(),
                        endpoint_a=Endpoint(
                            id_map[wire.endpoint_a.node_id], pin_map[wire.endpoint_a.pin_id]
                        ),
                        endpoint_b=Endpoint(
                            id_map[wire.endpoint_b.node_id], pin_map[wire.endpoint_b.pin_id]
                        ),
                        wire_number=wire.wire_number,
                        segment_ref=wire.segment_ref,
                        cross_section=wire.cross_section,
                        color=wire.color,
                        wire_type=wire.wire_type,
                    )
                )
        self.undo_stack.push(PasteCommand(self, new_nodes, new_wires))
        self._status(f"Đã sao chép {len(new_nodes)} nút, {len(new_wires)} dây")

    def _command_rotate(self, angle_deg: float) -> None:
        """Rotate the selected nodes around the picked base point (undoable)."""
        node_ids = self._movable_node_ids()
        if not node_ids or not self._command_points:
            self._status("Chọn đối tượng trước khi xoay")
            self._finish_command()
            return
        cx, cy = self._command_points[0]
        moves: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
        for node_id in node_ids:
            old = self.layout_model.get(node_id)
            new_x, new_y = rotate_point(old[0], old[1], cx, cy, angle_deg)
            moves.append((node_id, old, (round(new_x, 1), round(new_y, 1))))
        self.undo_stack.push(AlignNodesCommand(self, moves, "Xoay"))
        self._status(f"Đã xoay {len(moves)} nút {angle_deg:g}°")
        self._finish_command()

    def _command_mirror(self, first: tuple[float, float], second: tuple[float, float]) -> None:
        """Mirror the selected nodes across the first->second axis (undoable)."""
        node_ids = self._movable_node_ids()
        if not node_ids:
            self._status("Chọn đối tượng trước khi lật")
            return
        moves: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
        for node_id in node_ids:
            old = self.layout_model.get(node_id)
            new_x, new_y = mirror_point(old[0], old[1], first[0], first[1], second[0], second[1])
            moves.append((node_id, old, (round(new_x, 1), round(new_y, 1))))
        self.undo_stack.push(AlignNodesCommand(self, moves, "Lật"))
        self._status(f"Đã lật {len(moves)} nút")

    def distribute_selected(self) -> None:
        """Spread 3+ selected nodes evenly along X between the outer two (undoable)."""
        node_ids = self._movable_node_ids()
        if len(node_ids) < 3:
            self._status("Cần chọn ít nhất 3 nút để dàn đều")
            return
        positions = sorted(
            ((node_id, self.layout_model.get(node_id)) for node_id in node_ids),
            key=lambda item: item[1][0],
        )
        first_x = positions[0][1][0]
        last_x = positions[-1][1][0]
        step = (last_x - first_x) / (len(positions) - 1)
        moves: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
        for index, (node_id, old) in enumerate(positions):
            if index == 0 or index == len(positions) - 1:
                continue
            new = (round(first_x + step * index, 1), old[1])
            if new != old:
                moves.append((node_id, old, new))
        if not moves:
            self._status("Dàn đều: các nút đã đều nhau")
            return
        self.undo_stack.push(AlignNodesCommand(self, moves, "Dàn đều"))
        self._status(f"Đã dàn đều {len(moves)} nút")

    def set_wire_mode(self, enabled: bool) -> None:
        """Turn wire mode on/off and keep the toolbar toggle in sync."""
        self._canvas.set_wire_mode(enabled)
        action = getattr(self, "_wire_action", None)
        if action is not None and action.isChecked() != enabled:
            action.blockSignals(True)
            action.setChecked(enabled)
            action.blockSignals(False)

    def set_ortho(self, enabled: bool) -> None:
        """Turn the ortho constraint on/off (F8) and sync the status button."""
        self._ortho = enabled
        button = getattr(self, "_ortho_button", None)
        if button is not None and button.isChecked() != enabled:
            button.blockSignals(True)
            button.setChecked(enabled)
            button.blockSignals(False)
        action = getattr(self, "_ortho_action", None)
        if action is not None and action.isChecked() != enabled:
            action.blockSignals(True)
            action.setChecked(enabled)
            action.blockSignals(False)
        self._status(f"ORTHO: {'BẬT' if enabled else 'TẮT'}")

    def ortho(self) -> bool:
        """Return True when the ortho constraint is active."""
        return self._ortho

    def set_object_snap(self, enabled: bool) -> None:
        """Turn object snap on/off (F3) and sync the status button."""
        self._object_snap = enabled
        button = getattr(self, "_snap_button", None)
        if button is not None and button.isChecked() != enabled:
            button.blockSignals(True)
            button.setChecked(enabled)
            button.blockSignals(False)
        action = getattr(self, "_snap_action", None)
        if action is not None and action.isChecked() != enabled:
            action.blockSignals(True)
            action.setChecked(enabled)
            action.blockSignals(False)
        self._status(f"SNAP: {'BẬT' if enabled else 'TẮT'}")

    def object_snap(self) -> bool:
        """Return True when object snap is active."""
        return self._object_snap

    def snap_candidates(self) -> list[SnapCandidate]:
        """Return every snappable point: pins, wire ends/midpoints, intersections, centres."""
        candidates: list[SnapCandidate] = []
        for node_id, item in self._node_items.items():
            node = self.project.nodes.get(node_id)
            if node is None:
                continue
            for pin_item in item.pins:
                pos = pin_item.scenePos()
                candidates.append(SnapCandidate("PIN", pos.x(), pos.y()))
            origin = item.scenePos()
            width, height = node_size(node)
            candidates.append(
                SnapCandidate("CENTER", origin.x() + width / 2, origin.y() + height / 2)
            )
        routes: list[list[tuple[float, float]]] = []
        for wire in self.project.wires.values():
            start = self._pin_scene_pos(wire.endpoint_a)
            end = self._pin_scene_pos(wire.endpoint_b)
            if start is None or end is None:
                continue
            points = route_points(start, end, self.wire_bends.get(wire.id))
            routes.append(points)
            mid = polyline_midpoint(points)
            if mid is not None:
                candidates.append(SnapCandidate("MIDPOINT", mid[0], mid[1]))
            candidates.append(SnapCandidate("ENDPOINT", points[0][0], points[0][1]))
            candidates.append(SnapCandidate("ENDPOINT", points[-1][0], points[-1][1]))
        for index, first in enumerate(routes):
            for second in routes[index + 1 :]:
                for point in polyline_intersections(first, second):
                    candidates.append(SnapCandidate("INTERSECTION", point[0], point[1]))
        return candidates

    def snap_at(self, x: float, y: float) -> tuple[float, float] | None:
        """Return the snapped point near (x, y) when object snap is on."""
        if not self._object_snap:
            return None
        result = find_snap(self.snap_candidates(), x, y)
        if result is None:
            return None
        return result.x, result.y

    def set_grid_visible(self, visible: bool) -> None:
        """Show/hide the grid and keep the toolbar action and status button in sync."""
        self._canvas.set_grid_visible(visible)
        action = getattr(self, "_grid_action", None)
        if action is not None and action.isChecked() != visible:
            action.blockSignals(True)
            action.setChecked(visible)
            action.blockSignals(False)
        button = getattr(self, "_grid_button", None)
        if button is not None and button.isChecked() != visible:
            button.blockSignals(True)
            button.setChecked(visible)
            button.blockSignals(False)

    # ------------------------------------------------------------- model ops
    def insert_node(self, node: Node, x: float, y: float) -> None:
        """Add a node to the models and render it."""
        self.project.nodes[node.id] = node
        self.layout_model.set(node.id, x, y)
        item = NodeItem(
            node,
            on_moved=self._on_node_item_moved,
            on_move_finished=self._on_node_move_finished,
            on_double_clicked=self._on_node_double_clicked,
        )
        item.setPos(x, y)
        item.set_palette(canvas_palette(self._theme))
        self._scene().addItem(item)
        self._node_items[node.id] = item
        self._refresh_tables()

    def remove_node(self, node_id: str) -> None:
        """Remove a node, its wires, its pairs and its item."""
        for wire in self.project.wires_for_node(node_id):
            self.remove_wire(wire.id)
        for pair in list(self.project.connector_pairs.values()):
            if pair.node_a_id == node_id or pair.node_b_id == node_id:
                self.remove_connector_pair(pair.id)
        item = self._node_items.pop(node_id, None)
        if item is not None:
            self._scene().removeItem(item)
        self.project.nodes.pop(node_id, None)
        self.layout_model.remove(node_id)
        self._pinned_nodes.discard(node_id)
        self._refresh_tables()

    def insert_wire(self, wire: Wire) -> None:
        """Add a wire to the models and render it."""
        self.project.wires[wire.id] = wire
        item = self._make_wire_item(wire.id)
        self._scene().addItem(item)
        self._wire_items[wire.id] = item
        self.refresh_wire(wire.id)
        self._refresh_tables()

    def _make_wire_item(self, wire_id: str) -> WireItem:
        """Build a WireItem wired to the bend-drag callbacks."""
        item = WireItem(wire_id)
        item.set_bend_callbacks(self._on_bend_dragged, self._on_bend_drag_finished)
        item.set_palette(canvas_palette(self._theme))
        return item

    def _on_bend_dragged(self, wire_id: str, mid_x: float) -> None:
        """Live-update the bend while the handle is dragged (no undo step yet)."""
        self.wire_bends[wire_id] = mid_x
        self.refresh_wire(wire_id)

    def _on_bend_drag_finished(
        self, wire_id: str, mid_x: float, before: float | None
    ) -> None:
        """Push one undoable bend command after the handle drag ends."""
        if before is not None and abs(before - mid_x) < 1e-9:
            return
        self.wire_bends.pop(wire_id, None)
        self.undo_stack.push(SetWireBendCommand(self, wire_id, before, mid_x))
        self._status(f"Đã chỉnh điểm uốn dây {mid_x:.0f} mm")

    def remove_wire(self, wire_id: str) -> None:
        """Remove a wire and its item."""
        item = self._wire_items.pop(wire_id, None)
        if item is not None:
            self._scene().removeItem(item)
        self.project.wires.pop(wire_id, None)
        self.wire_bends.pop(wire_id, None)
        self._refresh_tables()

    def insert_connector_pair(self, pair: ConnectorPair) -> None:
        """Add a connector pair to the model and render its dashed link."""
        self.project.connector_pairs[pair.id] = pair
        item = PairItem(pair.id)
        self._scene().addItem(item)
        self._pair_items[pair.id] = item
        self.refresh_pair(pair.id)
        self._refresh_tables()

    def remove_connector_pair(self, pair_id: str) -> None:
        """Remove a connector pair and its item."""
        item = self._pair_items.pop(pair_id, None)
        if item is not None:
            self._scene().removeItem(item)
        self.project.connector_pairs.pop(pair_id, None)
        self._refresh_tables()

    def refresh_pair(self, pair_id: str) -> None:
        """Recompute the dashed link between the two connector halves."""
        pair = self.project.connector_pairs.get(pair_id)
        item = self._pair_items.get(pair_id)
        if pair is None or item is None:
            return
        start_item = self._node_items.get(pair.node_a_id)
        end_item = self._node_items.get(pair.node_b_id)
        if start_item is None or end_item is None:
            return
        start = start_item.scenePos()
        end = end_item.scenePos()
        item.set_link((start.x(), start.y()), (end.x(), end.y()), pair.name)

    def refresh_all_pairs(self) -> None:
        """Recompute every connector-pair link."""
        for pair_id in list(self._pair_items):
            self.refresh_pair(pair_id)

    def open_connector_pair_dialog(self) -> None:
        """Open the connector-pair dialog and push an undoable command."""
        dialog = ConnectorPairDialog(self.project, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        links = dialog.selected_links()
        if not links:
            return
        pair = self.project.add_connector_pair(
            dialog.node_a_id(), dialog.node_b_id(), links, name=dialog.pair_name()
        )
        self.project.connector_pairs.pop(pair.id)
        self.undo_stack.push(AddConnectorPairCommand(self, pair))
        self._status(f"Đã nối cặp connector {pair.name}")

    def set_node_position(self, node_id: str, x: float, y: float) -> None:
        """Move a node (layout + item); wires follow via the item callback."""
        self.layout_model.set(node_id, x, y)
        item = self._node_items.get(node_id)
        if item is not None:
            item.setPos(x, y)

    def set_node_name(self, node_id: str, name: str) -> None:
        """Rename a node and re-render it."""
        node = self.project.nodes.get(node_id)
        if node is None:
            return
        node.name = name
        item = self._node_items.get(node_id)
        if item is not None:
            self._scene().removeItem(item)
            replacement = NodeItem(
                node,
                on_moved=self._on_node_item_moved,
                on_move_finished=self._on_node_move_finished,
                on_double_clicked=self._on_node_double_clicked,
            )
            x, y = self.layout_model.get(node_id)
            replacement.setPos(x, y)
            self._scene().addItem(replacement)
            self._node_items[node_id] = replacement
        self._refresh_tables()

    def set_wire_field(self, wire_id: str, field: str, value: str) -> None:
        """Set one wire attribute and refresh its label."""
        wire = self.project.wires.get(wire_id)
        if wire is None:
            return
        setattr(wire, field, value)
        self.refresh_wire(wire_id)
        self._refresh_tables()
        if self._properties.isVisible():
            self._properties.show_wire(
                wire,
                self.project.endpoint_label(wire.endpoint_a),
                self.project.endpoint_label(wire.endpoint_b),
                self.wire_bends.get(wire_id),
            )

    def set_wire_bend(self, wire_id: str, mid_x: float | None) -> None:
        """Set or clear the bend point of a wire."""
        if mid_x is None:
            self.wire_bends.pop(wire_id, None)
        else:
            self.wire_bends[wire_id] = mid_x
        self.refresh_wire(wire_id)

    # ------------------------------------------------------------- rendering
    def _pin_scene_pos(self, endpoint: Endpoint) -> tuple[float, float] | None:
        item = self._node_items.get(endpoint.node_id)
        if item is None:
            return None
        for pin_item in item.pins:
            if pin_item.pin_id == endpoint.pin_id:
                pos = pin_item.scenePos()
                return pos.x(), pos.y()
        return None

    def refresh_wire(self, wire_id: str) -> None:
        """Recompute the route and label of one wire."""
        wire = self.project.wires.get(wire_id)
        item = self._wire_items.get(wire_id)
        if wire is None or item is None:
            return
        start = self._pin_scene_pos(wire.endpoint_a)
        end = self._pin_scene_pos(wire.endpoint_b)
        if start is None or end is None:
            return
        points = route_points(start, end, self.wire_bends.get(wire_id))
        item.set_route(points, format_wire_label(wire, self.label_template))
        item.set_bend_value(self.wire_bends.get(wire_id))
        item.set_color(wire.color)

    def refresh_all_wires(self) -> None:
        """Recompute every wire route."""
        for wire_id in list(self._wire_items):
            self.refresh_wire(wire_id)

    def _on_node_item_moved(self, item: NodeItem) -> None:
        self.layout_model.set(item.node_id, item.pos().x(), item.pos().y())
        for wire in self.project.wires_for_node(item.node_id):
            self.refresh_wire(wire.id)
        for pair in self.project.connector_pairs.values():
            if pair.node_a_id == item.node_id or pair.node_b_id == item.node_id:
                self.refresh_pair(pair.id)

    def _on_node_move_finished(
        self, node_id: str, old: tuple[float, float], new: tuple[float, float]
    ) -> None:
        self.undo_stack.push(MoveNodeCommand(self, node_id, old, new))

    def _refresh_tables(self) -> None:
        pin_to_wire: dict[tuple[str, str], Wire] = {}
        for wire in self.project.wires.values():
            pin_to_wire.setdefault(
                (wire.endpoint_a.node_id, wire.endpoint_a.pin_id), wire
            )
            pin_to_wire.setdefault(
                (wire.endpoint_b.node_id, wire.endpoint_b.pin_id), wire
            )
        pin_rows: list[tuple[str, str, str, str, str, str, str, str]] = []
        for node in self.project.nodes.values():
            for pin in node.pins:
                pin_wire = pin_to_wire.get((node.id, pin.id))
                wire_label = ""
                colour = ""
                wire_type = ""
                pin_length = ""
                if pin_wire is not None:
                    wire_label = format_wire_label(pin_wire, self.label_template)
                    colour = pin_wire.color
                    wire_type = pin_wire.wire_type
                    pin_length = f"{self._wire_length(pin_wire):.1f}"
                pin_rows.append(
                    (
                        node.id,
                        node.name,
                        pin.code,
                        pin.signal_name,
                        wire_label,
                        colour,
                        wire_type,
                        pin_length,
                    )
                )
        fill_pin_table(self._pin_table, pin_rows)
        wire_rows: list[tuple[str, str, str, str, str]] = []
        total_length = 0.0
        for wire in self.project.wires.values():
            length = self._wire_length(wire)
            total_length += length
            wire_rows.append(
                (
                    wire.id,
                    format_wire_label(wire, self.label_template),
                    self.project.endpoint_label(wire.endpoint_a),
                    self.project.endpoint_label(wire.endpoint_b),
                    f"{length:.1f}",
                )
            )
        fill_wire_table(self._wire_table, wire_rows)
        self._stats_label.setText(
            f"{len(self.project.nodes)} nút · {len(self.project.wires)} dây · {total_length:.0f} mm"
        )
        self._update_title_block()
        self._refresh_topology()
        self._refresh_project_tree()

    def _refresh_topology(self) -> None:
        """Rebuild the topology tab when it is the visible view."""
        if self._view_tabs.currentWidget() is self._topology_view:
            self._topology_view.refresh(self.project, self.layout_model)
        self._avoid_label_overlap()
        self._refresh_junction_overlay()

    def _refresh_project_tree(self) -> None:
        """Rebuild the project tree (sheets -> nodes) in the left panel."""
        tree = getattr(self, "_project_tree", None)
        if tree is not None:
            self._sync_active_sheet()
            tree.refresh(self.book)

    def _avoid_label_overlap(self) -> None:
        """Nudge wire labels down until no two labels overlap (P3)."""
        placed: list[QRectF] = []
        for wire_item in self._wire_items.values():
            rect = wire_item.label_rect()
            if rect.isEmpty():
                continue
            attempts = 0
            while any(rect.intersects(other) for other in placed) and attempts < 8:
                wire_item.nudge_label(6.0)
                rect = wire_item.label_rect()
                attempts += 1
            placed.append(rect)

    def junction_points(self) -> list[tuple[float, float]]:
        """Return pin positions where two or more wires meet (connection dots)."""
        usage: dict[tuple[str, str], int] = {}
        for wire in self.project.wires.values():
            for endpoint in (wire.endpoint_a, wire.endpoint_b):
                key = (endpoint.node_id, endpoint.pin_id)
                usage[key] = usage.get(key, 0) + 1
        points: list[tuple[float, float]] = []
        for (node_id, pin_id), count in usage.items():
            if count < 2:
                continue
            pos = self._pin_scene_pos(Endpoint(node_id, pin_id))
            if pos is not None:
                points.append(pos)
        return points

    def crossing_points(self) -> list[tuple[float, float]]:
        """Return wire-route intersections that are not junctions (crossings)."""
        routes: list[list[tuple[float, float]]] = []
        for wire in self.project.wires.values():
            start = self._pin_scene_pos(wire.endpoint_a)
            end = self._pin_scene_pos(wire.endpoint_b)
            if start is None or end is None:
                continue
            routes.append(route_points(start, end, self.wire_bends.get(wire.id)))
        junctions = self.junction_points()
        crossings: list[tuple[float, float]] = []
        for index, first in enumerate(routes):
            for second in routes[index + 1 :]:
                for point in polyline_intersections(first, second):
                    if any(
                        abs(point[0] - jx) < 1.0 and abs(point[1] - jy) < 1.0
                        for jx, jy in junctions
                    ):
                        continue
                    crossings.append(point)
        return crossings

    def _refresh_junction_overlay(self) -> None:
        """Push junction/crossing points to the canvas overlay."""
        self._canvas.set_overlay_points(self.junction_points(), self.crossing_points())

    def _on_view_tab_changed(self, index: int) -> None:
        """Refresh the topology graph when the user switches to it."""
        if self._view_tabs.widget(index) is self._topology_view:
            self._topology_view.refresh(self.project, self.layout_model)
            self._topology_view.fit()

    def show_topology(self) -> None:
        """Switch to the Topology tab (tests/menu)."""
        self._view_tabs.setCurrentWidget(self._topology_view)
        self._topology_view.refresh(self.project, self.layout_model)
        self._topology_view.fit()

    def show_schematic(self) -> None:
        """Switch to the Schematic tab (tests/menu)."""
        self._view_tabs.setCurrentWidget(self._canvas)

    # -------------------------------------------------------------- actions
    def _unique_node_name(self, kind: str) -> str:
        """Return a unique device name for *kind* (ECU-1, ECU-2, ...)."""
        existing = {node.name for node in self.project.nodes.values()}
        if kind not in existing:
            return kind
        index = 2
        while f"{kind}-{index}" in existing:
            index += 1
        return f"{kind}-{index}"

    def on_drop(self, kind: str, x: float, y: float) -> None:
        """Handle a palette drop: create the node at the nearest free spot (F7)."""
        if kind not in DEFAULT_PINS:
            self._status(f"Loại nút không hợp lệ: {kind}")
            return
        node = Node(
            id=new_id(),
            kind=kind,
            name=self._unique_node_name(kind),
            pins=[
                Pin(id=new_id(), code=code, signal_name=signal)
                for code, signal in DEFAULT_PINS[kind]
            ],
        )
        free_x, free_y = find_free_position(self.project, self.layout_model, node, x, y)
        self.undo_stack.push(AddNodeCommand(self, node, free_x, free_y))
        self._status(f"Đã thả {kind} tại ({free_x:.0f}, {free_y:.0f}) mm")

    def create_wire(self, pin_a: PinItem, pin_b: PinItem) -> None:
        """Create a wire between two clicked pins (F2)."""
        if pin_a.node_id == pin_b.node_id and pin_a.pin_id == pin_b.pin_id:
            return
        wire = Wire(
            id=new_id(),
            endpoint_a=Endpoint(pin_a.node_id, pin_a.pin_id),
            endpoint_b=Endpoint(pin_b.node_id, pin_b.pin_id),
        )
        self.undo_stack.push(AddWireCommand(self, wire))
        self._status("Đã nối dây")

    def edit_wire_field(self, wire_id: str, field: str, value: str) -> None:
        """Push an undoable wire-field edit."""
        wire = self.project.wires.get(wire_id)
        if wire is None:
            return
        old = str(getattr(wire, field))
        if old == value:
            return
        self.undo_stack.push(EditWireFieldCommand(self, wire_id, field, old, value))

    def edit_node_name(self, node_id: str, name: str) -> None:
        """Push an undoable node rename."""
        node = self.project.nodes.get(node_id)
        if node is None or node.name == name:
            return
        self.undo_stack.push(EditNodeNameCommand(self, node_id, node.name, name))

    def edit_wire_bend(self, wire_id: str, mid_x: float) -> None:
        """Push an undoable bend-point edit."""
        old = self.wire_bends.get(wire_id)
        if old is not None and abs(old - mid_x) < 1e-9:
            return
        self.undo_stack.push(SetWireBendCommand(self, wire_id, old, mid_x))

    def delete_selection(self) -> None:
        """Delete selected nodes and wires (undoable); locked nodes are kept."""
        node_ids = [
            item.node_id
            for item in self._scene().selectedItems()
            if isinstance(item, NodeItem) and not item.is_locked()
        ]
        locked_count = sum(
            1
            for item in self._scene().selectedItems()
            if isinstance(item, NodeItem) and item.is_locked()
        )
        wire_ids = [
            item.wire_id for item in self._scene().selectedItems() if isinstance(item, WireItem)
        ]
        if not node_ids and not wire_ids:
            if locked_count:
                self._status(f"{locked_count} nút đang khoá — mở khoá trước khi xoá")
            return
        nodes = [
            (self.project.nodes[node_id], *self.layout_model.get(node_id))
            for node_id in node_ids
            if node_id in self.project.nodes
        ]
        wires: list[Wire] = []
        seen: set[str] = set()
        for wire_id in wire_ids:
            wire = self.project.wires.get(wire_id)
            if wire is not None and wire.id not in seen:
                wires.append(wire)
                seen.add(wire.id)
        for node_id in node_ids:
            for wire in self.project.wires_for_node(node_id):
                if wire.id not in seen:
                    wires.append(wire)
                    seen.add(wire.id)
        pairs = [
            pair
            for pair in self.project.connector_pairs.values()
            if pair.node_a_id in node_ids or pair.node_b_id in node_ids
        ]
        bends = {wire.id: self.wire_bends[wire.id] for wire in wires if wire.id in self.wire_bends}
        self.undo_stack.push(DeleteSelectionCommand(self, nodes, wires, pairs, bends))
        self._status("Đã xoá đối tượng")

    def set_node_locked(self, node_id: str, locked: bool) -> None:
        """Apply a lock state to the node model and its item (undoable caller)."""
        node = self.project.nodes.get(node_id)
        if node is None:
            return
        node.locked = locked
        item = self._node_items.get(node_id)
        if item is not None:
            item.set_locked(locked)

    # ---------------------------------------------------------------- layers
    def set_node_layer(self, node_id: str, layer_name: str) -> None:
        """Move a node to *layer_name* (undoable caller) and re-apply layer states."""
        node = self.project.nodes.get(node_id)
        if node is None:
            return
        node.layer = layer_name
        self.project.layer(layer_name)
        self._apply_layer_states()
        self._refresh_layers_panel()

    def assign_selected_to_layer(self, layer_name: str) -> None:
        """Move every selected node to *layer_name* (one undoable macro)."""
        items = [item for item in self._scene().selectedItems() if isinstance(item, NodeItem)]
        if not items:
            self._status("Chọn nút trước khi đổi layer")
            return
        self.project.layer(layer_name)
        self.undo_stack.beginMacro(f"Đổi layer sang {layer_name}")
        for item in items:
            node = self.project.nodes.get(item.node_id)
            if node is not None and node.layer != layer_name:
                self.undo_stack.push(
                    SetNodeLayerCommand(self, item.node_id, node.layer, layer_name)
                )
        self.undo_stack.endMacro()
        self._status(f"Đã chuyển {len(items)} nút sang layer {layer_name}")

    def set_layer_visible(self, layer_name: str, visible: bool, refresh_panel: bool = True) -> None:
        """Show/hide every node (and its wires) on *layer_name*."""
        self.project.layer(layer_name).visible = visible
        self._apply_layer_states()
        if refresh_panel:
            self._refresh_layers_panel()
        self._status(f"Layer {layer_name}: {'hiện' if visible else 'ẩn'}")

    def set_layer_locked(self, layer_name: str, locked: bool, refresh_panel: bool = True) -> None:
        """Lock/unlock every node on *layer_name* (no move, no delete)."""
        self.project.layer(layer_name).locked = locked
        self._apply_layer_states()
        if refresh_panel:
            self._refresh_layers_panel()
        self._status(f"Layer {layer_name}: {'khoá' if locked else 'mở khoá'}")

    def layer_locked(self, layer_name: str) -> bool:
        """Return True when *layer_name* is locked (tests)."""
        return self.project.layer(layer_name).locked

    def open_layer_dialog(self) -> None:
        """Ask for a layer name and move the selected nodes there."""
        from PyQt6.QtWidgets import QInputDialog

        name, ok = QInputDialog.getText(
            self, "Chuyển layer", "Tên layer:", text="Schematic"
        )
        if ok and name.strip():
            self.assign_selected_to_layer(name.strip())

    def open_title_block_dialog(self) -> None:
        """Edit the active sheet's name and title-block fields."""
        dialog = TitleBlockDialog(self.book.active(), self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            dialog.apply()
            self._rebuild_sheet_tabs()
            self._update_title_block()
            self._refresh_project_tree()
            self._status("Đã cập nhật khung tên")

    def _apply_layer_states(self) -> None:
        """Apply visibility and effective lock (node lock or layer lock) to items."""
        for node_id, item in self._node_items.items():
            node = self.project.nodes.get(node_id)
            if node is None:
                continue
            layer = self.project.layer(node.layer)
            item.setVisible(layer.visible)
            item.set_locked(node.locked or layer.locked)
        for wire in self.project.wires.values():
            node_a = self.project.nodes.get(wire.endpoint_a.node_id)
            node_b = self.project.nodes.get(wire.endpoint_b.node_id)
            visible = True
            for node in (node_a, node_b):
                if node is not None and not self.project.layer(node.layer).visible:
                    visible = False
            wire_item = self._wire_items.get(wire.id)
            if wire_item is not None:
                wire_item.setVisible(visible)

    def _refresh_layers_panel(self) -> None:
        """Refresh the layer table from the project layers."""
        panel = getattr(self, "_layers_panel", None)
        if panel is not None:
            panel.refresh(list(self.project.layers.values()))

    def toggle_lock_selected(self) -> None:
        """Lock/unlock every selected node (one undoable command per node)."""
        items = [item for item in self._scene().selectedItems() if isinstance(item, NodeItem)]
        if not items:
            self._status("Chọn nút trước khi khoá")
            return
        self.undo_stack.beginMacro("Khoá/mở khoá nút")
        for item in items:
            self.undo_stack.push(SetNodeLockedCommand(self, item.node_id, not item.is_locked()))
        self.undo_stack.endMacro()
        locked = sum(1 for item in items if item.is_locked())
        self._status(f"Đã khoá {locked}/{len(items)} nút")

    def duplicate_selection(self) -> None:
        """Duplicate the first selected node at the nearest free spot (F4)."""
        for item in self._scene().selectedItems():
            if isinstance(item, NodeItem):
                source = self.project.nodes.get(item.node_id)
                if source is None:
                    return
                clone = Node(
                    id=new_id(),
                    kind=source.kind,
                    name=f"{source.name} (copy)",
                    pins=[
                        Pin(id=new_id(), code=pin.code, signal_name=pin.signal_name)
                        for pin in source.pins
                    ],
                )
                x, y = self.layout_model.get(source.id)
                free_x, free_y = find_free_position(
                    self.project, self.layout_model, clone, x + 20.0, y + 20.0
                )
                self.undo_stack.push(DuplicateNodeCommand(self, clone, free_x, free_y))
                self._status("Đã nhân đôi nút")
                return

    # ------------------------------------------------------------- selection
    def _on_selection_changed(self) -> None:
        selected = self._scene().selectedItems()
        node_items = [item for item in selected if isinstance(item, NodeItem)]
        wire_items = [item for item in selected if isinstance(item, WireItem)]
        if len(wire_items) == 1 and not node_items:
            wire = self.project.wires.get(wire_items[0].wire_id)
            if wire is not None:
                self._properties.show_wire(
                    wire,
                    self.project.endpoint_label(wire.endpoint_a),
                    self.project.endpoint_label(wire.endpoint_b),
                    self.wire_bends.get(wire.id),
                )
                row = row_for_id(self._wire_table, wire.id)
                if row >= 0:
                    self._wire_table.selectRow(row)
            return
        if len(node_items) == 1 and not wire_items:
            node = self.project.nodes.get(node_items[0].node_id)
            if node is not None:
                self._properties.show_node(node.id, node.name)
                row = row_for_id(self._pin_table, node.id)
                if row >= 0:
                    self._pin_table.selectRow(row)
            return
        self._properties.clear()

    def select_node_on_canvas(self, node_id: str) -> None:
        """Select a node item from the pin table (F5)."""
        item = self._node_items.get(node_id)
        if item is None:
            return
        self._scene().clearSelection()
        item.setSelected(True)
        self._canvas.ensureVisible(item)

    def select_wire_on_canvas(self, wire_id: str) -> None:
        """Select a wire item from the wire table (F5)."""
        item = self._wire_items.get(wire_id)
        if item is None:
            return
        self._scene().clearSelection()
        item.setSelected(True)
        self._canvas.ensureVisible(item)

    # ------------------------------------------------------ professional ops
    def copy_selection(self) -> None:
        """Copy selected nodes and the wires between them (Ctrl+C)."""
        node_ids = [
            item.node_id for item in self._scene().selectedItems() if isinstance(item, NodeItem)
        ]
        if not node_ids:
            self._status("Chọn nút trước khi sao chép")
            return
        nodes = [
            (self.project.nodes[nid], self.layout_model.get(nid))
            for nid in node_ids
            if nid in self.project.nodes
        ]
        wires = [
            wire
            for wire in self.project.wires.values()
            if wire.endpoint_a.node_id in node_ids and wire.endpoint_b.node_id in node_ids
        ]
        self._clipboard = (nodes, wires)
        self._status(f"Đã sao chép {len(nodes)} nút, {len(wires)} dây")

    def paste_clipboard(self) -> None:
        """Paste copied nodes with new UUIDs at the nearest free spots (Ctrl+V)."""
        if self._clipboard is None:
            self._status("Clipboard trống")
            return
        nodes, wires = self._clipboard
        id_map: dict[str, str] = {}
        pin_map: dict[str, str] = {}
        new_nodes: list[tuple[Node, float, float]] = []
        for node, (x, y) in nodes:
            clone = Node(id=new_id(), kind=node.kind, name=f"{node.name} (copy)", pins=[])
            id_map[node.id] = clone.id
            for pin in node.pins:
                new_pin = Pin(id=new_id(), code=pin.code, signal_name=pin.signal_name)
                pin_map[pin.id] = new_pin.id
                clone.pins.append(new_pin)
            free_x, free_y = find_free_position(
                self.project, self.layout_model, clone, x + 20.0, y + 20.0
            )
            new_nodes.append((clone, free_x, free_y))
        new_wires: list[Wire] = []
        for wire in wires:
            new_wires.append(
                Wire(
                    id=new_id(),
                    endpoint_a=Endpoint(
                        id_map[wire.endpoint_a.node_id], pin_map[wire.endpoint_a.pin_id]
                    ),
                    endpoint_b=Endpoint(
                        id_map[wire.endpoint_b.node_id], pin_map[wire.endpoint_b.pin_id]
                    ),
                    wire_number=wire.wire_number,
                    segment_ref=wire.segment_ref,
                    cross_section=wire.cross_section,
                    color=wire.color,
                    wire_type=wire.wire_type,
                )
            )
        self.undo_stack.push(PasteCommand(self, new_nodes, new_wires))
        self._status(f"Đã dán {len(new_nodes)} nút, {len(new_wires)} dây")

    def run_validation(self) -> None:
        """Run the data checks, fill the validation tab and mark error nodes (F5)."""
        issues = validate_project(self.project, self.validation_config)
        fill_validation_panel(self._validation_panel, issues)
        error_nodes = {
            issue.node_id for issue in issues if issue.severity == "ERROR" and issue.node_id
        }
        error_wires = {
            issue.wire_id for issue in issues if issue.severity == "ERROR" and issue.wire_id
        }
        for node_id, item in self._node_items.items():
            item.set_error(node_id in error_nodes)
        for wire_id, wire_item in self._wire_items.items():
            wire_item.set_error(wire_id in error_wires)
        errors = sum(1 for issue in issues if issue.severity == "ERROR")
        warnings = sum(1 for issue in issues if issue.severity == "WARNING")
        self._status(f"Kiểm tra: {errors} lỗi, {warnings} cảnh báo")

    def align_selected(self, mode: str) -> None:
        """Align 2+ selected nodes to the left edge or the top edge."""
        node_ids = [
            item.node_id for item in self._scene().selectedItems() if isinstance(item, NodeItem)
        ]
        if len(node_ids) < 2:
            self._status("Cần chọn ít nhất 2 nút để căn chỉnh")
            return
        positions = [(nid, self.layout_model.get(nid)) for nid in node_ids]
        if mode == "left":
            target = min(x for _, (x, _) in positions)
            moves = [(nid, old, (target, old[1])) for nid, old in positions]
        else:
            target = min(y for _, (_, y) in positions)
            moves = [(nid, old, (old[0], target)) for nid, old in positions]
        self.undo_stack.push(AlignNodesCommand(self, moves))

    def auto_layout(self) -> None:
        """Arrange nodes deterministically (sources left, ECU middle, connectors below).

        Pinned nodes keep their position; the whole arrangement is one undo step.
        """
        if not self.project.nodes:
            return
        positions = compute_auto_layout(self.project, self.layout_model, self._pinned_nodes)
        moves: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
        for node_id, new in positions.items():
            old = self.layout_model.get(node_id)
            if old != new:
                moves.append((node_id, old, new))
        if not moves:
            self._status("Tự sắp xếp: không có nút nào cần di chuyển")
            return
        self.undo_stack.push(AlignNodesCommand(self, moves, "Tự sắp xếp"))
        self._canvas.fit()
        self._status(f"Đã tự sắp xếp {len(moves)} nút ({len(self._pinned_nodes)} ghim giữ nguyên)")

    def toggle_pin_selected(self) -> None:
        """Pin/unpin the selected nodes so auto-layout keeps their position."""
        node_ids = [
            item.node_id for item in self._scene().selectedItems() if isinstance(item, NodeItem)
        ]
        if not node_ids:
            self._status("Chọn nút cần ghim vị trí")
            return
        for node_id in node_ids:
            if node_id in self._pinned_nodes:
                self._pinned_nodes.discard(node_id)
            else:
                self._pinned_nodes.add(node_id)
        self._status(f"Đã ghim {len(self._pinned_nodes)} nút")

    def export_png_dialog(self) -> None:
        """Ask for a path and export the schematic as PNG."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất PNG", "", "PNG (*.png)")
        if path:
            ok = self.export_png(Path(path))
            self._status(f"Xuất PNG: {path} ({'OK' if ok else 'LỖI'})")

    def export_png(self, path: Path) -> bool:
        """Render the whole schematic to a PNG file."""
        scene = self._scene()
        rect = scene.itemsBoundingRect()
        if rect.isEmpty():
            return False
        rect = rect.adjusted(-20.0, -20.0, 20.0, 20.0)
        image = QImage(
            int(rect.width() * 2),
            int(rect.height() * 2),
            QImage.Format.Format_ARGB32,
        )
        image.fill(QColor(COLOR_BG))
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        scene.render(painter, QRectF(image.rect()), rect)
        painter.end()
        return image.save(str(path))

    # -------------------------------------------------- find / menu / export
    def find_node(self) -> None:
        """Select the first node whose name contains the search text."""
        text = self._find_edit.text().strip().lower()
        if not text:
            return
        for node in self.project.nodes.values():
            if text in node.name.lower():
                self.select_node_on_canvas(node.id)
                self._status(f"Tìm thấy: {node.name}")
                return
        self._status(f"Không tìm thấy nút chứa '{text}'")

    def build_context_menu(self) -> QMenu:
        """Build the right-click menu (tests call this without exec)."""
        menu = QMenu(self)
        entries = [
            ("Sao chép", self.copy_selection),
            ("Dán", self.paste_clipboard),
            (None, None),
            ("Nhân đôi", self.duplicate_selection),
            ("Xoá", self.delete_selection),
            (None, None),
            ("Ghim vị trí / Bỏ ghim", self.toggle_pin_selected),
            ("Zoom chọn", self._canvas.zoom_to_selection),
            ("Kiểm tra", self.run_validation),
        ]
        for label, handler in entries:
            if label is None:
                menu.addSeparator()
                continue
            action = menu.addAction(label)
            if action is not None and handler is not None:
                action.triggered.connect(handler)
        return menu

    def show_context_menu(self, global_pos: Any) -> None:
        """Show the right-click menu at *global_pos*."""
        menu = self.build_context_menu()
        menu.exec(global_pos)

    def export_csv_dialog(self) -> None:
        """Ask for a path and export the wire list as CSV."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất CSV", "", "CSV (*.csv)")
        if path:
            ok = self.export_csv(Path(path))
            self._status(f"Xuất CSV: {path} ({'OK' if ok else 'LỖI'})")

    def export_csv(self, path: Path) -> bool:
        """Write the wire list as CSV (UTF-8 with BOM so Excel opens it)."""
        import csv

        try:
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(
                    [
                        "Nhãn",
                        "Từ",
                        "Tới",
                        "Số đoạn",
                        "Tiết diện",
                        "Màu",
                        "Loại dây",
                        "Dài (mm)",
                    ]
                )
                for wire in self.project.wires.values():
                    writer.writerow(
                        [
                            format_wire_label(wire, self.label_template),
                            self.project.endpoint_label(wire.endpoint_a),
                            self.project.endpoint_label(wire.endpoint_b),
                            wire.segment_ref,
                            wire.cross_section,
                            wire.color,
                            wire.wire_type,
                            f"{self._wire_length(wire):.1f}",
                        ]
                    )
            return True
        except OSError:
            return False

    def shortcut_help_text(self) -> str:
        """Return the shortcut list shown by F1 (kept in sync with the real actions)."""
        return (
            "Space + kéo trái: pan\n"
            "Chuột trái kéo nền: pan\n"
            "Ctrl + kéo: chọn khung\n"
            "Lăn chuột: zoom\n"
            "Wire mode: click pin → click pin, hoặc kéo pin → pin\n"
            "Ctrl+S: lưu dự án\n"
            "Ctrl+O: mở dự án\n"
            "Ctrl+C / Ctrl+V: sao chép / dán\n"
            "Ctrl+D: nhân đôi\n"
            "Delete: xoá\n"
            "Ctrl+Z / Ctrl+Y: undo / redo\n"
            "F3: bắt điểm đối tượng (SNAP)\n"
            "F5: kiểm tra dữ liệu\n"
            "F7: bật/tắt lưới (GRID)\n"
            "F8: ràng buộc trực giao (ORTHO)\n"
            "F1: trợ giúp\n"
            "Home: Fit toàn bộ bản vẽ\n"
            "Ctrl+L: khoá/mở khoá nút đang chọn\n"
            "Double-click CROSS_REF: nhảy sang sheet đích\n"
            "Command line: M, CO, RO, MI, W, E, U, RE, F, GR, OR, SN, AL, DI, VA, HE\n"
            "Enter (ô lệnh trống): lặp lệnh trước; Esc: huỷ lệnh\n"
            "Nhập toạ độ: 100,50 (tuyệt đối) hoặc @50,0 (tương đối)\n"
        )

    def show_help(self) -> None:
        """Show the shortcut help dialog (F1)."""
        QMessageBox.information(
            self,
            "Phím tắt — MS EES UI-1",
            self.shortcut_help_text(),
        )

    # ---------------------------------------------------------- DXF / Excel
    def export_dxf_dialog(self) -> None:
        """Ask for a path and export the schematic as DXF."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất DXF", "", "DXF (*.dxf)")
        if path:
            ok = self.export_dxf(Path(path))
            self._status(f"Xuất DXF: {path} ({'OK' if ok else 'LỖI'})")

    def export_dxf(self, path: Path) -> bool:
        """Write the schematic to a DXF file (mm units)."""
        try:
            export_dxf(self.project, self.layout_model, self.wire_bends, path)
            self._registry.add(path.name, ROLE_EXPORT, "DXF", source=str(path))
            return True
        except OSError:
            return False

    def import_dxf_dialog(self) -> None:
        """Ask for a path and import wires from a DXF file."""
        path, _ = QFileDialog.getOpenFileName(self, "Nhập DXF", "", "DXF (*.dxf)")
        if path:
            wires, report = self.import_dxf(Path(path))
            self._status(
                f"Nhập DXF: {report.wires_created} dây, {report.skipped} bỏ qua,"
                f" {len(report.unsupported)} không hỗ trợ"
            )

    def import_dxf(self, path: Path) -> tuple[list[Wire], Any]:
        """Import wires from a DXF file into the current project (undoable)."""
        wires, report = import_dxf(path, self.project, self.layout_model)
        for wire in wires:
            self.undo_stack.push(AddWireCommand(self, wire))
        self._registry.add(path.name, ROLE_IMPORT_CAD, "DXF", source=str(path))
        return wires, report

    def export_excel_dialog(self) -> None:
        """Ask for a path and export the pin/wire tables as XLSX."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất Excel", "", "Excel (*.xlsx)")
        if path:
            ok = self.export_excel(Path(path))
            self._status(f"Xuất Excel: {path} ({'OK' if ok else 'LỖI'})")

    def export_excel(self, path: Path) -> bool:
        """Write the pin and wire tables to an XLSX file."""
        try:
            export_xlsx(self.project, self.layout_model, path)
            self._registry.add(path.name, ROLE_EXPORT, "Excel", source=str(path))
            return True
        except OSError:
            return False

    def import_excel_dialog(self) -> None:
        """Ask for a path, map columns, then load a project from an XLSX file."""
        path, _ = QFileDialog.getOpenFileName(self, "Nhập Excel", "", "Excel (*.xlsx)")
        if path:
            self.import_excel_mapped(Path(path))

    def import_excel_mapped(self, path: Path) -> ImportResult | None:
        """Open the column-mapping dialog and import the validated result."""
        dialog = ColumnMappingDialog(path, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        result = dialog.import_result()
        if result is None:
            return None
        self._load_project(result.project, result.layout, {})
        self._registry.add(path.name, ROLE_IMPORT, "Excel", source=str(path))
        self._status(
            f"Nhập Excel: {result.imported_pins} pin, {result.imported_wires} dây,"
            f" {len(result.issues)} dòng lỗi"
        )
        return result

    def import_excel(self, path: Path) -> None:
        """Replace the current project with the one read from an XLSX file."""
        project, layout = import_xlsx(path)
        self._load_project(project, layout, {})
        self._registry.add(path.name, ROLE_IMPORT, "Excel", source=str(path))

    def import_csv_dialog(self) -> None:
        """Ask for a path, map columns, then add wires from a CSV file."""
        path, _ = QFileDialog.getOpenFileName(self, "Nhập CSV", "", "CSV (*.csv)")
        if path:
            self.import_csv_mapped(Path(path))

    def import_csv_mapped(self, path: Path) -> ImportResult | None:
        """Open the column-mapping dialog and merge the CSV wires into the project."""
        dialog = ColumnMappingDialog(path, self, base_project=self.project)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        result = dialog.import_result()
        if result is None:
            return None
        for node in result.project.nodes.values():
            self.project.nodes[node.id] = node
            x, y = result.layout.get(node.id)
            self.layout_model.set(node.id, x, y)
        for wire in result.project.wires.values():
            self.insert_wire(wire)
        self._registry.add(path.name, ROLE_IMPORT, "CSV", source=str(path))
        self._status(
            f"Nhập CSV: {result.imported_wires} dây, {len(result.issues)} dòng lỗi"
        )
        return result

    # ------------------------------------------------------- label convention
    def set_label_template(self, template: str) -> None:
        """Change the wire-label template and re-render every label."""
        self.label_template = template
        self.refresh_all_wires()
        self._refresh_tables()

    def open_label_format_dialog(self) -> None:
        """Edit the label convention and save it to ``label_format.json``."""
        dialog = LabelFormatDialog(self.label_template, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        template = dialog.template()
        save_label_template(template, DEFAULT_CONFIG_PATH)
        self.set_label_template(template)
        self._status(f"Quy ước nhãn dây: {template}")

    # ------------------------------------------------------------ JIG / DB
    def open_jig_dialog(self) -> None:
        """Ask which ECUs to keep and derive the JIG view."""
        dialog = JigDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.create_jig_view(dialog.selected_ecu_ids())

    def open_new_project_dialog(self) -> None:
        """Open the New Project dialog and apply the chosen settings."""
        dialog = NewProjectDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            settings = dialog.settings()
            self._project_name = settings.project_name
            self._registry = FileRegistry(self._project_name)
            self._registry.add("Sheet-01", ROLE_SCHEMATIC, ".msees")
            self.setWindowTitle(f"MS EES — {self._project_name} (UI-1)")
            self._status(
                f"Dự án mới: {settings.project_name} ({settings.project_type},"
                f" {settings.data_source}, layout {settings.layout_mode})"
            )

    def open_files_window(self) -> FilesWindow:
        """Open the project/file management window."""
        window = FilesWindow(self._registry, [self._project_name, "Jig_SGC_MHU", "Harness_Demo"])
        window.show()
        return window

    def create_jig_view(self, ecu_ids: list[str]) -> JigWindow | None:
        """Derive a JIG view and open it in a new window (original untouched)."""
        if not ecu_ids:
            self._status("Chọn ít nhất một ECU")
            return None
        result = derive_jig(self.project, self.layout_model, ecu_ids)
        jig_window = JigWindow(self._project_name, result, on_reselect=self.open_jig_dialog)
        jig_window.show()
        self._status(
            f"JIG: {len(result.entries)} mục, {result.external_count} breakout,"
            f" {len(result.warnings)} cảnh báo"
        )
        return jig_window

    def save_db_dialog(self) -> None:
        """Ask for a path and save the project to a SQLite database."""
        path, _ = QFileDialog.getSaveFileName(self, "Lưu DB", "", "MS EES DB (*.msees *.db)")
        if path:
            ok = self.save_db(Path(path))
            self._status(f"Lưu DB: {path} ({'OK' if ok else 'LỖI'})")

    def save_db(self, path: Path) -> bool:
        """Write the project to a SQLite file."""
        try:
            save_project_db(self.project, self.layout_model, self.wire_bends, path)
            return True
        except OSError:
            return False

    def open_db_dialog(self) -> None:
        """Ask for a path and open a project from a SQLite database."""
        path, _ = QFileDialog.getOpenFileName(self, "Mở DB", "", "MS EES DB (*.msees *.db)")
        if path:
            self.open_db(Path(path))
            self._status(f"Mở DB: {len(self.project.nodes)} nút, {len(self.project.wires)} dây")

    def open_db(self, path: Path) -> None:
        """Replace the current project with the one read from a SQLite file."""
        project, layout, bends = load_project_db(path)
        self._load_project(project, layout, bends)

    # ------------------------------------------------- similar-app features
    def auto_number_wires(self) -> None:
        """Number wires without a segment ref as 912/1, 912/2, ... (EPLAN-style)."""
        existing = {wire.segment_ref for wire in self.project.wires.values() if wire.segment_ref}
        counter = 1
        numbered = 0
        for wire in self.project.wires.values():
            if wire.segment_ref or wire.wire_number:
                continue
            while f"912/{counter}" in existing:
                counter += 1
            self.undo_stack.push(
                EditWireFieldCommand(
                    self, wire.id, "segment_ref", wire.segment_ref, f"912/{counter}"
                )
            )
            existing.add(f"912/{counter}")
            numbered += 1
        self._status(f"Đã đánh số {numbered} dây")

    def open_find_replace_dialog(self) -> None:
        """Open the find & replace dialog for signal names."""
        dialog = FindReplaceDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            find_text, replace_text = dialog.values()
            count = self.replace_signal(find_text, replace_text)
            self._status(f"Đã thay {count} tín hiệu")

    def replace_signal(self, find_text: str, replace_text: str) -> int:
        """Replace a signal name in every pin; returns the number replaced."""
        if not find_text:
            return 0
        count = 0
        for node in self.project.nodes.values():
            for pin in node.pins:
                if find_text in pin.signal_name:
                    pin.signal_name = pin.signal_name.replace(find_text, replace_text)
                    count += 1
        if count:
            self._refresh_tables()
            self._refresh_history()
        return count

    def export_netlist_dialog(self) -> None:
        """Ask for a path and export the netlist as JSON."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất Netlist", "", "JSON (*.json)")
        if path:
            ok = self.export_netlist(Path(path))
            self._status(f"Xuất Netlist: {path} ({'OK' if ok else 'LỖI'})")

    def export_netlist(self, path: Path) -> bool:
        """Write the netlist to a JSON file."""
        try:
            export_netlist(self.project, path)
            self._registry.add(path.name, ROLE_EXPORT, "JSON", source=str(path))
            return True
        except OSError:
            return False

    def export_bom_dialog(self) -> None:
        """Ask for a path and export the BOM as XLSX."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất BOM", "", "Excel (*.xlsx)")
        if path:
            ok = self.export_bom(Path(path))
            self._status(f"Xuất BOM: {path} ({'OK' if ok else 'LỖI'})")

    def export_bom(self, path: Path) -> bool:
        """Write the BOM (connectors, wires, summary) to an XLSX file."""
        try:
            export_bom(self.project, path)
            self._registry.add(path.name, ROLE_EXPORT, "Excel", source=str(path))
            return True
        except OSError:
            return False

    def export_pdf_dialog(self) -> None:
        """Ask for a path and export the schematic as PDF."""
        path, _ = QFileDialog.getSaveFileName(self, "Xuất PDF", "", "PDF (*.pdf)")
        if path:
            ok = self.export_pdf(Path(path))
            self._status(f"Xuất PDF: {path} ({'OK' if ok else 'LỖI'})")

    def export_pdf(self, path: Path) -> bool:
        """Write every sheet to a PDF with title block and zone rulers (F-F)."""
        try:
            self._sync_active_sheet()
            export_book_pdf(self.book, path, project_name=self._project_name)
            self._registry.add(path.name, ROLE_EXPORT, "PDF", source=str(path))
            return True
        except OSError:
            return False

    def _refresh_history(self) -> None:
        """Fill the undo-history dock from the undo stack."""
        self._history_list.clear()
        for index in range(self.undo_stack.count()):
            self._history_list.addItem(f"{index + 1}. {self.undo_stack.text(index)}")
        if self.undo_stack.count():
            self._history_list.setCurrentRow(self.undo_stack.index() - 1)

    def show_history_dock(self) -> None:
        """Show the undo-history dock."""
        self._history_dock.show()

    # ------------------------------------------------------- theme & layout
    def apply_theme(self, theme: str) -> None:
        """Switch the light/dark theme: window QSS, canvas palette and items."""
        self._theme = theme
        self.setStyleSheet(qss_for(theme))
        self._canvas.set_theme(theme)
        palette = canvas_palette(theme)
        for item in self._node_items.values():
            item.set_palette(palette)
        for wire_item in self._wire_items.values():
            wire_item.set_palette(palette)
        for action, icon_name in self._icon_actions:
            action.setIcon(icon(icon_name, theme))
        self._palette.set_theme(theme)
        self._topology_view.set_theme(theme)
        self._refresh_project_tree()
        actions = getattr(self, "_theme_actions", {})
        for name, action in actions.items():
            action.blockSignals(True)
            action.setChecked(name == theme)
            action.blockSignals(False)
        self._settings.setValue("theme", theme)
        self._status(f"Theme: {'tối' if theme == 'dark' else 'sáng'}")

    def theme(self) -> str:
        """Return the active theme name (tests)."""
        return self._theme

    def save_layout(self) -> None:
        """Persist the dock/toolbar layout and window geometry to QSettings."""
        self._settings.setValue("geometry", self.saveGeometry())
        self._settings.setValue("state", self.saveState())
        self._settings.setValue("layout_version", LAYOUT_VERSION)
        self._settings.setValue("dock_history_visible", not self._history_dock.isHidden())
        self._settings.setValue("dock_tables_visible", not self._tables_dock.isHidden())

    def restore_layout(self) -> bool:
        """Restore a saved layout; return True when something was restored."""
        geometry = self._settings.value("geometry")
        state = self._settings.value("state")
        restored = False
        if geometry is not None:
            restored = self.restoreGeometry(geometry) or restored
        # a state saved before the tables/command docks existed would squeeze
        # the new bottom docks; drop it once and keep the new default layout
        saved_version = self._settings.value("layout_version")
        try:
            version_ok = saved_version is not None and int(str(saved_version)) >= LAYOUT_VERSION
        except ValueError:
            version_ok = False
        if state is not None and version_ok:
            restored = self.restoreState(state) or restored
        dock_visible = self._settings.value("dock_history_visible")
        if dock_visible is not None:
            # restoreState does not reliably restore dock visibility offscreen,
            # so the flag is stored and applied explicitly
            self._history_dock.setVisible(str(dock_visible).lower() in ("true", "1"))
            restored = True
        tables_visible = self._settings.value("dock_tables_visible")
        if tables_visible is not None:
            self._tables_dock.setVisible(str(tables_visible).lower() in ("true", "1"))
            restored = True
        return restored

    def reset_layout(self) -> None:
        """Drop the saved layout and restore the default arrangement."""
        self._settings.remove("geometry")
        self._settings.remove("state")
        self._settings.remove("layout_version")
        self._settings.remove("dock_history_visible")
        self._settings.remove("dock_tables_visible")
        self._status("Đã khôi phục bố cục mặc định (áp dụng sau khi mở lại)")

    def closeEvent(self, event: Any) -> None:
        """Save the layout before closing."""
        self.save_layout()
        super().closeEvent(event)

    # ------------------------------------------------------------- file ops
    def save_dialog(self) -> None:
        """Ask for a path and save the project."""
        path, _ = QFileDialog.getSaveFileName(self, "Lưu dự án", "", "MS EES UI-1 (*.json)")
        if path:
            self.save_to(Path(path))

    def open_dialog(self) -> None:
        """Ask for a path and open a project."""
        path, _ = QFileDialog.getOpenFileName(self, "Mở dự án", "", "MS EES UI-1 (*.json)")
        if path:
            self.open_from(Path(path))

    def save_to(self, path: Path) -> None:
        """Save the whole book to *path* (F9/F-F); reports errors instead of crashing."""
        self._sync_active_sheet()
        try:
            save_book(self.book, path)
        except OSError as error:
            self._status(f"Lỗi lưu: {path} ({error.strerror or error})")
            return
        self._current_path = path
        self._status(f"Đã lưu: {path} ({len(self.book.sheets)} sheet)")

    def open_from(self, path: Path) -> None:
        """Open a book from *path* (v1/v2 files load as one sheet); errors are reported."""
        try:
            book = load_book(path)
        except (OSError, ValueError) as error:
            self._status(f"Lỗi mở: {path} ({error})")
            return
        self.book = book
        self._rebuild_sheet_tabs()
        sheet = book.active()
        self._load_project(sheet.project, sheet.layout, sheet.wire_bends)
        self._update_title_block()
        self._current_path = path
        self._status(f"Đã mở: {path} ({len(book.sheets)} sheet)")

    # ------------------------------------------------------------ sheets (F-F)
    def _sync_active_sheet(self) -> None:
        """Store the live models back into the active sheet."""
        sheet = self.book.active()
        sheet.project = self.project
        sheet.layout = self.layout_model
        sheet.wire_bends = self.wire_bends

    def _rebuild_sheet_tabs(self) -> None:
        """Rebuild the sheet tab bar from the book."""
        self._sheet_tabs.blockSignals(True)
        while self._sheet_tabs.count():
            self._sheet_tabs.removeTab(0)
        for sheet in self.book.sheets:
            self._sheet_tabs.addTab(sheet.name)
        self._sheet_tabs.setCurrentIndex(self.book.active_index)
        self._sheet_tabs.blockSignals(False)

    def switch_sheet(self, index: int) -> None:
        """Make sheet *index* active and render it."""
        if index < 0 or index >= len(self.book.sheets):
            return
        if index == self.book.active_index and self.book.sheets[index].project is self.project:
            return
        self._sync_active_sheet()
        self.book.active_index = index
        sheet = self.book.sheets[index]
        self._load_project(sheet.project, sheet.layout, sheet.wire_bends)
        self._update_title_block()
        self._status(f"Sheet: {sheet.name}")

    def add_sheet(self) -> None:
        """Append a new sheet and switch to it."""
        self._sync_active_sheet()
        sheet = self.book.add_sheet()
        self._sheet_tabs.blockSignals(True)
        self._sheet_tabs.addTab(sheet.name)
        self._sheet_tabs.blockSignals(False)
        self._sheet_tabs.setCurrentIndex(len(self.book.sheets) - 1)
        self.switch_sheet(len(self.book.sheets) - 1)
        self._status(f"Đã thêm {sheet.name}")

    def _update_title_block(self) -> None:
        """Refresh the sheet frame + title block from the active sheet."""
        sheet = self.book.active()
        title_block = sheet.title_block
        self._title_block_item.set_fields(
            [
                ("Dự án", self._project_name),
                ("Sheet", sheet.name),
                ("Tên bản vẽ", title_block.title or sheet.name),
                ("Số bản vẽ", title_block.drawing_no or "TBD"),
                ("Phiên bản", title_block.revision or "TBD"),
                ("Ngày", title_block.date or date.today().isoformat()),
                ("Người vẽ", title_block.author or "TBD"),
            ]
        )
        width, height = sheet.page_dimensions()
        self._sheet_frame.set_page(width, height)
        # title block sits inside the frame, bottom-right corner; it shrinks
        # to fit smaller sheets (A4) while keeping its row layout
        block_width = min(self._title_block_item.WIDTH, width - 28.0)
        block_height = min(self._title_block_item.HEIGHT, height / 4)
        self._title_block_item.set_size(block_width, block_height)
        self._title_block_item.setPos(
            width - block_width - 14.0,
            height - block_height - 14.0,
        )

    def set_page_size(self, page_size: str) -> None:
        """Change the active sheet's drawing size (A3/A4) and redraw the frame."""
        if page_size not in PAGE_SIZES:
            self._status(f"Khổ giấy không hợp lệ: {page_size}")
            return
        self.book.active().page_size = page_size
        self._update_title_block()
        self._canvas.fit()
        self._status(f"Khổ giấy: {page_size}")

    def page_size(self) -> str:
        """Return the active sheet's page size (tests)."""
        return self.book.active().page_size

    def _on_node_double_clicked(self, node_id: str) -> None:
        """Jump to the target sheet/node of a CROSS_REF (F-F)."""
        node = self.project.nodes.get(node_id)
        if node is None or node.kind != "CROSS_REF":
            return
        if not node.target_sheet_id:
            self._status("CROSS_REF chưa có sheet đích")
            return
        try:
            sheet = self.book.sheet(node.target_sheet_id)
        except KeyError:
            self._status("CROSS_REF trỏ tới sheet không tồn tại")
            return
        index = self.book.sheets.index(sheet)
        self._sheet_tabs.setCurrentIndex(index)
        self.switch_sheet(index)
        if node.target_node_id:
            self.select_node_on_canvas(node.target_node_id)
        self._status(f"CROSS_REF → {sheet.name}")

    def set_cross_ref(self, node_id: str, sheet_id: str, target_node_id: str) -> None:
        """Point a CROSS_REF node at a node on another sheet."""
        node = self.project.nodes.get(node_id)
        if node is None or node.kind != "CROSS_REF":
            return
        node.target_sheet_id = sheet_id
        node.target_node_id = target_node_id
        self._status(f"CROSS_REF {node.name} → {self.book.sheet_name(sheet_id)}")

    def open_cross_ref_dialog(self) -> None:
        """Pick the selected CROSS_REF and point it at a node on another sheet."""
        selected = [
            item.node_id for item in self._scene().selectedItems() if isinstance(item, NodeItem)
        ]
        cross_refs = [
            node_id
            for node_id in selected
            if self.project.nodes.get(node_id) is not None
            and self.project.nodes[node_id].kind == "CROSS_REF"
        ]
        if not cross_refs:
            self._status("Chọn một nút CROSS_REF trước")
            return
        self._sync_active_sheet()
        dialog = CrossRefDialog(self.book, self.book.active().id, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        sheet_id, target_node_id = dialog.selection()
        if sheet_id and target_node_id:
            self.set_cross_ref(cross_refs[0], sheet_id, target_node_id)

    def _load_project(
        self,
        project: Project,
        layout: LayoutModel,
        bends: dict[str, float],
    ) -> None:
        """Replace the current project and render it."""
        self._clear_all()
        self.project = project
        self.layout_model = layout
        self.wire_bends = bends
        for node in project.nodes.values():
            x, y = layout.get(node.id)
            item = NodeItem(
                node,
                on_moved=self._on_node_item_moved,
                on_move_finished=self._on_node_move_finished,
                on_double_clicked=self._on_node_double_clicked,
            )
            item.setPos(x, y)
            self._scene().addItem(item)
            self._node_items[node.id] = item
        for wire in project.wires.values():
            wire_item = self._make_wire_item(wire.id)
            self._scene().addItem(wire_item)
            self._wire_items[wire.id] = wire_item
        for pair in project.connector_pairs.values():
            pair_item = PairItem(pair.id)
            self._scene().addItem(pair_item)
            self._pair_items[pair.id] = pair_item
        self.refresh_all_wires()
        self.refresh_all_pairs()
        self._refresh_tables()
        self._apply_layer_states()
        self._refresh_layers_panel()
        self.undo_stack.clear()

    def load_project(
        self,
        project: Project,
        layout: LayoutModel,
        bends: dict[str, float],
    ) -> None:
        """Load a project into this window (public, used by the JIG view)."""
        self._load_project(project, layout, bends)

    def _clear_all(self) -> None:
        self._scene().clear()
        self._node_items.clear()
        self._wire_items.clear()
        self._pair_items.clear()
        self._pinned_nodes.clear()
        self.project = Project()
        self.layout_model = LayoutModel()
        self.wire_bends = {}
        self._sheet_frame = SheetFrameItem()
        self._sheet_frame.setPos(0.0, 0.0)
        self._scene().addItem(self._sheet_frame)
        self._title_block_item = TitleBlockItem()
        self._title_block_item.setPos(40.0, 980.0)
        self._scene().addItem(self._title_block_item)

    # ------------------------------------------------------------- helpers
    @property
    def canvas(self) -> CanvasView:
        """Return the canvas view (tests and demo)."""
        return self._canvas

    @property
    def wire_table(self) -> WireTable:
        """Return the wire table (tests)."""
        return self._wire_table

    @property
    def pin_table(self) -> PinTable:
        """Return the pin table (tests)."""
        return self._pin_table

    @property
    def validation_panel(self) -> ValidationPanel:
        """Return the validation panel (tests)."""
        return self._validation_panel

    @property
    def stats_label(self) -> QLabel:
        """Return the statistics label (tests)."""
        return self._stats_label

    @property
    def zoom_label(self) -> QLabel:
        """Return the zoom label (tests)."""
        return self._zoom_label

    @property
    def find_edit(self) -> QLineEdit:
        """Return the find box (tests)."""
        return self._find_edit

    @property
    def command_line(self) -> CommandLine:
        """Return the command line widget (tests)."""
        return self._command_line

    @property
    def command_prompt(self) -> QLabel:
        """Return the command prompt label (tests)."""
        return self._command_prompt

    @property
    def snap_button(self) -> QToolButton:
        """Return the SNAP status button (tests)."""
        return self._snap_button

    @property
    def grid_button(self) -> QToolButton:
        """Return the GRID status button (tests)."""
        return self._grid_button

    @property
    def ortho_button(self) -> QToolButton:
        """Return the ORTHO status button (tests)."""
        return self._ortho_button

    def active_command(self) -> str | None:
        """Return the running command name (tests)."""
        return self._active_command

    def node_items(self) -> list[NodeItem]:
        """Return every node item on the canvas (tests)."""
        return list(self._node_items.values())

    def node_item(self, node_id: str) -> NodeItem | None:
        """Return the graphics item of a node (tests)."""
        return self._node_items.get(node_id)

    def wire_item(self, wire_id: str) -> WireItem | None:
        """Return the graphics item of a wire (tests)."""
        return self._wire_items.get(wire_id)

    def node_rects(self) -> list[tuple[float, float, float, float]]:
        """Return every node rectangle in scene coordinates (A1 test)."""
        rects: list[tuple[float, float, float, float]] = []
        for node in self.project.nodes.values():
            x, y = self.layout_model.get(node.id)
            width, height = node_size(node)
            rects.append((x, y, width, height))
        return rects

    def unused(self, value: Any) -> None:
        """Placeholder to keep the Any import meaningful for linters."""
        _ = value
