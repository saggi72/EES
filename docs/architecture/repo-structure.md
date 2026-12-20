# Repository Structure — MS EES (M00 · WP0.2)

| Trường | Giá trị |
|---|---|
| Phase | M00 — Repository & Environment Baseline |
| Trạng thái | PROPOSAL cho M00; ranh giới module chính thức chốt ở M01 (Contract Catalog) |
| Tham chiếu | MSEES-PP-001 §10 (Architecture), §12 (Module Breakdown) |

## 1. Cây thư mục

```text
MS EES/
├── .github/
│   └── workflows/
│       └── ci.yml              # CI cơ bản (chưa có remote — NOT_VERIFIED)
├── docs/
│   ├── baseline/               # Tài liệu baseline đã duyệt (MSEES-PP-001)
│   ├── environment/            # Environment Report
│   ├── architecture/           # Tài liệu kiến trúc, cấu trúc repo
│   ├── templates/              # 7 template quản trị
│   ├── spikes/                 # Chuẩn bị + báo cáo technical spike
│   └── reports/                # Phase Report
├── src/
│   └── msees/
│       ├── __init__.py
│       ├── py.typed
│       ├── shared/             # SC-01..SC-13 (Shared Core)
│       ├── automotive/         # AU-01..AU-09
│       ├── industrial/         # IN-01..IN-08
│       ├── persistence/        # Layer placeholder (SQLAlchemy/SQLite/Alembic)
│       └── presentation/       # Layer placeholder (PyQt6)
├── tests/
│   ├── test_smoke.py           # Test khung M00
│   ├── unit/
│   ├── component/
│   └── fixtures/               # Fixture FX-... (chưa có)
├── pyproject.toml              # Quality baseline + metadata
├── README.md
├── .gitignore
└── .editorconfig
```

## 2. Module mapping (Plan §12)

| Module ID | Package | Phase (Plan) |
|---|---|---|
| SC-01 Project Manager | `msees.shared.project` | M02 |
| SC-02 Device/Component DB | `msees.shared.devices` | M03 |
| SC-03 Connector/Terminal/Pin Model | `msees.shared.endpoints` | M03 |
| SC-04 Electrical Connectivity Graph | `msees.shared.connectivity` | M04 |
| SC-05 Wire/Cable Engine | `msees.shared.wires` | M05 |
| SC-06 Drawing Engine | `msees.shared.drawing` | M06–M08 |
| SC-07 Geometry Engine | `msees.shared.geometry` | M14, M23.1 |
| SC-08 Validation Engine | `msees.shared.validation` | M02 (khung) |
| SC-09 BOM/Revision Engine | `msees.shared.bom_revision` | M16–M18, M24 |
| SC-10 Import/Export Framework | `msees.shared.exchange` | M09.1 |
| SC-11 CAD Export Engine | `msees.shared.cad_export` | M09.2–M09.5, M19, M23.2 |
| SC-12 Reporting Engine | `msees.shared.reporting` | M09.3, M18 |
| SC-13 Library Manager | `msees.shared.library` | WP trong M03, M07 |
| AU-01 EE Architecture | `msees.automotive.ee_architecture` | M10 |
| AU-02 ECU Manager | `msees.automotive.ecu` | M10 |
| AU-03 LV/HV Power Distribution | `msees.automotive.power` | M11 |
| AU-04 Fuse/Relay/Protection | `msees.automotive.protection` | M11 |
| AU-05 Network Architecture | `msees.automotive.network` | M12 |
| AU-06 Harness Topology | `msees.automotive.harness_topology` | M13 |
| AU-07 Harness Geometry | `msees.automotive.harness_geometry` | M14 |
| AU-08 Harness Drawing | `msees.automotive.harness_drawing` | M15 |
| AU-09 Harness Manufacturing | `msees.automotive.harness_manufacturing` | M16–M19 |
| IN-01 Electrical Schematic | `msees.industrial.schematic` | M20 |
| IN-02 PLC/IO | `msees.industrial.plc_io` | M21 |
| IN-03 Protection/Power | `msees.industrial.power` | M20 |
| IN-04 Terminal Engineering | `msees.industrial.terminals` | M21 |
| IN-05 Cabinet Manager | `msees.industrial.cabinet` | M22 |
| IN-06 Panel Layout | `msees.industrial.panel_layout` | M22 |
| IN-07 Cabinet 3D | `msees.industrial.cabinet_3d` | M23.1 |
| IN-08 Cabinet Manufacturing | `msees.industrial.cabinet_manufacturing` | M23.3 |

## 3. Quy ước

- Package/module dùng `snake_case`; tên module theo Plan §12.
- `automotive` và `industrial` không import lẫn nhau; chỉ phụ thuộc `shared` (REQ-NFR-007, kiểm tra tự động từ M01).
- Presentation chỉ gọi Application Services; Persistence chỉ truy cập qua repository của module sở hữu dữ liệu (Plan §10.1).
- M00: chỉ skeleton — không có code nghiệp vụ.

## 4. Ghi chú

- `main.py` ở root là file mẫu PyCharm còn lại từ lúc khởi tạo repo; chưa xóa (chờ người dùng quyết định), đã loại khỏi phạm vi ruff.
- `.idea/` và `.venv/` là môi trường cục bộ, đã thêm vào `.gitignore` (lưu ý: `.idea/` đang được stage sẵn trong git index từ trước — xem M00 Phase Report).
