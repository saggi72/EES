# M03 Phase Report — Device Engineering Model

| Trường | Giá trị |
|---|---|
| Phase | M03 — Device Engineering Model |
| Ngày | 2026-12-20 |
| Người thực hiện | AI agent (VitaCode) theo lệnh "bắt đầu M03" của người dùng |
| Trạng thái | PARTIAL |

## 1. Kết luận

M03 PARTIAL — toàn bộ deliverable đã tạo và test chạy PASSED có log (29 test, coverage 91%); còn chờ người dùng review schema + duyệt gate.

## 2. Bảng deliverable (Plan §18)

| Deliverable | Trạng thái | Bằng chứng |
|---|---|---|
| Model v1 (Device/Part, Connector/Terminal/Pin, Endpoint) | DONE | `src/msees/shared/devices/models.py`, `src/msees/shared/endpoints/models.py`; migration `0003_device_model` |
| Library v0 (data level + trạng thái xác minh) | DONE | `src/msees/shared/library/service.py`; cột `part.verification_status` |
| Fixtures FX-DEV | DONE | `tests/fixtures/fx_dev.py` (FX-DEV-01 xe nhỏ, FX-DEV-02 tủ nhỏ — synthetic) |
| Test report | **PASSED** | `docs/status/logs/m03-quality.log` — 29 passed, coverage 91% |

## 3. Đối chiếu Acceptance Criteria (Plan §18)

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| REQ-FR-002: device có ≥1 connector, ≥1 pin; xóa device xóa mục con; không pin mồ côi | **PASSED** | `test_create_device_with_connector_and_pins`, `test_delete_device_cascades_children`, `test_no_orphan_pins` |
| REQ-FR-018 (mức dữ liệu): mục thư viện chưa xác minh gắn nhãn UNVERIFIED, cảnh báo khi dùng | **PASSED** | `test_library_verification_status`, `test_devices_using_unverified_parts` |
| REQ-ENG-006: hai bộ fixture (xe, tủ) nạp vào cùng schema không ngoại lệ riêng | **PASSED** | `test_fx_dev_01_loads`, `test_fx_dev_02_loads`, `test_both_fixtures_same_schema` |
| WP3.3 EndpointRef: ID ổn định do hệ thống cấp, tên hiển thị chỉ là thuộc tính | **PASSED** | `test_endpoint_stable_ids_and_display_name`, `test_endpoint_kind_check_constraint`, `test_connector_endpoint_created_once` |
| Review schema cùng Product Owner (Exit Criteria) | NOT_VERIFIED | Cần người dùng review |

## 4. Cây thư mục đã tạo/cập nhật

```text
src/msees/shared/devices/models.py       (mới — Part, Device, VerificationStatus)
src/msees/shared/devices/service.py      (mới — DeviceService)
src/msees/shared/endpoints/models.py     (mới — Connector, Terminal, Pin, Endpoint, EndpointKind)
src/msees/shared/endpoints/service.py    (mới — EndpointService)
src/msees/shared/library/service.py      (mới — LibraryService)
src/msees/persistence/registry.py        (mới — đăng ký toàn bộ model)
alembic/versions/0003_device_model.py    (mới — part, device, connector, terminal, pin, endpoint)
alembic/env.py                           (dùng registry)
tools/check_dependencies.py              (bỏ qua import trong if TYPE_CHECKING)
tests/fixtures/fx_dev.py                 (mới — FX-DEV-01/02)
tests/fixtures/README.md                 (cập nhật — bảng FX-DEV)
tests/__init__.py, tests/fixtures/__init__.py (mới — package)
tests/component/test_device_model.py     (mới — 11 test)
tests/unit/test_dependency_rules.py      (thêm test TYPE_CHECKING)
docs/status/feg3.md                      (mới)
```

## 5. Test evidence

Chạy 2026-12-20 19:28 (UTC+7) trên VF-SANGNM5-L:

```text
ruff check .                    → All checks passed! (ExitCode 0)
ruff format --check             → 65 files already formatted (ExitCode 0)
mypy                            → Success: no issues found in 51 source files (ExitCode 0)
tools/check_dependencies.py     → OK: no dependency rule violations (R1-R4) (ExitCode 0)
pytest --cov=msees              → 29 passed in 3.65s; TOTAL coverage 91% (ExitCode 0)
```

- 29 test = 17 (M00–M02) + 12 mới của M03 (11 device model + 1 TYPE_CHECKING checker).
- Hai lỗi phát hiện và sửa trong phiên: `Connector` thiếu relationship `part` (TypeError); test đếm sai số part (4 không phải 5).

## 6. Known Issues / Rủi ro mới / Đề xuất Change Request

| ID | Mức độ | Mô tả | Cách tránh |
|---|---|---|---|
| KI-013 | Low | Fixture FX-DEV-01/02 là synthetic, không phải dữ liệu thật (AS-04) | Thay bằng fixture thật khi stakeholder cung cấp |
| KI-014 | Low | Endpoint kind mới hỗ trợ PIN/TERMINAL/CONNECTOR; SplicePort/FuseTerminal để M04/M11 | Mở rộng CHECK constraint khi thêm kind |
| KI-015 | Medium | Gate M02 chưa ký review; FEG-1 mục 2/4 vẫn mở | Người dùng review + đóng trước M04 |

- **Rủi ro mới:** không có ngoài RSK-001 (schema dùng chung — nay có test hai domain trên cùng schema) và RSK-018 (thư viện chưa xác minh — nay có nhãn + query cảnh báo).
- **CR:** không có.

## 7. Open Decisions bị ảnh hưởng

| OD | Việc cần người dùng làm |
|---|---|
| OD-004 | Cung cấp tài liệu OEM (ký hiệu, đặt tên) — fixture hiện synthetic |
| OD-005 | Nguồn thư viện linh kiện xác minh — hiện toàn bộ UNVERIFIED |
| OD-013 | Vẫn mở — `.msees` PROPOSAL |

## 8. Việc chưa làm và lý do

- Review schema cùng Product Owner — cần người dùng (Exit Criteria).
- Fixture thật — chờ AS-04/OD-004/OD-005.
- SplicePort/FuseTerminal endpoint kinds — thuộc M04/M11 theo roadmap.
- Symbol library — thuộc M07.

## 9. Xác nhận

M03 xong không tự động kéo theo M04; chờ phê duyệt gate của người dùng.
