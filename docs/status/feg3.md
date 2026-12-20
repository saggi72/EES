# FEG-3 — Gate trước M03

| Trường | Giá trị |
|---|---|
| Ngày ghi | 2026-12-20 |
| Giờ ghi | 19:27 (UTC+7) |
| Căn cứ | Plan §18 (M03), §27.1; tiền lệ FEG-1/FEG-2 |
| Người dùng có mặt | Có — lệnh "bắt đầu M03" |

## Bảng FEG-3

| # | Điều kiện | Ghi nhận | Việc người dùng cần làm |
|---|---|---|---|
| 1 | Gate M02 đã duyệt | `ASSUMED_BY_DELEGATION` — lệnh trực tiếp "bắt đầu M03"; M02 chưa được ký review | Review `docs/reports/M02-phase-report.md` khi quay lại |
| 2 | FEG-1 mục 2/4 (OD-010/011/016, vai trò, fixture, DoD) | `ASSUMED_BY_DELEGATION` — vẫn mở | Đóng trước gate M03/M04 |
| 3 | OD-004 (tiêu chuẩn OEM), OD-005 (thư viện thương mại) | `TBD` — fixture synthetic (FX-DEV-01/02), library synthetic toàn bộ `UNVERIFIED` | Cung cấp tài liệu OEM / nguồn thư viện xác minh |
| 4 | OD-013 (đuôi file project) | vẫn `TBD` — `.msees` PROPOSAL | Quyết định chính thức |
| 5 | Dependency M03 | Không cần thêm — dùng SQLAlchemy/Alembic đã cài ở M02 | — |

## Ghi chú

- Không tự đóng OD nào. Fixture synthetic được ghi rõ nguồn trong `tests/fixtures/README.md`.
- M03 đúng scope Plan §18: WP3.1 Device/Part, WP3.2 Connector/Terminal/Pin, WP3.3 EndpointRef, WP3.4 Library data + trạng thái xác minh, WP3.5 fixture hai domain.
