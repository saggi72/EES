# Template mẫu — Excel & DXF (UI-1)

Sinh tự động bằng `tools/make_templates.py`. Sửa template rồi nhập lại
qua nút **DXF/Excel** trên toolbar của editor (`main.py`).

## pins_wires_template.xlsx

- Sheet **Pins**: Nút | Loại | Mã pin | Tín hiệu
  - Loại hợp lệ: ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF
- Sheet **Wires**: Nhãn | Từ | Tới | Số đoạn | Tiết diện | Màu | Loại dây | Dài (mm)
  - Từ/Tới dùng nhãn `Nút.MãPin` (ví dụ `ECU-A.1`)
  - Cột Nhãn và Dài (mm) chỉ để đọc — khi nhập sẽ được tính lại

## schematic_template.dxf

- Layer **NODES**: khung nút + chấm pin
- Layer **WIRES**: polyline dây — chỉ entity trên layer này được nhập
- Layer **TEXT**: tên nút, mã pin, nhãn dây
- Đơn vị: mm (INSUNITS=4)
- Khi nhập, đầu/cuối dây được snap vào pin gần nhất (dung sai 15 mm)

## Quy trình gợi ý

1. Mở editor: `.venv\Scripts\python.exe main.py`
2. Nhập Excel để tạo nút + dây từ bảng
3. Xuất DXF để kiểm tra bằng CAD viewer (FreeCAD/BricsCAD)
4. Sửa trong editor, xuất lại Excel/DXF khi cần
