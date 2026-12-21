# Hướng dẫn sử dụng — MS EES Trình soạn sơ đồ (UI-1)

**Phiên bản:** UI-1 sau phiên đêm 2026-12-20 (F-A → F-G)
**Cập nhật:** 2026-12-21
**Đối tượng:** kỹ sư thiết kế hệ thống dây điện ô tô (wire harness) dùng công cụ này để vẽ, kiểm tra và xuất sơ đồ nguyên lý.

> Tài liệu này mô tả đúng những gì phần mềm hiện có. Mọi ảnh chụp trong tài liệu được tạo trực tiếp từ phần mềm (`docs/reports/night-*.png`).

---

## 1. Khởi động

```bash
# Chạy bình thường
.venv/Scripts/python.exe main.py

# Chạy với sơ đồ mẫu (demo) để xem nhanh giao diện
.venv/Scripts/python.exe main.py --demo
```

Yêu cầu môi trường: Python 3.12, PyQt6, SQLite/SQLAlchemy, ezdxf, openpyxl, reportlab (đã cài trong `.venv`).

---

## 2. Giao diện chính

![Cửa sổ chính](reports/night-fg-main-window.png)

Bố cục cửa sổ chính:

| Vùng | Nội dung |
| --- | --- |
| **Thanh menu** | MS EES · Project_Moi · Sơ đồ · Dữ liệu · Kiểm tra · Hiển thị · Cài đặt |
| **Thanh công cụ** | Nhập/Xuất, Lưu, Xuất DXF, Undo, Redo, Wire mode, Fit, Xoá, Nhân đôi, Lưu, Mở, Sao chép, Dán, Zoom chọn, Kiểm tra, Căn trái, Căn trên, Tự sắp xếp, JIG |
| **Thư viện nút (trái)** | 10 loại: ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF, BREAKOUT, LOAD, BATTERY, GROUND |
| **Canvas (giữa)** | Lưới mm, thước vùng A/B/C… và 1/2/3…, tab sheet phía trên, khung tên phía dưới |
| **Thuộc tính (phải)** | Từ, Tới, Số đoạn, Tiết diện, Màu, Loại dây, Điểm uốn X, Tên nút |
| **Bảng dữ liệu (dưới)** | 3 tab: Bảng pin · Bảng dây · Kiểm tra |
| **Thanh trạng thái** | Thông báo thao tác · số nút/dây/tổng mm · Zoom · tọa độ x/y |

---

## 3. Thao tác cơ bản

### 3.1 Thêm nút
Kéo một loại nút từ thư viện trái thả vào canvas. Nút tự tìm vị trí trống gần nhất (không chồng nút khác), tự bám lưới 5 mm.

### 3.2 Nối dây
- Bật **Wire mode** trên thanh công cụ (hoặc phím tắt trong menu), rồi **click pin → click pin**, hoặc **kéo từ pin → pin**.
- Mỗi nút có các chấm pin bên phải; rê chuột vào pin sẽ phóng to để dễ bấm.

### 3.3 Di chuyển, chọn, xoá
- Kéo nút để di chuyển (bám lưới 5 mm).
- Ctrl + kéo: chọn khung nhiều nút.
- Delete: xoá nút/dây đang chọn. Ctrl+D: nhân đôi. Ctrl+C / Ctrl+V: sao chép / dán.
- Ctrl+Z / Ctrl+Y: undo / redo (mọi thao tác đều undo được).

### 3.4 Điều hướng canvas
- Lăn chuột: zoom. Giữ **Space + kéo trái** hoặc **chuột giữa**: pan.
- Nút **Fit**: vừa khung toàn bộ sơ đồ (không tính khung tên).

---

## 4. Cặp connector nối giữa chừng (F-B)

Dùng khi một dây đi qua **cặp connector nối** (ví dụ B01 pin 17 ↔ A02 pin 18): hai nửa connector được nối với nhau theo cặp pin, và net được nhận là **cùng một net** xuyên qua cặp.

![Cặp connector trên canvas](reports/night-fb-connector-pair.png)

**Cách làm:**
1. Đặt hai nửa connector lên canvas (ví dụ B01 và A02).
2. Menu **Sơ đồ → Nối cặp connector...**
3. Chọn **Nửa A** và **Nửa B**, rồi nối từng cặp pin trong bảng (Pin A ↔ Pin B).
4. Bấm **Tạo cặp**. Cặp hiện trên canvas bằng nét tím đứt.

**Kết quả:**
- Netlist, kiểm tra dữ liệu và **JIG** đều lần xuyên qua cặp tới ECU đầu kia.
- Lưu/mở JSON giữ nguyên cặp (định dạng `format_version` 2 trở lên).

---

## 5. Nhập Excel / CSV với ánh xạ cột (F-C)

![Hộp thoại ánh xạ cột](reports/night-fc-column-mapping.png)

**Cách làm:**
1. Menu **Dữ liệu → Nhập Excel** (hoặc **Nhập CSV**).
2. Hộp thoại **Ánh xạ cột** hiện ra:
   - Tự nhận diện tên cột theo tiếng Việt hoặc tiếng Anh (Nút/Loại/Mã pin/Tín hiệu; Từ/Tới/Số đoạn/Tiết diện/Màu/Loại dây).
   - Người dùng chỉnh lại từng cột bằng combo nếu tên cột khác.
   - **Xem trước 10 dòng** ngay khi đổi ánh xạ.
3. Bấm **Kiểm tra**: báo trước các dòng lỗi (thiếu pin, pin trùng, dây trùng, thiếu cột bắt buộc).
4. Bấm **Nhập** (chỉ cho phép khi không còn dòng lỗi).

**Lưu ý:**
- Nhập Excel **thay thế** dự án hiện tại.
- Nhập CSV **ghép thêm dây** vào dự án đang mở (pin lấy từ dự án hiện có).
- Tệp mẫu: `tools/templates/pins_wires_template.xlsx` (sheet Pins + Wires).

---

## 6. Quy ước nhãn dây cấu hình (F-C)

![Hộp thoại quy ước nhãn dây](reports/night-fg-label-dialog.png)

**Cách làm:**
1. Menu **Cài đặt → Quy ước nhãn dây...**
2. Sửa mẫu nhãn. Các trường dùng được: `{segment}`, `{cross_section}`, `{color}`, `{wire_type}`, `{number}`.
3. Xem trước ngay trong hộp thoại, bấm **Lưu**.

**Mặc định:** `{segment}_{cross_section} {color} {wire_type}` → ví dụ `912/5_0.35 B FLRY-A`.

Quy ước được lưu vào tệp **`label_format.json`** ở thư mục làm việc — không cứng trong mã. Sửa tệp hoặc xoá tệp (về mặc định) đều được. Nhãn trên canvas, bảng pin, bảng dây, DXF, Excel, BOM đổi theo ngay.

![Nhãn dây đổi theo quy ước](reports/night-fc-label-format.png)

---

## 7. Kiểm tra dữ liệu — VAL-001 → VAL-010 (F-D)

![Bảng kiểm tra với các luật mới](reports/night-fd-validation.png)

Menu **Kiểm tra → Kiểm tra dữ liệu** (hoặc **F5**). Kết quả hiện ở tab **Kiểm tra**; **bấm vào một dòng sẽ nhảy tới đối tượng** trên canvas.

| Mã | Mức | Nội dung |
| --- | --- | --- |
| VAL-001 | ERROR | Trùng kết nối giữa hai đầu |
| VAL-002 | WARNING | Pin chưa nối |
| VAL-003 | WARNING | Dây thiếu số dây |
| VAL-004 | ERROR | Số dây trùng giữa hai net khác nhau |
| VAL-005 | ERROR | Dây một đầu hở (đầu không trỏ tới pin tồn tại) |
| VAL-006 | WARNING | Tiết diện vượt mức cho phép của pin/fuse (**mặc định TBD = tắt**) |
| VAL-007 | WARNING | Splice dưới 2 dây |
| VAL-008 | WARNING | Fuse không có cổng ra (OUT chưa nối) |
| VAL-009 | WARNING | Pin gán trùng (một pin dùng cho nhiều dây) |
| VAL-010 | WARNING | Mass/Ground không nối |

**Ngưỡng VAL-006:** điền tệp `validation_config.json` ở thư mục làm việc khi có dữ liệu OEM, ví dụ:

```json
{
  "max_cross_section_by_kind": { "ECU": 1.0, "FUSE": 2.0 }
}
```

Chưa có dữ liệu thì để trống — phần mềm **không tự bịa** giới hạn.

---

## 8. Tự động sắp xếp + ghim vị trí (F-E)

![Tự sắp xếp với 1 nút ghim](reports/night-fe-auto-layout.png)

**Cách làm:**
1. Menu **Sơ đồ → Tự sắp xếp** (hoặc nút **Tự sắp xếp** trên thanh công cụ).
2. Thuật toán xác định (cùng đầu vào → cùng kết quả):
   - Nguồn/mass (BATTERY, FUSE, MASS, GROUND) → cột **trái**.
   - ECU và trung gian (SPLICE, LOAD, CROSS_REF, BREAKOUT) → cột **giữa**.
   - Connector ngoại vi → hàng **dưới**.
   - Thứ tự trong cột theo barycenter của các nút đã nối (giảm giao cắt), không chồng nút.
3. **Ghim nút:** chọn nút → menu **Sơ đồ → Ghim/Bỏ ghim vị trí nút** (hoặc menu chuột phải). Nút đã ghim **không bị đổi vị trí** khi tự sắp xếp.
4. Toàn bộ lần sắp xếp là **một bước Undo** (Ctrl+Z hoàn nguyên ngay).

Kết nối dây không bao giờ thay đổi khi di chuyển hay tự sắp xếp.

---

## 9. Nhiều sheet, khung tên, tham chiếu vùng (F-F)

![Sheet 1 với CROSS_REF và khung tên](reports/night-ff-sheet1.png)

**Nhiều sheet:**
- Tab sheet nằm phía trên canvas (Sheet-01, Sheet-02…).
- Menu **Sơ đồ → Thêm sheet** để thêm sheet mới; mỗi sheet có dữ liệu, layout và khung tên riêng.

**Khung tên & thước vùng:**
- Mỗi sheet có **khung tên** ở dưới canvas: Dự án, Sheet, Tên bản vẽ, Số bản vẽ, Phiên bản, Ngày, Người vẽ (chưa biết thì ghi **TBD**).
- Canvas có **lưới tham chiếu vùng** kiểu bản vẽ CAD: cột đánh chữ **A, B, C…**, hàng đánh số **1, 2, 3…**.

**CROSS_REF sang sheet khác:**
1. Đặt nút **CROSS_REF** lên canvas và chọn nó.
2. Menu **Sơ đồ → Đặt tham chiếu CROSS_REF...** → chọn **sheet đích** và **nút đích**.
3. **Double-click** nút CROSS_REF để **nhảy sang sheet đích** và chọn đúng nút đích.

![Nhảy sang Sheet 2 qua CROSS_REF](reports/night-ff-sheet2.png)

**Xuất PDF:** menu **Dữ liệu → Xuất PDF** — mỗi sheet một trang, có khung tên và thước vùng. Ví dụ: `docs/reports/night-ff-schematic.pdf`.

---

## 10. JIG (view kiểm tra dây)

![Cửa sổ JIG](reports/night-fg-jig-window.png)

**Cách làm:**
1. Menu **Sơ đồ → Tạo JIG**.
2. Chọn các ECU cần giữ trong hộp thoại.
3. Cửa sổ JIG mở ra: chỉ giữ các net nối tới ECU đã chọn, lần xuyên qua splice và **cặp connector**; net ngoài được thay bằng breakout hoặc tại giả; cảnh báo hiện ở dưới.
4. Nút **Chọn ECU** để chọn lại, **Xuất JIG** để xuất tệp.

---

## 11. Xuất / nhập tệp

| Chức năng | Menu | Ghi chú |
| --- | --- | --- |
| Lưu / Mở dự án | MS EES → Lưu / Mở (Ctrl+S / Ctrl+O) | JSON `format_version` 3 (nhiều sheet); tệp v1/v2 vẫn mở được (thành 1 sheet) |
| Xuất DXF | Dữ liệu → Xuất DXF | Đơn vị mm, mở được bằng CAD |
| Xuất Excel | Dữ liệu → Xuất Excel | Bảng pin + dây |
| Xuất PDF | Dữ liệu → Xuất PDF | Mỗi sheet 1 trang + khung tên |
| Xuất Netlist | Dữ liệu → Xuất Netlist | Net đã gộp qua splice + cặp connector |
| Xuất BOM | Dữ liệu → Xuất BOM | 3 sheet |
| Lưu DB / Mở DB | Dữ liệu → Lưu DB / Mở DB | SQLite |

---

## 12. Phím tắt (F1)

Menu **Cài đặt → Trợ giúp** (hoặc **F1**) hiện danh sách phím tắt — danh sách này được **kiểm tra tự động khớp với phím tắt thật** của phần mềm.

![Danh sách phím tắt F1](reports/night-fg-f1-help.png)

| Phím | Tác dụng |
| --- | --- |
| Space + kéo trái / chuột giữa | Pan |
| Ctrl + kéo | Chọn khung |
| Lăn chuột | Zoom |
| Ctrl+S / Ctrl+O | Lưu / Mở dự án |
| Ctrl+C / Ctrl+V | Sao chép / Dán |
| Ctrl+D | Nhân đôi |
| Delete | Xoá |
| Ctrl+Z / Ctrl+Y | Undo / Redo |
| F5 | Kiểm tra dữ liệu |
| F1 | Trợ giúp |
| Double-click CROSS_REF | Nhảy sang sheet đích |

---

## 13. Ẩn/hiện panel

Menu **Hiển thị** cho phép bật/tắt: Bảng công cụ (trái), Thuộc tính (phải), Bảng dữ liệu (dưới), Lịch sử thao tác. Thanh trạng thái hiển thị đầy đủ ở kích thước 1100×750.

---

## 14. Hộp thoại khác

| Hộp thoại | Ảnh |
| --- | --- |
| Nối cặp connector | ![Cặp connector](reports/night-fg-pair-dialog.png) |
| Quy ước nhãn dây | ![Nhãn dây](reports/night-fg-label-dialog.png) |
| Tham chiếu CROSS_REF | ![CROSS_REF](reports/night-fg-crossref-dialog.png) |

---

## 15. Sơ đồ demo đầy đủ

![Demo đầy đủ](reports/night-final-demo.png)

Chạy `main.py --demo` để xem sơ đồ mẫu: ECU → cặp connector → splice → hai ECU, có mass, fuse, battery, cross-ref.

---

## 16. Câu hỏi thường gặp

**Hỏi: Nhãn dây hiện sai mẫu?**
Kiểm tra tệp `label_format.json` ở thư mục làm việc; xoá tệp để về mặc định.

**Hỏi: VAL-006 không báo gì dù tiết diện lớn?**
Đúng — mặc định ngưỡng là TBD (tắt). Điền `validation_config.json` để bật.

**Hỏi: Tự sắp xếp làm mất vị trí tôi đã chỉnh?**
Ghim nút trước (menu Sơ đồ → Ghim/Bỏ ghim vị trí nút), hoặc Ctrl+Z để hoàn nguyên (1 bước).

**Hỏi: Mở tệp dự án cũ có được không?**
Được — tệp v1/v2 tự chuyển thành dự án 1 sheet.

**Hỏi: Nhập CSV báo "Thiếu pin"?**
CSV chỉ ghép dây vào dự án đang mở; pin phải có sẵn trong dự án. Nhập Excel nếu cần tạo cả pin.

---

## 17. Tài liệu liên quan

- Báo cáo phiên đêm: `docs/status/night-report.md`
- Tự kiểm báo cáo cũ: `docs/status/self-audit.md`
- Nhật ký quyết định: `docs/status/decision-log.md`
- Tiến độ: `docs/status/progress.md`
- Gói thay đổi: `docs/reports/night-package.zip`
