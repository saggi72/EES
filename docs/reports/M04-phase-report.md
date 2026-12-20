# M04 Phase Report — Electrical Connectivity Engine

| Trường | Giá trị |
|---|---|
| Phase | M04 — Electrical Connectivity Engine |
| Ngày | 2026-12-20 |
| Giờ bắt đầu | 19:33 (UTC+7) |
| Giờ kết thúc | 19:40 (UTC+7) |
| Trạng thái | **PARTIAL** — deliverable đầy đủ, test PASSED; chờ review + duyệt gate |
| Người thực hiện | V-LLM (Senior Software Engineer) |
| Căn cứ | Plan §18 (M04), §7.1, §7.2, §13.3, §21; FEG-4 |

## 1. Mục tiêu

Connectivity đúng đến endpoint, truy vấn và kiểm tra được (Plan §18 M04).

## 2. Deliverable

| Deliverable | Trạng thái | Đường dẫn |
|---|---|---|
| Connectivity Engine v1 | DONE | `src/msees/shared/connectivity/` (models, service, graph, rules, panel) |
| Rule set RS-CORE v1 | DONE | `rules.py` — CONN-001 (dangling, WARNING), CONN-002 (duplicate usage, ERROR) |
| Fixtures FX-CONN | DONE | `tests/fixtures/fx_conn.py` — FX-CONN-01 (synthetic) |
| Migration 0004 | DONE | `alembic/versions/0004_connectivity.py` — net, connection, splice, splice_port; endpoint + SPLICE_PORT |
| Validation Panel (mức dữ liệu) | DONE | `panel.py` — `PanelRow` + `build_panel_rows` (không có Qt) |
| UI trial (theo lệnh người dùng) | DONE | `tools/ui_demo.py` + `docs/reports/m04-ui-demo.png` |

## 3. Acceptance Criteria (Plan §18 M04)

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| REQ-FR-003: connection thiếu endpoint bị từ chối | PASSED | `test_connect_rejects_missing_endpoint`, `test_connect_rejects_self` |
| REQ-FR-005: splice là node riêng, truy vết xuyên splice | PASSED | `test_query_path_through_splice`, `test_fx_conn_01_golden` |
| REQ-FR-016: rule cho kết quả đúng, mỗi lỗi tới đối tượng | PASSED | `test_rules_dangling_warning`, `test_rules_duplicate_error` |
| REQ-ENG-003: truy vấn net, endpoint cô lập | PASSED | `test_trace_net`, `test_list_dangling`, `test_fx_conn_01_golden` |
| Truy vết net khớp golden | PASSED | `test_fx_conn_01_golden` |

## 4. Kết quả kiểm tra (chạy thật)

Chạy 2026-12-20 19:40 (UTC+7) trên VF-SANGNM5-L:

| Kiểm tra | Kết quả |
|---|---|
| ruff check | All checks passed! |
| ruff format --check | PASSED |
| mypy | Success: no issues found in 57 source files |
| Dependency rules (R1–R4) | OK: no dependency rule violations |
| pytest | **45 passed**, coverage **93%** |

Log: `docs/status/logs/m04-quality.log`, `m04-install-deps.log`, `m04-ui-demo.log`.

## 5. UI trial (theo lệnh người dùng)

- `tools/ui_demo.py` — PyQt6 read-only demo: project tree, nets table, validation panel.
- Ảnh: `docs/reports/m04-ui-demo.png` — render thật với font Windows (attempt 1 offscreen không có font, attempt 2 PASSED).
- Đây là demo, **không phải UI sản phẩm** (UI sản phẩm thuộc M06+).

## 6. Dependency

| Package | Phiên bản | Căn cứ | Log |
|---|---|---|---|
| networkx | 3.7 | Plan §10.5 (gán M04) | `m04-install-deps.log` |
| PyQt6 | 6.12.1 | Baseline BD-10 (UI trial theo lệnh người dùng) | `m04-install-deps.log` |
| pyqt6-sip | 13.13.1 | Phụ thuộc PyQt6 — pin bản cache vì proxy chặn 13.13.2 | `m04-install-deps.log` |
| types-networkx | 3.7.0.20261220 | Stub cho mypy (dev) | `m04-install-deps.log` |

## 7. Known Issues / Rủi ro / CR

| ID | Mức | Mô tả | Cách xử lý |
|---|---|---|---|
| KI-016 | Low | Quy ước đặt tên net tạm `N-<tên>` — chờ OD-004 | Ghi decision-log D-024 |
| KI-017 | Low | Migration 0004 recreate endpoint bằng raw SQL (batch mode Alembic áp naming convention lên constraint có tên → lỗi) | Đã ghi chú trong docstring migration |
| KI-018 | Medium | Gate M03 chưa ký review; FEG-1 mục 2/4 vẫn mở | Cần người dùng đóng trước M05 |
| KI-019 | Low | pyqt6-sip pin 13.13.1 do proxy chặn 13.13.2 | Theo dõi khi proxy mở |

- **Rủi ro mới:** không có ngoài RSK-002 (nay có test + rule giảm thiểu). **CR:** không có.

## 8. Open Decisions bị ảnh hưởng

- OD-004 (quy ước đặt tên net/signal) — vẫn `TBD`.
- OD-013 (đuôi file project) — vẫn `TBD`.

## 9. Việc chưa làm và lý do

- Review/ký duyệt M01–M04 — cần người dùng.
- Fixture thật (AS-04) — chờ dữ liệu.
- Validation Panel UI thật — thuộc M06+ (M04 chỉ mức dữ liệu).
- Wire/Cable gắn vào connection — thuộc M05.

## 10. Xác nhận

M04 xong không tự động kéo theo M05; chờ phê duyệt gate của người dùng.
