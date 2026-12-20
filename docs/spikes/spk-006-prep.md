# SPK-006 Preparation — Đóng gói Windows

| Trường | Giá trị |
|---|---|
| ID | SPK-006 |
| Trạng thái | NOT_STARTED — chỉ chuẩn bị và lập lịch (M00 WP0.5) |
| Thời điểm đề xuất | Sau SPK-001, trước M25; đề xuất một lần sớm ở M06 |
| Phase phụ thuộc | M25 |
| Rủi ro liên quan | RSK-019 |

## 1. Câu hỏi cần trả lời (Plan §10.6)

Giải pháp build Windows desktop nào phù hợp (phụ thuộc Qt/OCC/VTK, license), kích thước bộ cài và thời gian khởi động là bao nhiêu?

## 2. Điều kiện tiên quyết

- [ ] Kết quả SPK-001 (thư viện 3D chạy được trong tiến trình)
- [ ] OD-007 (giải pháp đóng gói) có ứng viên để đánh giá
- [ ] OD-016 (license PyQt6/OCC/VTK) có kết luận sơ bộ
- [ ] Máy sạch để kiểm thử cài đặt

## 3. Chuẩn bị trong M00 (đã làm)

- Ghi nhận môi trường build hiện tại (OS, Python, công cụ có sẵn)

## 4. Không thuộc M00

- Chọn/cài công cụ đóng gói, build thử — chỉ thực hiện trong spike.
