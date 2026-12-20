# SPK-006 Report — Windows Packaging

| Trường | Giá trị |
|---|---|
| Spike | SPK-006 (Plan §10.6) |
| Ngày | 2026-12-20 |
| Trạng thái | **PASSED (probe)** — pipeline đóng gói hoạt động; GUI full-stack chưa đóng gói |
| Môi trường | VF-SANGNM5-L, Windows 11 Pro 26200, Python 3.12.3 |

## 1. Câu hỏi

Giải pháp build Windows nào phù hợp và kích thước/thời gian khởi động bao nhiêu?

## 2. Kết quả đo thật

| Hạng mục | Kết quả | Bằng chứng |
|---|---|---|
| PyInstaller 6.22.3 cài đặt | PASSED | `docs/status/logs/spk006-packaging.log` |
| Build onefile console probe | PASSED — 19.5 s | log |
| Exe chạy độc lập (không cần Python) | PASSED — output đúng | log |
| Kích thước exe probe | 8.033.334 bytes (~8 MB) | log |
| GUI full-stack (PyQt6 + VTK + SQLAlchemy) | **NOT_VERIFIED** — chưa build | cần thử riêng |

## 3. Kết luận

- PyInstaller là giải pháp khả thi cho Windows desktop (đề xuất cho OD-007).
- Exe probe chạy độc lập, pipeline hoạt động.
- GUI full-stack với PyQt6+VTK sẽ lớn hơn nhiều (~150–250 MB ước tính) — cần đo thật khi build GUI (TBD).

## 4. Ảnh hưởng

- OD-007 (giải pháp đóng gói): đề xuất PyInstaller, chờ duyệt.
- RSK-019: giảm một phần (pipeline OK); kích thước GUI còn TBD.
