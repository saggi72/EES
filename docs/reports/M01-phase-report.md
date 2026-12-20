# M01 Phase Report — Software Architecture

| Trường | Giá trị |
|---|---|
| Phase | M01 — Software Architecture |
| Ngày | 2026-12-20 |
| Người thực hiện | AI agent (VitaCode) theo lệnh "giao prompt M01" của người dùng |
| Trạng thái | PARTIAL |

## 1. Kết luận

M01 PARTIAL — toàn bộ deliverable đã tạo và kiểm tra phụ thuộc module chạy PASSED có log (0 vi phạm, 0 chu trình); Acceptance "contract được review" và Exit Criteria "Architecture review ký duyệt" chờ người dùng.

## 2. Bảng deliverable (Plan §18)

| Deliverable | Trạng thái | Bằng chứng |
|---|---|---|
| Architecture Specification v1 | DONE (PROPOSAL) | `docs/architecture/architecture-spec-v1.md` |
| Contract Catalog (30 module) | DONE (PROPOSAL) | `docs/architecture/contract-catalog.md` |
| ADR Log | DONE | `docs/architecture/adr-log.md` — ADR-001..015, không đổi trạng thái |
| Cấu hình kiểm tra phụ thuộc | **PASSED** | `tools/check_dependencies.py` + `tests/unit/test_dependency_rules.py`; log `docs/status/logs/m01-dependency-check.log` |

## 3. Đối chiếu Acceptance Criteria (Plan §18)

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| Mỗi module có contract được review | NOT_VERIFIED | Contract catalog đủ 30 module; review của người dùng chưa có |
| Đồ thị phụ thuộc module không có chu trình (REQ-NFR-007) | **PASSED** | `m01-dependency-check.log`: "OK: no dependency rule violations (R1-R4)", ExitCode 0 |
| ADR đúng trạng thái | PASSED | `docs/architecture/adr-log.md` — khớp Plan §11 |

## 4. Cây thư mục đã tạo/cập nhật

```text
docs/
├── architecture/
│   ├── architecture-spec-v1.md      (mới)
│   ├── contract-catalog.md          (mới)
│   ├── adr-log.md                   (mới)
│   └── repo-structure.md            (M00)
├── status/
│   ├── feg1.md                      (mới)
│   └── logs/m01-*.log               (4 log mới)
└── reports/M01-phase-report.md      (mới)
tools/
├── __init__.py                      (mới)
└── check_dependencies.py            (mới)
tests/unit/test_dependency_rules.py  (mới)
pyproject.toml                       (mypy files += tools; pytest pythonpath += ".")
.github/workflows/ci.yml             (thêm bước dependency rules; format check += tools)
README.md                            (cập nhật lệnh quality baseline)
```

## 5. Kết quả kiểm tra phụ thuộc module

Chạy 2026-12-20 19:06 (UTC+7) trên VF-SANGNM5-L:

```text
.venv\Scripts\python.exe tools/check_dependencies.py
→ Scanned 36 Python files under ...\src\msees
→ OK: no dependency rule violations (R1-R4)
→ ExitCode: 0
```

- Quy tắc kiểm tra: R1 (domain isolation), R2 (shared independence), R3 (UI/persistence separation), R4 (no import cycles).
- Số chu trình: **0**. Số vi phạm: **0**.
- Test tự động: 3 test (skeleton sạch, CLI exit 0, phát hiện vi phạm R1 trên fixture tổng hợp) — tất cả PASSED trong `m01-pytest.log` (4 passed, gồm 1 smoke M00).
- Quality baseline sau thay đổi: ruff check PASSED, ruff format 41 file PASSED, mypy 38 file PASSED.

## 6. Known Issues / Rủi ro mới / Đề xuất Change Request

| ID | Mức độ | Mô tả | Cách tránh |
|---|---|---|---|
| KI-008 | Low | Contract catalog mới ở mức khái niệm; chữ ký chi tiết để theo phase | Đặc tả chi tiết khi bắt đầu phase tương ứng |
| KI-009 | Medium | FEG-1 mục 2, 4 vẫn `ASSUMED_BY_DELEGATION` (OD-010/011/016, vai trò, fixture, DoD) | Người dùng đóng trước gate M01/M02 |

- **Rủi ro mới:** không có ngoài RSK-014 (ranh giới module) — nay có công cụ phát hiện sớm (mitigation tăng).
- **CR:** không có.

## 7. Open Decisions bị ảnh hưởng

| OD | Việc cần người dùng làm |
|---|---|
| OD-013 | Quyết định đuôi file project + định dạng phiên bản trước M02 (M01 ghi TBD) |
| OD-014 | Quyết định định dạng import bổ sung trước M09.1 (M01 ghi TBD) |
| OD-015 | Chưa đóng — ảnh hưởng SPK-001/M06 |

## 8. Việc chưa làm và lý do

- Architecture review ký duyệt — cần người dùng (Exit Criteria).
- Review contract catalog — cần người dùng (Acceptance).
- Đặc tả chữ ký contract chi tiết — thuộc phase tương ứng (M02+), không phải M01.
- Code UI/Ribbon — M01 chỉ khái niệm (đúng phạm vi).

## 9. Xác nhận

M01 xong không tự động kéo theo M02; chờ phê duyệt gate của người dùng.
