# FEG-0 — First Execution Gate (M00)

| Trường | Giá trị |
|---|---|
| Ngày ghi | 2026-12-20 |
| Giờ ghi | 18:49 (UTC+7) |
| Căn cứ | Phụ lục A2 (chế độ tự chạy) + Plan §27.1 |
| Người dùng có mặt | Không — ủy quyền chạy M00 (Phụ lục A1) |

## Phê duyệt gate M00 (cập nhật)

| Trường | Giá trị |
|---|---|
| Người dùng phê duyệt gate M00 | **2026-12-20 19:03 (UTC+7)** — "tôi ok với gate M00" |
| Phạm vi phê duyệt | Chấp nhận kết quả M00 (deliverable + quality baseline PASSED + các mục NOT_VERIFIED đã remark) và cho phép chuyển sang bước giao prompt M01 |
| M00 status chính thức | Giữ `PARTIAL` theo Plan §24.3 (còn hạng mục phụ thuộc môi trường `NOT_VERIFIED`: máy sạch thật, CI remote, AutoCAD L3/L4) — người dùng đã chấp nhận tại gate |

**Lưu ý:** phê duyệt gate M00 **không** tự đóng các mục FEG-0 số 2–6 (OD-010/011/016, khảo sát OD, vai trò, fixture AS-04, quy ước DoD) — các mục này vẫn cần người dùng xử lý trước khi mở M01 (FEG-1 trong prompt M01).

## Bảng FEG-0

| # | Điều kiện (Plan §27.1) | Ghi nhận | Việc người dùng cần làm |
|---|---|---|---|
| 1 | Product Owner duyệt MSEES-PP-001 thành baseline 1.0; các ADR ACCEPTED được xác nhận | `ASSUMED_BY_DELEGATION` | Phê duyệt chính thức baseline 1.0 khi quay lại |
| 2 | OD-010 (nền tảng mục tiêu), OD-011 (nhân lực/thời gian), OD-016 (giấy phép) đã đóng hoặc có người phụ trách | `UNCONFIRMED` | Đóng hoặc giao người phụ trách OD-010, OD-011, OD-016 |
| 3 | Bắt đầu khảo sát OD-001 (AutoCAD), OD-004 (OEM), OD-006 (máy sản xuất), OD-002 (CAD 3D) | `UNCONFIRMED` | Khởi động khảo sát 4 OD này |
| 4 | Gán vai trò Chief Architect, QA Lead, Domain Lead (AU+IN), CAD Lead, Project Manager | `UNCONFIRMED` | Gán người vào từng vai trò |
| 5 | Nguồn fixture thật (ECU list, harness mẫu, tủ mẫu) + quy tắc làm sạch dữ liệu (AS-04) | `UNCONFIRMED` | Xác định nguồn fixture và quy tắc làm sạch |
| 6 | Đồng ý quy ước trạng thái xác minh (21.2) và DoD (24.8) | `UNCONFIRMED` | Xác nhận đồng ý quy ước |

## Ghi chú

- Không tự đóng OD nào; không tự gán người vào vai trò (Phụ lục A2).
- M00 được thực thi dưới ủy quyền `ASSUMED_BY_DELEGATION`; các mục `UNCONFIRMED` phải được xử lý trước khi mở M01.
- Bản chính thức MSEES-PP-001 hiện có tại `docs/baseline/MS EES - Project Plan tong the.md` (người dùng đã đặt ngày 2026-12-20 18:44).
