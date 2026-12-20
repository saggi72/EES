# FEG-2 — Gate trước M02

| Trường | Giá trị |
|---|---|
| Ngày ghi | 2026-12-20 |
| Giờ ghi | 19:09 (UTC+7) |
| Căn cứ | Plan §18 (M02), §27.1; tiền lệ FEG-1 |
| Người dùng có mặt | Có — lệnh "bất đầu m02" lúc 19:08 (UTC+7) |

## Bảng FEG-2

| # | Điều kiện | Ghi nhận | Việc người dùng cần làm |
|---|---|---|---|
| 1 | Gate M01 đã duyệt (Architecture Spec, Contract Catalog, ADR Log, dependency check) | `ASSUMED_BY_DELEGATION` — người dùng lệnh "bất đầu m02" trực tiếp, chưa ký review M01 | Review `docs/architecture/` + `docs/reports/M01-phase-report.md` khi quay lại |
| 2 | FEG-1 mục 2/4 (OD-010/011/016, vai trò, fixture, DoD) | `ASSUMED_BY_DELEGATION` — vẫn mở | Đóng trước gate M02/M03 |
| 3 | OD-013 (đuôi file project, định dạng phiên bản) | `TBD` → dùng `.msees` PROPOSAL (ví dụ trong ADR-015); không chốt cứng | Quyết định chính thức trước M03 |
| 4 | Dependency M02: SQLAlchemy (baseline CONFIRMED BD-14), Alembic (thuộc scope M02 theo Plan §18) | **ĐÃ CÀI** — SQLAlchemy 2.1.10, Alembic 1.20.1 (log `m02-install-deps.log`) | — |
| 5 | Pydantic cho Validation Engine (Plan §10.5 PROPOSAL) | **KHÔNG cài** — dùng stdlib dataclasses cho khung; Pydantic để quyết ở M04 | Quyết định khi mở M04 |

## Ghi chú

- Không tự đóng OD nào; `.msees` chỉ là PROPOSAL có thể đổi bằng một hằng số.
- M02 là phase code thật đầu tiên (Project Manager, schema, migration, backup/recovery, validation skeleton, revision prototype, benchmark) — đúng scope Plan §18.
