# Night Plan — 2026-12-20 22:08 → 2026-12-21 06:00 (UTC+7)

| Trường | Giá trị |
|---|---|
| Bắt đầu | 2026-12-20 22:08 (UTC+7) |
| Kết thúc dự kiến | 2026-12-21 06:00 (UTC+7) |
| Nhánh git | `night-2026-12-20` (backup commit `5d7d082`, 22:10) |
| Phạm vi | **CHỈ F-A → F-G** trong `src/msees/ui1/`; không làm M-xx, không viết phase report |
| Nguyên tắc | `PASSED` cần bằng chứng chạy thật (log/ảnh/test); mỗi tính năng một commit; bộ test xanh trước mục kế |
| Người dùng | Vắng mặt đến 06:00 — quyết định theo hướng an toàn, dễ đảo, ghi `decision-log.md` |

## Lịch

| Giờ | Việc | Trạng thái |
|---|---|---|
| 22:08 | Ghi giờ, backup (commit + nhánh), đọc báo cáo 21:55 và mã | DONE |
| 22:08–22:38 | **F-A** tự kiểm báo cáo cũ → `self-audit.md` | IN PROGRESS |
| Sau F-A | **F-B** connector nối giữa chừng + net xuyên qua | |
| Sau F-B | **F-C** ánh xạ cột Excel/CSV + quy ước nhãn dây cấu hình | |
| Sau F-C | **F-D** luật kiểm tra VAL-004+ | |
| Sau F-D | **F-E** tự động sắp xếp có ghim + undo | |
| Sau F-E | **F-F** nhiều sheet + khung tên + tham chiếu vùng | |
| Sau F-F | **F-G** hoàn thiện giao diện (nếu còn thời gian) | |
| 05:00 | Dừng bắt đầu mục mới; mục dở → hoàn thiện hoặc `PARTIAL` | |
| 05:20 | Chạy bộ kiểm thử đầy đủ, chụp ảnh cửa sổ chính, thử `main.py --demo` | |
| 05:40 | Viết `docs/status/night-report.md`, đóng gói | |
| 06:00 | **Dừng hẳn** | |

## Ràng buộc (từ prompt đêm)

- Không thêm dependency; cần thì ghi `docs/status/requests.md` và làm việc khác.
- Không đụng Task Scheduler `MSEES-Nightly`, dịch vụ, biến môi trường hệ thống.
- Không đặt trạng thái cho CR / ADR / Open Decision / FEG-0 — chỉ "đề xuất" hoặc "chờ người dùng".
- `domain/` và `scene/` không import PyQt; hằng số ở `constants.py`.
- Mô hình kỹ thuật tách khỏi layout; di chuyển/sắp xếp không đổi kết nối.
- JSON dự án có `format_version`; đổi định dạng thì tăng phiên bản, giữ nhập bản cũ (có test).
- Mỗi tính năng: test kiểm tra kết quả thật + thử tắt tính năng để xác nhận test FAIL.

## Bằng chứng nền (F-A)

- pytest: 213 passed, coverage 85% — `docs/status/logs/night-fa-pytest.log`
- ruff: All checks passed — `docs/status/logs/night-fa-ruff.log`
- mypy: 138 file sạch — `docs/status/logs/night-fa-mypy.log`
- dependency rules: OK — `docs/status/logs/night-fa-deps.log`
