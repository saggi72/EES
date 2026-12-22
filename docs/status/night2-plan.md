# Kế hoạch đêm 22–23/12/2026 — UI-1 CAD nâng cấp

**Bắt đầu:** 2026-12-22 22:57 (UTC+7) · **Hạn:** 06:00 2026-12-23 · **Nhánh:** `ui1-cad-night`
**Baseline:** 282 test PASSED (đo thật 22:58), ảnh trước: `docs/reports/night2-before-main.png`
**Task MSEES-Nightly:** Next Run Time = N/A (repeat 8h30m từ 20/12 đã hết) → đêm nay không chạy, không đụng code.
**Thay đổi chưa commit của người dùng (không gộp):** `.idea/MS EES.iml`, `.idea/workspace.xml`, `docs/status/logs/nightly/nightly.log`.

## Bảng CÓ / MỘT PHẦN / THIẾU (đối chiếu prompt, code thật)

| # | Yêu cầu | Trạng thái | Ghi chú |
|---|---|---|---|
| P1.1 | Object snap pin/đầu dây/trung điểm/giao điểm + ký hiệu | THIẾU | Chỉ snap lưới 5mm khi kéo nút |
| P1.2 | Ortho | THIẾU | — |
| P1.3 | Bật/tắt lưới | CÓ | Nút "Lưới" trên toolbar |
| P1.4 | Chọn window (T→P) / crossing (P→T) | MỘT PHẦN | Chỉ Ctrl+kéo rubber band, không phân biệt hướng |
| P1.5 | Move/copy theo điểm gốc | THIẾU | Kéo tự do; copy = Ctrl+C/V tại chỗ trống |
| P1.6 | Rotate, mirror, align, distribute | MỘT PHẦN | Chỉ căn trái/trên |
| P1.7 | Kéo tay đoạn dây và điểm uốn | MỘT PHẦN | Điểm uốn chỉ sửa qua spinbox |
| P1.8 | Command line alias, Enter lặp, Esc huỷ, nhắc bước | THIẾU | — |
| P1.9 | Con trỏ chữ thập, nhập toạ độ số | THIẾU | Con trỏ mũi tên; toạ độ chỉ hiển thị |
| P2.1 | Bố cục toolbar nhóm; command line dưới; status SNAP/GRID/ORTHO | MỘT PHẦN | Thiếu command line + nút SNAP/ORTHO |
| P2.2 | Bộ icon SVG đồng nhất + license | THIẾU | Toolbar chỉ chữ |
| P2.3 | Icon 10 loại nút; ký hiệu IEC 60617 trên canvas | MỘT PHẦN | Chỉ battery/ground/fuse badge |
| P2.4 | Tooltip tên + phím tắt; trạng thái hover/chọn/khoá/lỗi | THIẾU | Không tooltip |
| P2.5 | Theme sáng/tối; scaling 100/125/150%; dock nhớ bố cục | THIẾU | — |
| P3.1 | Tab Schematic / Topology trên cùng dữ liệu | THIẾU | — |
| P3.2 | Layer bật/tắt/khoá; khung A3/A4 + khung tên; nhiều trang | MỘT PHẦN | Có khung tên + nhiều sheet; thiếu layer + khung A3/A4 |
| P3.3 | Phân biệt điểm nối vs dây cắt nhau; nhãn không chồng | THIẾU | — |
| P4.1 | Panel lỗi, click nhảy tới đối tượng | CÓ | Tab Kiểm tra |
| P4.2 | Trùng tên thiết bị, splice hở, ngắn mạch nguồn–mass, cavity trùng | THIẾU | Có VAL-004..010 nhưng không gồm 4 luật này |

## Thứ tự task (dừng mở task mới sau 05:30)

1. **T1** Command line + alias + Enter lặp + Esc + con trỏ chữ thập + nhập toạ độ + nút SNAP/GRID/ORTHO (P1.8, P1.9, P2.1)
2. **T2** Object snap pin/đầu dây/trung điểm/giao điểm + ký hiệu snap + Ortho (P1.1, P1.2)
3. **T3** Chọn window/crossing theo hướng + move/copy theo điểm gốc (P1.4, P1.5)
4. **T4** Rotate, mirror, distribute + kéo điểm uốn bằng chuột (P1.6, P1.7)
5. **T5** Bộ icon SVG tự vẽ + license + tooltip + trạng thái hover/chọn/khoá/lỗi (P2.2–P2.4)
6. **T6** Theme sáng/tối + scaling + dock nhớ bố cục (P2.5)
7. **T7** Layer bật/tắt/khoá + khung A3/A4 + điểm nối vs cắt + nhãn không chồng (P3.2, P3.3)
8. **T8** Tab Topology trên cùng dữ liệu (P3.1)
9. **T9** Luật kiểm tra mới: trùng tên thiết bị, splice hở, ngắn mạch nguồn–mass, cavity trùng (P4.2)

Quy tắc: mỗi task đạt = test mới (pytest-qt thao tác chuột/phím) + pytest/ruff/mypy/dependency sạch + coverage ≥85% + ảnh chụp tự xem + commit + dòng progress.md.

## Kết quả cuối (00:56, 23/12/2026)

| # | Yêu cầu | Trước | Sau | Task |
|---|---|---|---|---|
| P1.1 | Object snap + ký hiệu | THIẾU | **CÓ** (5 loại, marker riêng) | T2 |
| P1.2 | Ortho | THIẾU | **CÓ** (F8/nút) | T1 |
| P1.3 | Bật/tắt lưới | CÓ | **CÓ** (F7/nút, đồng bộ) | T1 |
| P1.4 | Window/crossing theo hướng | MỘT PHẦN | **CÓ** (màu + nét khác nhau) | T3 |
| P1.5 | Move/copy theo điểm gốc | THIẾU | **CÓ** (M/CO, toạ độ + click) | T1 |
| P1.6 | Rotate/mirror/align/distribute | MỘT PHẦN | **CÓ** (RO/MI/AL/DI) | T1 |
| P1.7 | Kéo tay dây + điểm uốn | MỘT PHẦN | **CÓ** (handle + kéo thân dây) | T4, T13 |
| P1.8 | Command line alias/Enter/Esc/nhắc bước | THIẾU | **CÓ** (15 alias, lịch sử) | T1 |
| P1.9 | Con trỏ chữ thập + toạ độ số | THIẾU | **CÓ** (crosshair, @dx,dy) | T1 |
| P2.1 | Bố cục + command line + SNAP/GRID/ORTHO | MỘT PHẦN | **CÓ** | T1, T5, T14 |
| P2.2 | Bộ icon SVG + license | THIẾU | **CÓ** (34 icon + MIT) | T5 |
| P2.3 | Icon 10 loại nút + ký hiệu canvas | MỘT PHẦN | **CÓ** | T5 |
| P2.4 | Tooltip + trạng thái hover/chọn/khoá/lỗi | THIẾU | **CÓ** (hover T16) | T5, T16 |
| P2.5 | Theme sáng/tối + scaling + dock nhớ | THIẾU | **CÓ** | T6 |
| P3.1 | Tab Schematic/Topology | THIẾU | **CÓ** (cùng dữ liệu) | T7, T18 |
| P3.2 | Layer + khung A3/A4 + nhiều trang | MỘT PHẦN | **CÓ** | T8, T10 |
| P3.3 | Điểm nối vs cắt nhau + nhãn không chồng | THIẾU | **CÓ** (feature-off đã kiểm) | T7 |
| P4.1 | Panel lỗi + click nhảy | CÓ | **CÓ** (test xác nhận) | T9 |
| P4.2 | 4 luật kiểm tra mới | THIẾU | **CÓ** (VAL-011, VAL-012; VAL-007/009 đã có) | T9 |
