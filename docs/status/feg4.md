# FEG-4 — Gate trước M04

| Trường | Giá trị |
|---|---|
| Ngày ghi | 2026-12-20 |
| Giờ ghi | 19:31 (UTC+7) |
| Căn cứ | Plan §18 (M04), §27.1; tiền lệ FEG-1..3 |
| Người dùng có mặt | Có — lệnh "oke m04 ko hỏi lại cần phê duyệt chạy thử lấy UI" |

## Bảng FEG-4

| # | Điều kiện | Ghi nhận | Việc người dùng cần làm |
|---|---|---|---|
| 1 | Gate M03 đã duyệt | `ASSUMED_BY_DELEGATION` — người dùng lệnh trực tiếp, không hỏi lại phê duyệt | Review M01–M03 khi quay lại |
| 2 | FEG-1 mục 2/4 (OD-010/011/016, vai trò, fixture, DoD) | `ASSUMED_BY_DELEGATION` — vẫn mở | Đóng trước gate M04/M05 |
| 3 | OD-004 (quy ước đặt tên net/signal) | `TBD` — quy ước tạm `N-<tên>`, ghi decision-log | Cung cấp quy ước OEM |
| 4 | Dependency M04: NetworkX (Plan §10.5, gán M04) | Cài vào `.venv` (log `m04-install-deps.log`) | — |
| 5 | UI trial theo lệnh người dùng: PyQt6 (baseline BD-10) | Cài vào `.venv` cho demo (log) | — |

## Ghi chú

- UI trial là demo read-only ngoài scope dữ liệu của M04, theo lệnh trực tiếp của người dùng; **không phải UI sản phẩm** (UI sản phẩm thuộc M06+).
- Không tự đóng OD nào.
