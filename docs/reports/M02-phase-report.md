# M02 Phase Report — Project & Database Engine

| Trường | Giá trị |
|---|---|
| Phase | M02 — Project & Database Engine |
| Ngày | 2026-12-20 |
| Người thực hiện | AI agent (VitaCode) theo lệnh "bất đầu m02" của người dùng |
| Trạng thái | PARTIAL |

## 1. Kết luận

M02 PARTIAL — toàn bộ deliverable đã tạo và test chạy PASSED có log (17 test, coverage 88%); còn chờ người dùng review + quyết OD-013 và duyệt gate.

## 2. Bảng deliverable (Plan §18)

| Deliverable | Trạng thái | Bằng chứng |
|---|---|---|
| Project file spec | DONE (PROPOSAL) | `docs/architecture/project-file-spec.md` |
| Schema v0 | DONE | `src/msees/persistence/models.py` + migration `0001_initial` |
| Migration scripts | DONE | `alembic/versions/0001_initial.py`, `0002_setting_key_index.py`; `alembic.ini`, `alembic/env.py` |
| Test report | **PASSED** | `docs/status/logs/m02-quality.log` — 17 passed; chi tiết mục 5 |
| Báo cáo benchmark | DONE (đo thật) | `docs/reports/m02-db-benchmark.md` + `docs/status/logs/m02-benchmark.log` |

## 3. Đối chiếu Acceptance Criteria (Plan §18)

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| REQ-FR-001: tạo/lưu/mở lại giống hệt (so checksum dump) | **PASSED** | `test_create_save_open_roundtrip` — checksum trước/sau bằng nhau |
| REQ-SEC-001: foreign key bật; lỗi giữa chừng không để dữ liệu nửa vời | **PASSED** | `test_foreign_keys_enforced`, `test_failed_transaction_leaves_no_partial_data` |
| REQ-SEC-002: bản sao khôi phục được sau migration | **PASSED** | `test_backup_before_migration_and_upgrade` (downgrade 0001 → mở → backup tạo → upgrade 0002 → dữ liệu còn nguyên), `test_backup_and_recover` |
| REQ-SEC-003: file hỏng được phát hiện, đề nghị khôi phục | **PASSED** | `test_corrupt_file_detected`, `test_backup_and_recover` |
| Migration trên fixture cũ thành công | **PASSED** | fixture "cũ" = project downgrade về 0001; mở lại tự upgrade lên 0002 |
| File hỏng được phát hiện | **PASSED** | như trên |

## 4. Cây thư mục đã tạo/cập nhật

```text
alembic.ini                          (mới)
alembic/
├── env.py                           (mới)
├── script.py.mako                   (mới)
└── versions/
    ├── 0001_initial.py              (mới)
    └── 0002_setting_key_index.py    (mới)
src/msees/persistence/
├── base.py                          (mới — Base, engine, session factory, FK pragma)
├── models.py                        (mới — Project, Setting, Revision)
└── dump.py                          (mới — canonical dump + checksum)
src/msees/shared/project/service.py  (mới — SC-01 Project Manager)
src/msees/shared/validation/engine.py (mới — SC-08 skeleton)
src/msees/shared/bom_revision/revision.py (mới — SC-09 prototype)
tools/benchmark_db.py                (mới — SPK-002 DB part)
tests/component/test_project_service.py   (mới)
tests/component/test_revision_prototype.py (mới)
tests/unit/test_validation_skeleton.py     (mới)
docs/architecture/project-file-spec.md     (mới)
docs/reports/m02-db-benchmark.md           (mới)
docs/status/feg2.md                        (mới)
pyproject.toml                       (dependencies: SQLAlchemy 2.1.10, alembic 1.20.1)
```

## 5. Test evidence

Chạy 2026-12-20 19:10 (UTC+7) trên VF-SANGNM5-L:

```text
ruff check .                    → All checks passed! (ExitCode 0)
ruff format --check             → 53 files already formatted (ExitCode 0)
mypy                            → Success: no issues found in 44 source files (ExitCode 0)
tools/check_dependencies.py     → OK: no dependency rule violations (R1-R4) (ExitCode 0)
pytest --cov=msees              → 17 passed in 2.24s; TOTAL coverage 88% (ExitCode 0)
```

- 17 test = 1 smoke (M00) + 3 dependency rules (M01) + 4 validation skeleton + 2 revision prototype + 7 project service.
- Coverage 88% tổng (service.py ~46% — các nhánh lỗi hiếm; validation 100%). Target coverage chính thức là PROPOSAL (Plan §21.3), chưa áp dụng ở M02.

## 6. Known Issues / Rủi ro mới / Đề xuất Change Request

| ID | Mức độ | Mô tả | Cách tránh |
|---|---|---|---|
| KI-010 | Low | `.msees` là PROPOSAL (OD-013 mở) | Đổi hằng số `PROJECT_EXTENSION` khi OD-013 chốt |
| KI-011 | Low | Backup trước migration dùng file copy (chưa dùng SQLite backup API) — an toàn vì chạy trước khi ghi | Nâng cấp dùng `sqlite3.backup` nếu bật WAL |
| KI-012 | Medium | Gate M01 chưa ký review; FEG-1 mục 2/4 vẫn mở | Người dùng review + đóng trước M03 |

- **Rủi ro mới:** không có ngoài RSK-020 (SQLite/migration) — nay có test migration + backup/recovery (mitigation tăng).
- **CR:** không có.

## 7. Open Decisions bị ảnh hưởng

| OD | Việc cần người dùng làm |
|---|---|
| OD-013 | Quyết định đuôi file + định dạng phiên bản (M02 dùng `.msees` PROPOSAL) |
| OD-010/011/016 | Vẫn mở — FEG-1 mục 2 |

## 8. Việc chưa làm và lý do

- Review/ký duyệt M01, M02 — cần người dùng.
- Pydantic cho validation — PROPOSAL, để M04.
- SPK-002 đầy đủ (QGraphicsView, project lớn) — thuộc M06.
- WAL mode, tuning SQLite — chưa cần ở M02; đo ở SPK-002 đầy đủ.

## 9. Xác nhận

M02 xong không tự động kéo theo M03; chờ phê duyệt gate của người dùng.
