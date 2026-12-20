# Architecture Specification v1 — MS EES (M01)

| Trường | Giá trị |
|---|---|
| Document ID | MSEES-ARCH-001 |
| Phiên bản | 1.0-draft |
| Phase | M01 — Software Architecture |
| Trạng thái | PROPOSAL — chờ Architecture review ký duyệt (Exit Criteria M01) |
| Ngày | 2026-12-20 |
| Tham chiếu | MSEES-PP-001 §10, §11, §12, §14; ADR-001..015 |

## 1. Mục đích và phạm vi

M01 chốt module boundary, contract (mức khái niệm), quy tắc phụ thuộc, mô hình lỗi/validation/command, sự kiện nội bộ, quy tắc truy cập DB, điểm mở rộng adapter và khung UI/Ribbon (khái niệm). **Không có code nghiệp vụ trong M01** — chỉ thiết kế + công cụ kiểm tra phụ thuộc.

## 2. Mô hình lớp (Plan §10.1)

```text
PRESENTATION (PyQt6) → APPLICATION SERVICES → DOMAIN MODULES (Shared Core ← Automotive / Industrial)
                     → CAD & ENGINEERING DATA EXCHANGE ENGINE → PERSISTENCE (SQLAlchemy/SQLite/Alembic)
```

- Presentation chỉ gọi Application Services.
- Domain module Automotive và Industrial chỉ phụ thuộc Shared Core, không phụ thuộc lẫn nhau.
- Exchange Engine đọc dữ liệu qua Export Model, không chạm trực tiếp UI.
- Persistence chỉ được truy cập qua repository của module sở hữu dữ liệu.

## 3. Quy tắc phụ thuộc module (kiểm tra tự động — REQ-NFR-007)

| ID | Quy tắc | Nguồn |
|---|---|---|
| R1 | `msees.automotive` và `msees.industrial` không import lẫn nhau | Plan §10.1, ADR-002 |
| R2 | `msees.shared` không import domain module | Plan §10.1, ADR-002 |
| R3 | `msees.presentation` không import `msees.persistence` trực tiếp | Plan §10.1, REQ-NFR-007 |
| R4 | Không có import cycle giữa các module cấp 2 (ví dụ `shared.project` ↔ `shared.devices`) | ADR-001 |

**Thực thi:** `tools/check_dependencies.py` (stdlib `ast`, không thêm dependency) — chạy trong CI và pytest (`tests/unit/test_dependency_rules.py`). Log: `docs/status/logs/m01-dependency-check.log`.

## 4. Mô hình lỗi (conceptual)

- **Severity:** `ERROR` / `WARNING` / `INFO` (REQ-FR-016). ERROR chặn export/import commit (REQ-EXP-002).
- **ErrorCode:** `<MODULE>-<NNN>` (ví dụ `CONN-001`); mã ổn định, không tái sử dụng.
- **AppError (base):** `code`, `severity`, `message`, `object_ref` (trỏ tới đối tượng gây lỗi), `context`.
- **ValidationReport:** `items[]` với `{severity, code, object_ref, message, rule_id}`; mỗi lỗi chỉ tới đối tượng gây lỗi (REQ-FR-016).
- Lỗi export/import mang ngữ cảnh theo file/dòng (Plan §9.7 error handling); lỗi một file không dừng cả batch (REQ-EXP-004).

## 5. Mô hình validation

- **Rule interface (conceptual):** `rule_id`, `applies_to(model_type)`, `evaluate(model, profile) → list[Finding]`.
- **Registry theo profile** (REQ-ENG-007): bật/tắt rule theo domain/profile; kết quả ghi profile đã dùng.
- Pre-export validation dùng chung bộ rule với import khi có thể (ADR-012 — PROPOSED).
- Thiếu dữ liệu kỹ thuật → `UNKNOWN`, không suy đoán (REQ-ENG-005).

## 6. Mô hình command/undo

- **Command:** `execute(ctx)`, `undo(ctx)`; redo = execute lại sau undo (hoặc explicit `redo`).
- **CommandStack** theo project; undo/redo ≥100 bước (REQ-FR-013).
- Command chạm dữ liệu engineering đi qua service tương ứng; command vẽ chỉ chạm Drawing Model (REQ-ENG-002).
- **Transaction boundary:** một command = một DB transaction (REQ-SEC-001).

## 7. Sự kiện nội bộ

- **EventBus** in-process (đồng bộ + hàng đợi): ví dụ `EntityChanged`, `ValidationCompleted`, `ExportFinished`.
- Subscriber: UI panel, validation, history. Không gọi chéo domain trực tiếp — đi qua event hoặc contract.

## 8. Quy tắc truy cập DB

- Repository theo module; module chỉ sở hữu bảng của mình; không đọc trực tiếp bảng của module khác (Plan §12).
- Foreign key bật (REQ-SEC-001); migration qua Alembic (ADR-015 — PROPOSED).
- Transaction mở/đóng ở application service; repository không tự commit.

## 9. Điểm mở rộng adapter

- **ExportAdapter contract** (Plan §9.7): `supports(profile)`, `validate_input(export_model)`, `export(export_model, target_path, options) → ExportResult`, `describe()`.
- **Format Adapter Registry:** thêm adapter = implement + đăng ký, không sửa Export Orchestrator (REQ-NFR-009, ADR-008).
- Plugin nạp động: DEFERRED (ADR-014).

## 10. Khung UI và Ribbon (khái niệm — WP1.5)

- **Main window:** Ribbon, Project Explorer, Properties Inspector, 2D/3D workspace, panels (Plan §14.1).
- **Ribbon tabs** (Plan §14.2): File, Project, Home, Automotive, Harness, Industrial, Schematic, Cabinet, CAD, Manufacturing, Reports, View.
- Tab domain chỉ hiện khi project bật domain đó (REQ-UI-006).
- Qt Designer: không sửa tay file UI generated. **Không code UI trong M01.**

## 11. Mục mở / TBD

| Hạng mục | Trạng thái | Cần đóng trước |
|---|---|---|
| OD-013 — đuôi file project, định dạng phiên bản | TBD | M02 |
| OD-014 — định dạng import bổ sung | TBD | M09.1 |
| Chữ ký contract chi tiết từng module | PROPOSAL (mức khái niệm) | Đặc tả theo phase (M02+) |
| OD-015 — Python binding cho Open CASCADE | OPEN | SPK-001 / M06 |
