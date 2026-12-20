# Project File Specification v0 — MS EES (M02)

| Trường | Giá trị |
|---|---|
| Document ID | MSEES-PFS-001 |
| Phiên bản | 0.1 (schema v0) |
| Phase | M02 — Project & Database Engine |
| Trạng thái | PROPOSAL — OD-013 (đuôi file, định dạng phiên bản) còn mở |
| Ngày | 2026-12-20 |
| Tham chiếu | ADR-015 (PROPOSED), Plan §13.7, REQ-FR-001, REQ-SEC-001..003 |

## 1. Định dạng file project

- **Một file SQLite duy nhất** chứa toàn bộ dữ liệu project (ADR-015).
- **Đuôi file:** `.msees` — PROPOSAL theo ví dụ trong ADR-015; **chưa chốt** (OD-013). Đổi đuôi chỉ cần đổi hằng số `PROJECT_EXTENSION` trong `msees/shared/project/service.py`.
- **Encoding:** SQLite mặc định (UTF-8).
- **Foreign keys:** bật (`PRAGMA foreign_keys=ON`) trên mọi kết nối (REQ-SEC-001).

## 2. Schema v0 (migration 0001 + 0002)

| Bảng | Cột | Ghi chú |
|---|---|---|
| `project` | id (PK), name, created_at | SC-01 sở hữu |
| `setting` | id (PK), project_id (FK→project, CASCADE), key, value | SC-01 sở hữu; index `ix_setting_key` (0002) |
| `revision` | id (PK), project_id (FK→project, CASCADE), created_at, author, note, snapshot_json | SC-09 sở hữu (prototype M02) |
| `alembic_version` | version_num | Alembic quản lý; không thuộc metadata MS EES |

## 3. Phiên bản schema và migration

- Phiên bản schema lưu trong bảng `alembic_version` (Alembic).
- Migration scripts: `alembic/versions/` — hiện có `0001_initial`, `0002_setting_key_index`.
- **Backup tự động trước migration** (REQ-SEC-002): khi mở file có schema khác head, hệ thống tạo bản sao `<tên>.backup-<UTC timestamp>.msees` cùng thư mục trước khi chạy migration.
- Nếu migration thất bại (ví dụ file từ phiên bản mới hơn): `ProjectVersionError`, bản backup được giữ nguyên.

## 4. Kiểm tra toàn vẹn và phục hồi

| Tình huống | Hành vi |
|---|---|
| File không phải SQLite / hỏng | `ProjectCorruptError` kèm gợi ý khôi phục từ backup (REQ-SEC-003) |
| File SQLite hợp lệ nhưng thiếu bảng `alembic_version` | `ProjectCorruptError` (không phải project MS EES) |
| `PRAGMA integrity_check` ≠ "ok" | `ProjectCorruptError` |
| Phục hồi | `ProjectService.recover_from_backup(backup, target)` — chỉ khi project đã đóng |

## 5. Backup thủ công

- `ProjectService.backup(dest)` dùng SQLite Online Backup API (`sqlite3.Connection.backup`) → bản sao nhất quán kể cả khi có dữ liệu chưa checkpoint.

## 6. Checksum nội dung (REQ-FR-001)

- `msees.persistence.dump.dump_checksum(engine)` — dump toàn bộ bảng (trừ `alembic_version`) sang JSON chuẩn hóa (sort keys, sort rows) rồi SHA-256.
- Dùng để so sánh nội dung trước/sau save-reopen trong test.

## 7. Giới hạn của v0 (TBD)

| Hạng mục | Trạng thái |
|---|---|
| Đuôi file chính thức | TBD — OD-013 |
| Định dạng phiên bản phần mềm ghi trong file | TBD — OD-013 |
| WAL mode / tuning SQLite | TBD — đo ở SPK-002 đầy đủ (M06) |
| Migration hai chiều đầy đủ | Prototype (0001↔0002 có downgrade) |
| Mã hóa file project | Ngoài phạm vi giai đoạn đầu |
