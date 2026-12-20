# M05 Phase Report — Wire Engine

| Trường | Giá trị |
|---|---|
| Phase | M05 — Wire Engine |
| Ngày | 2026-12-20 |
| Trạng thái | **PARTIAL** — deliverable đầy đủ, test PASSED; chờ review + duyệt gate |
| Căn cứ | Plan §18 (M05), §7.1, §7.2; CR-001 (ACCEPTED) REQ-WIRE-001/002/004; FEG-5 |

## 1. Deliverable

| Deliverable | Trạng thái | Đường dẫn |
|---|---|---|
| Wire Engine v1 | DONE | `src/msees/shared/wires/` — models, service, units, rules |
| Rule set RS-WIRE v1 | DONE | WIRE-001 (thiếu thuộc tính → ERROR), WIRE-002 (UNKNOWN → WARNING) |
| Migration 0005 | DONE | `alembic/versions/0005_wire_engine.py` — wire_type, cable, core, wire |
| Unit conversion (REQ-ENG-004) | DONE | `units.py` — mm↔inch, sai số < 1e-9 (test) |
| Segment ref parser (CR-001 REQ-WIRE-004) | DONE | `parse_segment_ref("912/5")` → (912, 5); nghĩa chính xác theo OD-021 (TBD) |

## 2. Acceptance Criteria — tất cả PASSED

| Tiêu chí | Bằng chứng |
|---|---|
| REQ-FR-004: wire thiếu thuộc tính bắt buộc không qua validation | `test_wire_required_attributes_rule` |
| REQ-ENG-004: chuyển đổi đơn vị sai số < 1e-9 | `test_unit_conversion_precision` |
| REQ-ENG-005: thiếu dữ liệu → UNKNOWN, không suy đoán | `test_wire_unknown_fields_rule` |
| CR-001 REQ-WIRE-001: dây đủ trường (số dây, số đoạn, tiết diện, màu, loại, tên, đầu nối) | `test_create_wire_with_all_fields` |
| CR-001 REQ-WIRE-004: đọc số đoạn sau `/` | `test_parse_segment_ref` |
| Một wire trên một connection | `test_one_wire_per_connection` |

## 3. Kết quả kiểm tra (chạy thật)

| Kiểm tra | Kết quả |
|---|---|
| ruff check / format | PASSED |
| mypy | Success: no issues found in 61 source files |
| Dependency rules | OK |
| pytest | **53 passed**, coverage **93%** |

Log: `docs/status/logs/m05-quality.log`.

## 4. Known Issues

- KI-020 (Low): nghĩa `912/5` theo AS-07 — chờ OD-021; parser cấu hình được.
- KI-021 (Low): danh mục màu/loại dây (FLRY-A là ví dụ) — chờ OD-022.
- KI-022 (Medium): gate M04 chưa ký review; FEG-1 mục 2/4 vẫn mở.

## 5. Xác nhận

M05 xong không tự động kéo theo M06; chờ phê duyệt gate.
