# SPK-001 Preparation — PyQt6 + Open CASCADE + VTK/PyVista

| Trường | Giá trị |
|---|---|
| ID | SPK-001 |
| Trạng thái | NOT_STARTED — chỉ chuẩn bị và lập lịch (M00 WP0.5) |
| Thời điểm đề xuất | Sau M00, trước M06 (M00.S / M06.0) |
| Phase phụ thuộc | M06, M14, M23.1 |
| Rủi ro liên quan | RSK-007, RSK-019 |

## 1. Câu hỏi cần trả lời (Plan §10.6)

Các thư viện PyQt6 + Open CASCADE + VTK/PyVista có chạy ổn định cùng nhau trong một tiến trình trên Windows không? (Qt event loop, viewport 2D/3D chung, GPU rendering/hiệu năng, picking, camera, import/export hình học, vòng đời bộ nhớ)

## 2. Điều kiện tiên quyết

- [ ] OD-015 (Python binding cho Open CASCADE) có hướng đánh giá
- [ ] OD-010 (máy tham chiếu: Windows, GPU, RAM) được xác nhận
- [ ] Môi trường Python 3.12 riêng cho spike (không đặt dependency spike vào môi trường dev chính)
- [ ] Kịch bản đo được duyệt (event loop, viewport chung, picking, memory)

## 3. Chuẩn bị trong M00 (đã làm)

- Ghi nhận cấu hình máy hiện tại trong `docs/environment/environment-report.md`
- Ghi nhận trạng thái thư viện baseline trên máy (PyQt6/OCC/VTK/PyVista có/không có)

## 4. Không thuộc M00

- Cài đặt thư viện 3D, viết prototype, chạy đo — chỉ thực hiện khi có lệnh rõ ràng (Plan + người dùng).
