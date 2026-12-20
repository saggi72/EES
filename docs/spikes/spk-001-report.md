# SPK-001 Report — PyQt6 + Open CASCADE + VTK/PyVista

| Trường | Giá trị |
|---|---|
| Spike | SPK-001 (Plan §10.6) |
| Ngày | 2026-12-20 |
| Trạng thái | **PARTIAL** — VTK+Qt PASSED; OCC NOT_VERIFIED (wheel bị proxy chặn) |
| Môi trường | VF-SANGNM5-L, Windows 11 Pro 26200, i5-13420H, Intel UHD, Python 3.12.3 |

## 1. Câu hỏi cần trả lời

Các thư viện PyQt6 + Open CASCADE + VTK/PyVista có chạy ổn định cùng nhau trong một tiến trình trên Windows không?

## 2. Kết quả đo thật

| Thành phần | Kết quả | Bằng chứng |
|---|---|---|
| PyQt6 6.12.1 + VTK 9.7.2 trong cùng process | **PASSED** | `docs/status/logs/spk001-vtk-qt.log` attempt 2–4 |
| Render cone trong QVTKRenderWindowInteractor | PASSED — 62.5 ms | `docs/reports/spk001-vtk-qt.png` |
| Offscreen platform (QT_QPA_PLATFORM=offscreen) | **FAILED** — segfault, không có pixel format OpenGL | attempt 1, ExitCode 139 |
| Open CASCADE (cadquery-ocp) | **NOT_VERIFIED** — wheel 403 bị proxy chặn | `docs/status/logs/m23-install-3d.log` |
| VTK offscreen screenshot | PASSED qua vtkWindowToImageFilter (widget.grab() trả ảnh đen) | attempt 4 |

## 3. Kết luận

- **VTK + Qt: PASSED** — chạy được cùng process, render đúng, có ảnh xác minh.
- **OCC: NOT_VERIFIED** — không cài được do proxy; cần mirror nội bộ hoặc môi trường khác.
- **Khuyến nghị:** dùng platform Windows thật cho 3D (không offscreen); 3D viewport khả thi về mặt Qt/VTK.

## 4. Ảnh hưởng ADR/Rủi ro

- ADR-007 (3D CAD Engine): VTK phần hiển thị được xác nhận một phần; OCC vẫn OPEN (OD-015).
- RSK-007 (tích hợp Qt/OCC/VTK): giảm một phần (VTK+Qt OK); phần OCC còn nguyên.
- RSK-019 (đóng gói): VTK thêm ~100MB — cần tính vào SPK-006.
