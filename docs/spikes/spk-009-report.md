# SPK-009 Report — Schematic Editor Performance

| Trường | Giá trị |
|---|---|
| Spike | SPK-009 (CR-001) |
| Ngày | 2026-12-20 |
| Trạng thái | **PASSED** |
| Môi trường | VF-SANGNM5-L, Windows 11 Pro 26200, i5-13420H, Python 3.12.3 |

## 1. Câu hỏi

Ngưỡng hiệu năng thực tế của Schematic Editor với sơ đồ lớn là bao nhiêu?

## 2. Kết quả đo thật (2000 symbol)

| Phép đo | Kết quả |
|---|---|
| Tổng thời gian đặt 2000 symbol | 952,1 ms |
| Trung bình mỗi symbol | 0,476 ms |
| Truy vấn danh sách 2000 instance | 8,2 ms |

Bằng chứng: `docs/status/logs/spk009-benchmark.log`.

## 3. Kết luận

- Đặt symbol nhanh (0,476 ms/symbol) — 2000 symbol dưới 1 giây.
- Truy vấn layout nhanh (8,2 ms).
- Render canvas (QGraphicsView) chưa đo fps — cần SPK-002 đầy đủ với GUI (NOT_VERIFIED).

## 4. Ảnh hưởng

- RSK-026 (hiệu năng sơ đồ lớn): giảm — dữ liệu đặt symbol OK; render còn TBD.
- REQ-NFR-001 (fps): vẫn NOT_VERIFIED — cần benchmark canvas GUI.
