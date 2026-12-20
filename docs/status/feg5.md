# FEG-5 — Gate trước M05

| Trường | Giá trị |
|---|---|
| Ngày ghi | 2026-12-20 |
| Căn cứ | Plan §18 (M05), §27.1; CR-001 (ACCEPTED); tiền lệ FEG-1..4 |
| Người dùng có mặt | Có — lệnh "chấp nhận chạy hết còn thiếu sót ở đâu để lại" |

## Bảng FEG-5

| # | Điều kiện | Ghi nhận | Việc người dùng cần làm |
|---|---|---|---|
| 1 | Gate M04 đã duyệt | `ASSUMED_BY_DELEGATION` — lệnh trực tiếp "chạy hết" | Review M01–M04 khi quay lại |
| 2 | CR-001 được duyệt | **ACCEPTED** — 2026-12-20 | — |
| 3 | FEG-1 mục 2/4 (OD-010/011/016, vai trò, fixture, DoD) | `ASSUMED_BY_DELEGATION` — vẫn mở | Đóng trước gate M06+ |
| 4 | OD-021 (nghĩa `912/5`), OD-022 (màu/loại dây) | `TBD` — parser cấu hình được; AS-07 | Cung cấp quy ước OEM |
| 5 | Dependency M05 | Không cần thêm — dùng SQLAlchemy/Alembic đã cài | — |

## Ghi chú

- M05 triển khai cả REQ-FR-004 (Plan) và REQ-WIRE-001/002/004 (CR-001).
- Không tự đóng OD nào.
