# MS Electrical Engineering Studio (MS EES) – Project Plan tổng thể

Dec 20, 2026 · @SangNguyen

## 1. Cover / Document Control

Tài liệu này là baseline kế hoạch cho MS EES. **Đây là tài liệu lập kế hoạch; chưa có dòng code, repository, prototype hay kết quả kiểm thử nào được tạo ra.** Mọi trạng thái xác minh hiện tại là NOT\_IMPLEMENTED hoặc NOT\_VERIFIED.

| Trường | Giá trị |
| --- | --- |
| Document ID | MSEES-PP-001 |
| Tên tài liệu | MS EES – Project Plan tổng thể (Master Plan) |
| Phiên bản | 0.1 – DRAFT (dựa trên Master Prompt v1.0) |
| Trạng thái | PROPOSED – chờ review và phê duyệt baseline |
| Ngày lập | 2026-12-20 |
| Phạm vi nhiệm vụ | Phân tích, lập kế hoạch, đặc tả, quyết định kiến trúc. Không triển khai |
| Người phê duyệt | TBD (Product Owner) |
| Tài liệu liên quan | Requirement Traceability Matrix, ADR Log, Risk Register, Phase Reports (sẽ tạo khi thực thi) |

**Quy ước nhãn trạng thái nội dung** (dùng xuyên suốt tài liệu):

| Nhãn | Ý nghĩa |
| --- | --- |
| CONFIRMED | Quyết định đã chốt trong Master Prompt mục 3, không đổi nếu không có Change Request |
| PROPOSAL | Đề xuất của kế hoạch, chờ xác minh hoặc phê duyệt |
| ASSUMPTION | Giả định tạm dùng để lập kế hoạch, phải được xác nhận |
| OPEN / TBD | Chưa đủ dữ liệu; kèm cách xác minh |

**Quy ước trạng thái xác minh:** NOT\_IMPLEMENTED → NOT\_VERIFIED → FAILED / PASSED → PRODUCTION\_READY. PASSED chỉ được dùng khi có bằng chứng kiểm thử truy xuất được; PRODUCTION\_READY chỉ khi đã xác minh trên môi trường hoặc quy trình sản xuất đích.

**Quy ước ID:** REQ-\<nhóm>-\<số> (yêu cầu), ADR-\<số>, M\<xx> (phase), RSK-\<số> (rủi ro), TC-\<nhóm>-\<số> (test case), SPK-\<số> (technical spike), OD-\<số> (open decision), CR-\<số> (change request).

## 2. Executive Summary

MS EES là nền tảng Engineering CAD desktop độc lập (Python 3.12 + PyQt6) để thiết kế, kiểm tra và xuất dữ liệu kỹ thuật điện cho hai domain dùng chung một lõi kỹ thuật: **Automotive** (ưu tiên trước) và **Industrial** (ưu tiên sau). Kế hoạch gồm 26 phase (M00–M25) theo kiến trúc Modular Monolith, với Engineering Database là Single Source of Truth.

- **Mục tiêu:** quản lý dữ liệu kỹ thuật có cấu trúc đến mức endpoint (connector/terminal/pin), vẽ 2D, thiết kế hình học 3D, kiểm tra nhất quán, sinh tài liệu sản xuất và xuất file CAD mở được bằng phần mềm ngoài.
- **Đối tượng sử dụng:** kỹ sư E/E và harness (Automotive); kỹ sư điện công nghiệp, thiết kế tủ điện và kỹ thuật sản xuất tủ (Industrial); kỹ sư sản xuất đọc manufacturing data.
- **Định hướng CAD và Export:** AutoCAD-first; DXF là định dạng 2D được triển khai và kiểm chứng đầu tiên (P0); DWG đi qua adapter/SDK được đánh giá riêng (technical spike M09.5); STEP/IGES/GLB cho 3D; xuất từng bản vẽ hoặc toàn bộ Project Package có manifest và checksum.
- **Giá trị kỹ thuật:** một nguồn dữ liệu gốc → bản vẽ, danh sách sản xuất và file CAD luôn nhất quán và truy vết được theo revision.
- **Ngoài phạm vi giai đoạn đầu:** microservices, cloud/multi-user real-time, PLM tích hợp, mô phỏng điện (SPICE/EMC), xuất đúng định dạng của một máy cắt/crimp cụ thể, thư viện linh kiện thương mại và tiêu chuẩn OEM cụ thể (xem mục 4).
- **Lưu ý trung thực:** stack PyQt6 + Open CASCADE + VTK/PyVista chỉ là hướng ban đầu; tính khả thi chỉ được khẳng định sau technical spike (SPK-001). Thời lượng và nhân lực là TBD vì chưa có dữ liệu.

**Phát hiện chính khi rà soát nhất quán** (chi tiết ở mục 26):

1. Roadmap để DWG (M09.5) và Harness Geometry 3D (M14) xuất hiện trước STEP/GLB (M23.2): cần một spike sớm về OCC/VTK cho 3D, nếu không rủi ro tích hợp Qt/OCC/VTK chỉ lộ ở M14.
2. Library Manager (thư viện linh kiện/symbol) thuộc Shared Core nhưng không có phase riêng trong M00–M25: đề xuất gắn vào M03/M07 làm work package (không đổi roadmap).
3. Harness Drawing 2D (M15) cần Drawing Engine hoàn chỉnh từ M06–M08; DXF Export (M09.2) chỉ kiểm được trên bản vẽ đơn giản trước khi có symbol harness. Cần kiểm thử lại DXF ở M15 và M22.
4. Machine-specific export (M19) đặt sau M18: định dạng máy đích là OPEN và có thể thay đổi cấu trúc Manufacturing Data Model (M16) nếu phát hiện muộn → cần khảo sát máy đích sớm (OD-006).

## 3. Product Vision

MS EES không chỉ là công cụ vẽ sơ đồ điện: đây là nền tảng Engineering CAD trong đó dữ liệu kỹ thuật có cấu trúc là trung tâm và bản vẽ chỉ là một dạng biểu diễn của dữ liệu đó.

| # | Năng lực mục tiêu | Ý nghĩa kiểm chứng được |
| --- | --- | --- |
| V1 | Quản lý dữ liệu kỹ thuật có cấu trúc | Mọi connection truy xuất được endpoint cụ thể trong database |
| V2 | Thiết kế logical và physical architecture | Hai lớp mô hình tách bạch, thay đổi layout không đổi connectivity |
| V3 | Vẽ và chỉnh sửa 2D | Canvas, layer, symbol, dimension, undo/redo |
| V4 | Thiết kế hình học 3D | Harness route, cabinet layout có kích thước và quan hệ không gian |
| V5 | Kiểm tra nhất quán | Validation Engine chạy rule trước export và release |
| V6 | Sinh tài liệu và dữ liệu sản xuất | Cut list, BOM, terminal plan… sinh từ database, không từ pixel |
| V7 | Xuất file CAD mở được ở phần mềm ngoài | DXF/DWG/STEP/IGES/GLB kèm bằng chứng kiểm thử mở file |
| V8 | Xuất từng bản vẽ hoặc Project Package | Package có manifest, checksum, validation status |
| V9 | Revision, traceability, trạng thái xác minh | Mỗi export truy vết được về project revision |

Hai domain là **độc lập về nghiệp vụ nhưng dùng chung nền tảng**: Shared Core không chứa logic riêng của Automotive hay Industrial; các domain module phụ thuộc vào core, không phụ thuộc lẫn nhau.

## 4. Scope and Boundaries

### 4.1 In Scope (CONFIRMED theo Master Prompt)

| Domain | Hạng mục trong phạm vi |
| --- | --- |
| Shared | Project/Database engine, Device/Connector/Terminal/Pin model, Connectivity Graph, Wire/Cable engine, Drawing Engine 2D, Geometry Engine 3D, Validation, BOM/Revision, Import/Export, CAD Export Engine, Reporting, Library Manager |
| Automotive (full scope) | E/E architecture, ECU, LV/HV power, fuse/relay, CAN/LIN/Automotive Ethernet topology, schematic/wiring diagram, harness topology + geometry 2D/3D, harness manufacturing data (cut/strip/crimp), BOM, assembly instruction, inspection |
| Industrial (full scope) | Schematic power/control, PLC/IO, terminal engineering, protection, cabinet 2D + 3D, device placement/clearance/collision, cabinet manufacturing (drilling, rail/duct cut, label, BOM, assembly) |
| CAD/Export | Export từng bản vẽ + Full Project Package; DXF, DWG, STEP, IGES, GLB, SVG, PDF, PNG, XLSX, CSV, JSON, YAML |
| Import | XLSX, CSV, JSON, YAML; DXF trong phạm vi xác định và mapping được |

### 4.2 Out of Scope (giai đoạn đầu)

- Kiến trúc microservices, server/cloud, đồng thời nhiều người dùng theo thời gian thực.
- Mô phỏng điện (SPICE, EMC, thermal, signal integrity) và tính toán tải đầy đủ theo chuẩn.
- Thiết kế PCB, CAD cơ khí tổng quát, FEM.
- Tích hợp PLM/ERP/MES.
- Xuất theo định dạng native của một máy cắt/crimp hoặc CNC cụ thể (chỉ xác định sau khi có thông tin máy, xem M19).
- Chứng nhận tuân thủ tiêu chuẩn OEM/IEC (phần mềm hỗ trợ kiểm tra rule, không thay thế chứng nhận).

### 4.3 Future Extension (PROPOSAL, không cam kết)

- Mở rộng adapter CAD (Revit/Inventor/SolidWorks native), IFC, KiCad/Altium exchange.
- Cộng tác nhiều người dùng qua file/Git hoặc server; hệ thống plugin ngoài.
- Thư viện linh kiện thương mại đồng bộ từ nhà cung cấp.
- Mô phỏng harness (khối lượng, điện áp rơi), kiểm tra xung đột lắp ráp 3D nâng cao.

### 4.4 Assumptions

| ID | Giả định | Cách xác nhận |
| --- | --- | --- |
| AS-01 | Nền tảng mục tiêu là Windows desktop (64-bit) | Xác nhận với stakeholder, OD-010 |
| AS-02 | Người dùng làm việc offline, project lưu cục bộ | Khảo sát nhu cầu |
| AS-03 | Đội phát triển nhỏ (kích thước TBD), có thể dùng AI coding agent theo từng phase | Xác nhận nhân lực, OD-011 |
| AS-04 | Stakeholder có thể cung cấp mẫu dữ liệu thật (ECU list, harness, tủ điện) để làm test fixture | Thu thập ở M00/M02 |
| AS-05 | Có quyền truy cập ít nhất một phiên bản AutoCAD để kiểm thử (chưa giả định đã có) | OD-001 |

### 4.5 Constraints

- Baseline mục 5 là bắt buộc: Modular Monolith, Single Source of Truth, Python 3.12 + PyQt6, SQLite + SQLAlchemy, QGraphicsView 2D, Open CASCADE 3D, VTK/PyVista.
- Không đổi DXF/DWG/PDF thành database chính; không sinh dữ liệu sản xuất từ pixel hoặc ảnh chụp màn hình.
- Không được ghi DWG bằng cách đổi đuôi DXF; không tuyên bố STEP/IGES là định dạng native của AutoCAD.
- Không tự suy đoán pin, endpoint, wire gauge hoặc connector mapping khi dữ liệu thiếu.
- Qt Designer: không sửa tay file UI được generate.

### 4.6 Các phần chưa xác định (OPEN)

| ID | Hạng mục chưa xác định | Cách xác minh |
| --- | --- | --- |
| OD-001 | Phiên bản AutoCAD mục tiêu và phiên bản DXF/DWG | Khảo sát môi trường CAD của người dùng |
| OD-002 | Phần mềm CAD 3D dùng để kiểm thử STEP/IGES | Chọn ở giai đoạn technical validation |
| OD-003 | SDK/giải pháp DWG (license, chi phí, phân phối) | Spike M09.5 |
| OD-004 | Tiêu chuẩn OEM cụ thể (ký hiệu, quy tắc đặt tên, ECU/harness) | Thu thập tài liệu OEM mục tiêu |
| OD-005 | Thư viện linh kiện thương mại và nguồn dữ liệu đã xác minh | Xác định nhà cung cấp/nguồn |
| OD-006 | Máy cắt/crimp/CNC đích và định dạng máy | Khảo sát máy tại xưởng sản xuất |

## 5. Baseline Decisions

Bảng dưới là baseline CONFIRMED lấy nguyên từ Master Prompt. Mọi thay đổi phải qua Change Request (mục 24) và ADR; rủi ro kỹ thuật của từng quyết định được ghi trong Risk Register (mục 23), không thay đổi âm thầm.

| ID | Hạng mục | Quyết định (CONFIRMED) | Rủi ro/điểm cần xác minh | Rủi ro liên kết |
| --- | --- | --- | --- | --- |
| BD-01 | Product | MS Electrical Engineering Studio (MS EES) | – | – |
| BD-02 | Engineering Priority | Automotive first, Industrial second | Schema phải phục vụ cả hai ngay từ M03 | RSK-001 |
| BD-03 | Automotive Harness | Full scope | Khối lượng lớn: M10–M18 | RSK-011, RSK-012 |
| BD-04 | Industrial Cabinet | Full scope: Schematic + Panel Layout + Manufacturing | Bắt đầu muộn (M20+), cần giữ ngân sách cho 3D | RSK-015 |
| BD-05 | CAD Scope | 2D CAD và 3D CAD | Hai engine khác bản chất | RSK-007 |
| BD-06 | CAD Compatibility | AutoCAD-first | Chưa biết phiên bản AutoCAD đích | RSK-005, OD-001 |
| BD-07 | Export Mode | Individual drawing export + Full Project Package | Cần manifest + validation đầy đủ | RSK-004 |
| BD-08 | Architecture | Modular Monolith | Cần quản lý ranh giới module chặt | RSK-014 |
| BD-09 | Engineering Data | Single Source of Truth | Mọi export/drawing phải sinh từ DB | RSK-002, RSK-003 |
| BD-10 | Desktop UI | Python + PyQt6 | Hiệu năng canvas với project lớn | RSK-008 |
| BD-11 | 2D CAD direction | QGraphicsScene / QGraphicsView | Hiệu năng khi hàng chục nghìn item | RSK-008 |
| BD-12 | 3D CAD direction | Open CASCADE | Binding Python/Windows chưa kiểm chứng | RSK-007 |
| BD-13 | 3D visualization | VTK / PyVista | Tích hợp Qt event loop chưa kiểm chứng | RSK-007 |
| BD-14 | Initial database | SQLite + SQLAlchemy | Giới hạn đồng thời và dung lượng lớn | RSK-008 |
| BD-15 | Project state | Planning only; chưa triển khai | – | – |

Các quyết định BD-02 đến BD-14 được phản ánh thành các ADR có trạng thái ACCEPTED ở mục 11.

## 6. Software Specification

Đặc tả gồm 10 nhóm yêu cầu với ID ổn định. Mỗi yêu cầu có: ID, mô tả hành vi, ưu tiên (MUST/SHOULD/COULD), domain, phụ thuộc, phương pháp xác minh và tiêu chí nghiệm thu. Toàn bộ yêu cầu hiện ở trạng thái NOT\_IMPLEMENTED / NOT\_VERIFIED.

| Nhóm | Tiền tố ID | Vị trí trong tài liệu |
| --- | --- | --- |
| Functional | REQ-FR | Mục 7 |
| Engineering | REQ-ENG | Mục 7 |
| Import | REQ-IMP | Mục 7 |
| Manufacturing | REQ-MFG | Mục 7 |
| Revision and Traceability | REQ-REV | Mục 7 |
| UI/UX | REQ-UI | Mục 7 |
| Non-functional | REQ-NFR | Mục 8 |
| Security and Data Integrity | REQ-SEC | Mục 8 |
| CAD | REQ-CAD | Mục 9 |
| Export | REQ-EXP | Mục 9 |

**Quy ước:** Verification: T = Test tự động, I = Inspection/review, D = Demonstration, A = Analysis. Các ngưỡng số (fps, thời gian, số entity) là **PROPOSAL** và chỉ trở thành tiêu chí nghiệm thu sau khi có dữ liệu từ technical spike và xác nhận của Product Owner. Domain: SH = Shared, AU = Automotive, IN = Industrial.

## 7. Functional Requirements

### 7.1 Functional (REQ-FR)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-FR-001 | Tạo, mở, lưu, đóng project trong một file project đơn | MUST | SH | – | T | Tạo project, lưu, mở lại: nội dung bảng dữ liệu giống hệt (so checksum dump) |
| REQ-FR-002 | Quản lý Device/Component với connector, terminal, pin theo cây phân cấp | MUST | SH | FR-001 | T | Tạo device có ≥1 connector, ≥1 pin; xóa device xóa cả connector/pin con; không để pin mồ côi |
| REQ-FR-003 | Connection luôn tham chiếu hai endpoint cụ thể (connector/terminal/pin) | MUST | SH | FR-002 | T | Tạo connection với endpoint rỗng hoặc chỉ tên thiết bị bị từ chối kèm thông báo lỗi |
| REQ-FR-004 | Quản lý Wire/Cable với thuộc tính (gauge, màu, loại, chiều dài, tiêu chuẩn) | MUST | SH | FR-003 | T | Wire thiếu thuộc tính bắt buộc không qua được validation; không tự điền giá trị suy đoán |
| REQ-FR-005 | Splice là node kỹ thuật riêng có tập endpoint vào/ra | MUST | AU | FR-003 | T | Splice nối ≥2 wire; Connectivity Graph truy vết xuyên splice |
| REQ-FR-006 | Fuse/relay mô hình hóa terminal vào/ra riêng và thuộc tính bảo vệ | MUST | AU | FR-002 | T | Fuse có terminal in/out; rule cảnh báo wire dưới ngưỡng bảo vệ khi dữ liệu đủ |
| REQ-FR-007 | Quản lý ECU, connector ECU và pin assignment | MUST | AU | FR-002 | T | Gán một tín hiệu vào pin ECU; pin đã gán bị cảnh báo xung đột khi gán lần hai |
| REQ-FR-008 | Mô hình topology CAN, LIN, Automotive Ethernet (node, bus, gateway) | SHOULD | AU | FR-007 | T/I | Tạo bus CAN với ≥3 node; rule kiểm tra node thiếu terminator khi có cấu hình |
| REQ-FR-009 | Harness topology: branch, splice, connector, clip, fixing point | MUST | AU | FR-005 | T | Mọi wire gán vào ≥1 đường branch hợp lệ; wire không có route bị báo |
| REQ-FR-010 | Route 3D của harness và tính chiều dài wire theo route | MUST | AU | FR-009, ENG-004 | T/A | Chiều dài tính ra khớp bộ dữ liệu mẫu có đáp án trong sai số TBD (đề xuất ±1%) |
| REQ-FR-011 | PLC/IO list, field device, terminal plan | MUST | IN | FR-003 | T | Mỗi kênh IO gán một field device và một terminal; kênh trùng bị báo |
| REQ-FR-012 | Cabinet: enclosure, backplate, DIN rail, duct, đặt thiết bị; kiểm tra clearance/collision | MUST | IN | ENG-004 | T | Hai thiết bị chồng lấn hoặc dưới clearance cấu hình bị báo lỗi trên bộ mẫu |
| REQ-FR-013 | Soạn thảo 2D: tạo/chọn/di chuyển/xóa entity, snap, undo/redo | MUST | SH | FR-001 | T/D | Undo/redo ≥100 bước phục hồi đúng trạng thái; không làm hỏng connectivity |
| REQ-FR-014 | Quản lý layer, symbol, text style, annotation | MUST | SH | FR-013 | T | Gán entity vào layer, ẩn/khóa layer; symbol thay đổi cập nhật mọi instance |
| REQ-FR-015 | Cập nhật bản vẽ từ engineering model qua quy trình có kiểm soát | MUST | SH | FR-013, ENG-002 | T | Đổi connectivity sinh danh sách thay đổi chờ duyệt; layout không đổi connectivity |
| REQ-FR-016 | Validation Engine chạy rule và hiển thị kết quả có mức ERROR/WARNING/INFO | MUST | SH | FR-003 | T | Rule ví dụ cho kết quả đúng trên fixture đúng và sai; mỗi lỗi chỉ tới đối tượng gây lỗi |
| REQ-FR-017 | Sinh BOM từ database, gom nhóm theo part number | MUST | SH | FR-002 | T | BOM khớp số lượng thiết bị/connector trong DB trên fixture |
| REQ-FR-018 | Library Manager: thiết bị, connector, symbol, có trạng thái xác minh | SHOULD | SH | FR-002 | T/I | Mục thư viện chưa xác minh được gắn nhãn UNVERIFIED và hiện cảnh báo khi dùng |
| REQ-FR-019 | Báo cáo (PDF/XLSX) từ dữ liệu engineering | MUST | SH | FR-017 | T | Báo cáo sinh ra khớp DB, ghi project revision |

### 7.2 Engineering (REQ-ENG)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-ENG-001 | Tách Engineering/Drawing/Geometry/Export Model thành các lớp dữ liệu riêng | MUST | SH | – | I/T | Kiểm tra schema: không bảng drawing nào chứa khóa duy nhất của connectivity |
| REQ-ENG-002 | Thay đổi layout không đổi connectivity | MUST | SH | ENG-001 | T | Di chuyển/xóa symbol không thay đổi tập connection trong DB (test so sánh graph) |
| REQ-ENG-003 | Connectivity Graph truy vấn được đường đi, net, endpoint cô lập | MUST | SH | FR-003 | T | Trên fixture, truy vấn net trả đúng tập endpoint; endpoint cô lập được liệt kê |
| REQ-ENG-004 | Đơn vị và hệ tọa độ thống nhất, lưu đơn vị gốc rõ ràng | MUST | SH | – | T | Chuyển đổi mm/inch có sai số < 1e-9 trên mẫu; mọi giá trị có đơn vị khai báo |
| REQ-ENG-005 | Thiếu dữ liệu kỹ thuật thì ghi UNKNOWN, không suy đoán | MUST | SH | – | T/I | Import thiếu pin/gauge tạo mục UNKNOWN trong báo cáo, không tự điền |
| REQ-ENG-006 | Schema dùng chung đủ biểu diễn cả ca Automotive và Industrial | MUST | SH | – | A/T | Hai bộ fixture (xe, tủ) nạp vào cùng schema không cần ngoại lệ riêng |
| REQ-ENG-007 | Rule engineering tùy biến theo domain/profile | SHOULD | SH | FR-016 | T | Bật/tắt rule theo profile; kết quả validation ghi profile đã dùng |
| REQ-ENG-008 | Hỗ trợ LV và HV là thuộc tính mạng điện với rule khác nhau | SHOULD | AU | FR-006 | T | Net gắn nhãn HV áp dụng rule khoảng cách/bảo vệ riêng khi dữ liệu đủ |

### 7.3 Import (REQ-IMP)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-IMP-001 | Nhận diện định dạng XLSX/CSV/JSON/YAML và cho mapping trường | MUST | SH | FR-001 | T | File mẫu mỗi định dạng được nhận diện đúng; file lạ bị từ chối có thông báo |
| REQ-IMP-002 | Preview dữ liệu và kết quả mapping trước khi ghi | MUST | SH | IMP-001 | D/T | Không có thay đổi DB trước khi người dùng xác nhận |
| REQ-IMP-003 | Kiểm tra schema, tham chiếu và rule engineering trước khi ghi | MUST | SH | FR-016 | T | Fixture lỗi (pin trùng, endpoint không tồn tại) bị chặn đúng dòng, đúng lý do |
| REQ-IMP-004 | Import dạng transaction, rollback hoàn toàn khi lỗi | MUST | SH | IMP-003 | T | Gây lỗi giữa chừng: DB trở về trạng thái trước import (so checksum) |
| REQ-IMP-005 | Xử lý trùng/xung đột theo chính sách chọn trước (bỏ qua, ghi đè, hợp nhất, hỏi) | SHOULD | SH | IMP-003 | T | Mỗi chính sách cho kết quả xác định trên fixture trùng |
| REQ-IMP-006 | Import DXF trong phạm vi xác định và mapping được (layer/block đã khai báo) | COULD | SH | CAD-001 | T | Chỉ import entity thuộc mapping; phần còn lại báo là unsupported, không đoán |
| REQ-IMP-007 | Sinh Import Report (dòng thành công, bỏ qua, lỗi, UNKNOWN) | MUST | SH | IMP-004 | T | Báo cáo khớp số dòng nguồn: tổng = thành công + bỏ qua + lỗi |

### 7.4 Manufacturing (REQ-MFG)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-MFG-001 | Sinh wire cut list và wire processing list (strip, crimp) | MUST | AU | FR-010 | T | Số dây, chiều dài, đầu xử lý khớp DB trên fixture harness |
| REQ-MFG-002 | Sinh connector list, pin list, terminal/crimp list, splice list, protection list | MUST | AU | FR-009 | T | Mỗi danh sách khớp tổng số đối tượng trong DB |
| REQ-MFG-003 | Sinh harness BOM, assembly instruction và inspection report | MUST | AU | MFG-001 | T/I | Mỗi dòng BOM truy về part number; kiểm tra do chuyên gia sản xuất review |
| REQ-MFG-004 | Sinh terminal plan, wire list, cable list cho tủ điện | MUST | IN | FR-011 | T | Mỗi terminal xuất hiện đúng một lần; wire list khớp connection |
| REQ-MFG-005 | Sinh drilling plan, DIN rail cut list, duct cut list, label list | MUST | IN | FR-012 | T/I | Tọa độ khoan khớp vị trí thiết bị trong Geometry Model; kích thước cắt khớp |
| REQ-MFG-006 | Mọi manufacturing output mang trạng thái xác minh (NOT\_VERIFIED mặc định) | MUST | SH | REV-002 | I | Output chưa qua xác minh trên máy/quy trình đích không được gán PRODUCTION\_READY |

### 7.5 Revision and Traceability (REQ-REV)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-REV-001 | Project revision có ID, thời điểm, người tạo, ghi chú | MUST | SH | FR-001 | T | Tạo revision mới lưu snapshot truy xuất lại được |
| REQ-REV-002 | Mỗi export/báo cáo gắn project revision và checksum | MUST | SH | REV-001 | T | Manifest có revision và checksum khớp file thực tế |
| REQ-REV-003 | So sánh hai revision (thêm/xóa/sửa đối tượng) | SHOULD | SH | REV-001 | T | Diff liệt kê đúng thay đổi trên fixture hai revision |
| REQ-REV-004 | Truy vết từ requirement tới test case tới kết quả | MUST | SH | – | I | Requirement Traceability Matrix không còn MUST nào thiếu test case khi release |
| REQ-REV-005 | Lịch sử export theo revision, không xóa âm thầm | MUST | SH | REV-002 | T | Export Report liệt kê mọi lần chạy kèm trạng thái |

### 7.6 UI/UX (REQ-UI)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-UI-001 | Bố cục dạng engineering desktop: Ribbon, Project Explorer, Properties Inspector, workspace | MUST | SH | – | D | Demo mở, đóng, dock các panel; trạng thái bố cục được khôi phục khi mở lại |
| REQ-UI-002 | Workspace 2D và 3D trong cùng cửa sổ, chọn đối tượng đồng bộ với Properties | MUST | SH | CAD-002 | D/T | Chọn một device ở 2D hoặc 3D cập nhật Properties Inspector |
| REQ-UI-003 | Validation Panel cho phép nhảy tới đối tượng lỗi | MUST | SH | FR-016 | D | Nhấp một lỗi chọn và canh giữa đúng đối tượng |
| REQ-UI-004 | Export Center: chọn profile, xem trước danh sách file, chạy pre-export validation | MUST | SH | EXP-001 | D/T | Danh sách file xem trước khớp file thực tạo ra |
| REQ-UI-005 | Thao tác dài chạy nền, hiển thị tiến trình và hủy được | SHOULD | SH | – | D | Giao diện vẫn phản hồi khi export project fixture lớn |
| REQ-UI-006 | Giao diện theo chủ đề domain: tab Ribbon chỉ hiện chức năng liên quan domain đang dùng | SHOULD | SH | UI-001 | D | Chế độ Automotive ẩn công cụ Cabinet và ngược lại |

## 8. Non-functional Requirements

Các ngưỡng dưới đây là PROPOSAL; phải hiệu chỉnh sau SPK-001 và SPK-002 và được Product Owner chấp thuận trước khi dùng làm tiêu chí nghiệm thu.

### 8.1 Non-functional (REQ-NFR)

| ID | Mô tả | Ưu tiên | Verif. | Acceptance Criteria (đề xuất) |
| --- | --- | --- | --- | --- |
| REQ-NFR-001 | Hiệu năng canvas 2D | MUST | T | Pan/zoom ≥30 fps với project benchmark 20.000 entity trên máy tham chiếu TBD |
| REQ-NFR-002 | Hiệu năng 3D | SHOULD | T | Xoay/zoom mượt ≥30 fps với mô hình benchmark cabinet và harness TBD |
| REQ-NFR-003 | Thời gian mở project | SHOULD | T | Mở project benchmark ≤10 giây (kích thước benchmark TBD) |
| REQ-NFR-004 | Thời gian export | SHOULD | T | Export DXF của một bản vẽ benchmark ≤30 giây; ngưỡng cuối TBD |
| REQ-NFR-005 | Độ ổn định | MUST | T | Không crash và không mất dữ liệu trong 8 giờ test soak theo kịch bản chuẩn |
| REQ-NFR-006 | Khả năng kiểm thử | MUST | I | Mỗi module có test tự động chạy được trong CI không cần GUI (trừ pytest-qt) |
| REQ-NFR-007 | Tính module hóa | MUST | I/A | Kiểm tra phụ thuộc tự động: domain module không import lẫn nhau; UI không truy cập DB trực tiếp |
| REQ-NFR-008 | Khả năng triển khai | MUST | D | Bộ cài Windows chạy trên máy sạch không cần cài Python (giải pháp đóng gói TBD, SPK-006) |
| REQ-NFR-009 | Khả năng mở rộng adapter | SHOULD | I/T | Thêm adapter mới chỉ cần implement interface và đăng ký, không sửa Export Orchestrator |
| REQ-NFR-010 | Ghi log và chẩn đoán | SHOULD | I | Mọi lỗi export/import có log kèm ngữ cảnh, không chứa dữ liệu nhạy cảm ngoài project |
| REQ-NFR-011 | Quốc tế hóa dữ liệu | COULD | T | Unicode đầy đủ trong tên, chuỗi tiếng Việt xuất đúng sang file hỗ trợ (kiểm tra font DXF/PDF) |

### 8.2 Security and Data Integrity (REQ-SEC)

| ID | Mô tả | Ưu tiên | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- |
| REQ-SEC-001 | Toàn vẹn dữ liệu bằng transaction và ràng buộc khóa ngoại | MUST | T | Bật foreign key; thao tác lỗi giữa chừng không để dữ liệu nửa vời |
| REQ-SEC-002 | Backup tự động trước migration và trước import lớn | MUST | T | Có bản sao khôi phục được sau mỗi migration trên fixture |
| REQ-SEC-003 | Phát hiện file project hỏng và khôi phục từ backup | MUST | T | Cố ý làm hỏng file: ứng dụng báo lỗi, đề nghị khôi phục |
| REQ-SEC-004 | Checksum cho file export và manifest | MUST | T | Sửa một byte file package làm kiểm tra checksum thất bại |
| REQ-SEC-005 | Không thực thi mã từ file nhập (macro, script) | MUST | I/T | Import file chứa nội dung dạng lệnh chỉ xử lý như dữ liệu |
| REQ-SEC-006 | Chống path traversal khi giải nén/ghi package | MUST | T | Tên file độc hại không ghi ra ngoài thư mục export |
| REQ-SEC-007 | Giấy phép SDK bên thứ ba được ghi nhận và kiểm tra trước khi phân phối | MUST | I | Danh mục license (OCC, VTK, PyQt6, SDK DWG) hoàn tất trước release |

## 9. CAD & Export Specification

CAD Export là một phần của kiến trúc nền tảng (subsystem CAD & Engineering Data Exchange Engine), không phải tính năng cuối dự án. Mọi export sinh từ Engineering Database; DXF/DWG/PDF không bao giờ là nguồn dữ liệu gốc.

### 9.1 Định dạng và ưu tiên (CONFIRMED)

| Nhóm | Định dạng | Mục đích | Ưu tiên | Phase đầu tiên | Ứng dụng đích để kiểm chứng |
| --- | --- | --- | --- | --- | --- |
| 2D CAD | DXF | Bản vẽ 2D chỉnh sửa được | P0 | M09.2 | AutoCAD phiên bản mục tiêu (OD-001) |
| 2D CAD | DWG | Tương thích hệ sinh thái AutoCAD | P1 | M09.5 (spike), M19 | AutoCAD phiên bản mục tiêu |
| 3D CAD | STEP | Trao đổi hình học 3D | P1 | M23.2 (spike sớm SPK-001) | Phần mềm CAD 3D chọn ở technical validation (OD-002) |
| 3D CAD | IGES | Trao đổi 3D bổ sung | P2 | M23.2 | Như STEP |
| 3D Visualization | GLB | Hiển thị mô hình 3D | P1 | M23.2 | Trình xem GLB, chọn sau |
| Documentation | PDF | Phát hành, in bản vẽ | P0 | M09.3 | Trình đọc PDF |
| Documentation | SVG | Bản vẽ vector | P0 | M09.3 | Trình duyệt, trình xem vector |
| Documentation | PNG | Preview/ảnh | P1 | M09.3 | Trình xem ảnh |
| Engineering Data | XLSX, CSV, JSON | Danh sách kỹ thuật, trao đổi dữ liệu | P0 | M09.1 | Excel, parser kiểm thử |
| Engineering Data | YAML | Cấu hình, trao đổi dữ liệu | P1 | M09.1 | Parser kiểm thử |

### 9.2 Nguyên tắc AutoCAD-first (CONFIRMED)

- DXF là định dạng 2D được triển khai và kiểm chứng đầu tiên.
- DWG cần adapter/SDK hoặc giải pháp chuyển đổi được đánh giá riêng (license, chi phí, phân phối). Không đổi đuôi DXF thành DWG rồi tuyên bố hỗ trợ DWG.
- Phiên bản DXF/DWG mục tiêu chỉ chọn sau khảo sát môi trường CAD (OD-001, OD-008).
- STEP/IGES là định dạng trao đổi hình học, không phải định dạng native của AutoCAD; phần mềm CAD 3D kiểm thử chọn ở technical validation.
- Mỗi bản DXF phải được kiểm tra: layer, linetype, lineweight, text style, dimension, block, attribute, unit, scale, hệ tọa độ, font, và mở được bằng phiên bản AutoCAD mục tiêu.

### 9.3 Năm mức xác minh file export (không được đánh đồng)

| Mức | Ý nghĩa | Bằng chứng tối thiểu | Trạng thái cao nhất đạt được ở mức này |
| --- | --- | --- | --- |
| L1 Created | File được tạo thành công, không lỗi | Log export, file tồn tại, kích thước > 0 | NOT\_VERIFIED |
| L2 Structurally valid | Hợp lệ về cấu trúc theo đặc tả định dạng | Kết quả validator/parser độc lập (ví dụ đọc lại bằng thư viện khác) | PASSED (cấu trúc) |
| L3 Opens in target | Mở được bằng phần mềm đích đã xác định, không báo lỗi/audit | Biên bản test có phiên bản phần mềm và ảnh chụp/log | PASSED (tương thích) |
| L4 Content preserved | Layer, scale, text, block, attribute, hình học được bảo toàn đúng mapping | Checklist so khớp với database, người review ký | PASSED (nội dung) |
| L5 Production verified | Dữ liệu dùng được trong quy trình/máy sản xuất đích | Xác nhận từ xưởng/máy đích, mẫu sản xuất thử | PRODUCTION\_READY |

### 9.4 CAD Requirements (REQ-CAD)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-CAD-001 | Xuất bản vẽ 2D sang DXF với layer, linetype, lineweight, text style, block có attribute, đơn vị | MUST | SH | FR-014, EXP-001 | T | DXF đạt L2, mở được ở AutoCAD mục tiêu (L3), layer/linetype/lineweight khớp bảng mapping (L4) |
| REQ-CAD-002 | Drawing Model định nghĩa hệ tọa độ, đơn vị, tỉ lệ, model space/paper space | MUST | SH | ENG-004 | T | Hình chuẩn 100x100 mm xuất ra đo được 100x100 mm trong AutoCAD |
| REQ-CAD-003 | Symbol/Block Mapping: mỗi symbol ánh xạ block DXF kèm attribute definition | MUST | SH | FR-014 | T | Mỗi block xuất đủ attribute theo mapping; thiếu mapping bị báo, không bỏ qua im lặng |
| REQ-CAD-004 | Layer Mapping cấu hình theo Export Profile | MUST | SH | EXP-001 | T | Đổi profile đổi tên/màu layer đúng mapping, geometry không đổi |
| REQ-CAD-005 | Text, dimension, font xuất đúng và có font fallback được báo cáo | MUST | SH | CAD-001 | T/I | Chuỗi tiếng Việt có dấu hiển thị đúng ở AutoCAD mục tiêu hoặc báo cảnh báo font |
| REQ-CAD-006 | Entity engineering trong DXF mang ID truy vết (attribute/XDATA) về database | SHOULD | SH | CAD-003 | T | Chọn entity trong DXF đọc lại được engineering ID (PROPOSAL, kiểm chứng ở M09.2) |
| REQ-CAD-007 | Xuất DWG qua adapter đã được đánh giá, không đổi đuôi file | SHOULD | SH | SPK-004 | T | DWG mở được ở AutoCAD mục tiêu; kiểm tra header phiên bản khớp; ghi rõ SDK và license |
| REQ-CAD-008 | Xuất STEP từ Geometry Model (solid, assembly, đơn vị) | SHOULD | SH | FR-010, FR-012 | T | STEP đọc lại bằng OCC (L2) và import được ở CAD 3D đích (L3) với kích thước đúng sai số TBD |
| REQ-CAD-009 | Xuất IGES từ Geometry Model | COULD | SH | CAD-008 | T | Như STEP; ghi rõ entity không hỗ trợ |
| REQ-CAD-010 | Xuất GLB phục vụ hiển thị | SHOULD | SH | CAD-008 | T/D | GLB hiển thị đúng hình dạng/màu trong trình xem đích |
| REQ-CAD-011 | Entity không hỗ trợ ở định dạng đích được liệt kê trong Export Report | MUST | SH | EXP-006 | T | Chủ động đưa entity không hỗ trợ vào fixture: báo cáo liệt kê đủ, không bị bỏ qua im lặng |

### 9.5 Export Requirements (REQ-EXP)

| ID | Mô tả hành vi | Ưu tiên | Domain | Phụ thuộc | Verif. | Acceptance Criteria |
| --- | --- | --- | --- | --- | --- | --- |
| REQ-EXP-001 | Export Profile có phiên bản, quy định định dạng, mapping, rule validation | MUST | SH | – | T | Profile lưu, nạp, nhân bản; profile version ghi vào manifest |
| REQ-EXP-002 | Pre-export Validation; lỗi ERROR chặn export | MUST | SH | FR-016 | T | Fixture có ERROR không sinh file; WARNING cho phép export kèm cảnh báo trong báo cáo |
| REQ-EXP-003 | Xuất một bản vẽ đang mở | MUST | SH | EXP-001 | D/T | File sinh ra đúng bản vẽ, ghi revision |
| REQ-EXP-004 | Xuất nhiều bản vẽ được chọn và toàn bộ bản vẽ của một domain | MUST | SH | EXP-003 | T | Số file bằng số bản vẽ chọn; một file lỗi không làm mất file khác, lỗi báo theo từng file |
| REQ-EXP-005 | Xuất Full Project Package theo cấu trúc package và manifest | MUST | SH | EXP-004 | T | Manifest đủ trường (mục 9.6); checksum từng file khớp; cấu trúc thư mục theo domain |
| REQ-EXP-006 | Xem trước danh sách file, chạy validation, xem kết quả/lỗi theo từng file | MUST | SH | UI-004 | D | Danh sách xem trước trùng danh sách sinh ra |
| REQ-EXP-007 | Lịch sử export theo revision | MUST | SH | REV-005 | T | Mỗi lần export có bản ghi: profile, revision, kết quả, checksum |
| REQ-EXP-008 | Export không thay đổi dữ liệu engineering | MUST | SH | – | T | Checksum database trước và sau export bằng nhau (trừ bảng lịch sử export) |
| REQ-EXP-009 | Export tất định: cùng revision và profile cho cùng nội dung (trừ timestamp) | SHOULD | SH | EXP-005 | T | Hai lần export liên tiếp cho checksum nội dung giống nhau, sau khi chuẩn hóa timestamp |
| REQ-EXP-010 | Package Builder chỉ tạo thư mục phù hợp domain và nội dung thực tế | MUST | SH | EXP-005 | T | Project chỉ có Automotive không tạo thư mục Cabinet rỗng bắt buộc |

### 9.6 Manifest và cấu trúc Package

Manifest (`manifest.json`) ghi tối thiểu: Project ID và Project Name; Project Revision; Export timestamp; MS EES version; Export Profile và profile version; danh sách file với format và file version; Validation status; checksum từng file; cảnh báo và hạng mục chưa xác minh.

Cấu trúc package đề xuất (CONFIRMED theo Master Prompt, thư mục tạo theo nội dung thực tế):

```text
MS_EES_Project_Export/
├── manifest.json
├── CAD/
│   ├── 2D/ (DXF, DWG, SVG, PDF)
│   └── 3D/ (STEP, IGES, GLB)
├── Engineering_Data/ (Devices, Connectors, Pins, Wires, Terminals, Connections)
├── Manufacturing/ (BOM, Cut_List, Wire_List, Terminal_List, Assembly_Instructions)
├── Reports/ (Validation_Report.pdf, Export_Report.pdf)
└── Revision/ (Revision_Information.json)
```

### 9.7 CAD Export Plan chi tiết theo adapter

Mọi adapter tuân thủ hợp đồng chung dưới đây. Trạng thái hiện tại của **tất cả adapter là NOT\_IMPLEMENTED**; các ô “Supported entities” và “Mapping rules” là PROPOSAL, chỉ trở thành baseline sau khi spike tương ứng hoàn tất.

| Thành phần hợp đồng | Nội dung |
| --- | --- |
| Interface | `supports(profile)`, `validate_input(export_model)`, `export(export_model, target_path, options) → ExportResult`, `describe()` trả về định dạng, phiên bản adapter, entity hỗ trợ (mức khái niệm, không phải code) |
| Input contract | Nhận Export Model đã được Pre-export Validation, đơn vị và hệ tọa độ đã chuẩn hóa; adapter không đọc trực tiếp Engineering Database |
| Mapping rules | Khai báo dạng dữ liệu theo profile (symbol→block, layer→layer, kiểu→kiểu), không hard-code trong adapter |
| Validation | Kiểm tra cấu trúc file sau khi ghi (L2) + các kiểm tra riêng của định dạng |
| Error handling | Mỗi lỗi có mã, mức ERROR/WARNING, đối tượng gây lỗi; entity không hỗ trợ → WARNING liệt kê, không bỏ âm thầm; lỗi một file không dừng cả batch |
| Versioning | Adapter có phiên bản ngữ nghĩa; phiên bản adapter và thư viện nền ghi vào manifest |
| Test strategy | Unit test mapping; fixture golden file; kiểm tra cấu trúc bằng công cụ độc lập; mở bằng phần mềm đích thủ công có biên bản (mức L3/L4) |

#### 9.7.1 DXF Adapter (P0)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Drawing Model (sheet, layer, symbol instance, text, dimension, geometry 2D) kèm Engineering ID |
| Output format | DXF, phiên bản đích OPEN (OD-008), thư viện dự kiến ezdxf |
| Supported entities (PROPOSAL) | LINE, LWPOLYLINE, CIRCLE, ARC, TEXT/MTEXT, INSERT + ATTRIB, DIMENSION cơ bản, layer, linetype, lineweight, text style |
| Mapping rules | Symbol→BLOCK + ATTDEF; layer map theo profile; đơn vị mm (đặt INSUNITS); engineering ID → attribute/XDATA |
| Unsupported entities | 3D solid trong DXF, xref, proxy object, custom object; SPLINE/HATCH: TBD sau SPK-003 |
| Validation | Audit của ezdxf, handle duy nhất, tham chiếu layer/block/style tồn tại, đếm entity khớp Drawing Model |
| External target | AutoCAD phiên bản mục tiêu (OD-001), chưa giả định đã có |
| Test fixtures | FX-DXF-01 đủ loại entity; FX-DXF-02 tiếng Việt; FX-DXF-03 block có attribute; FX-DXF-04 20.000 entity; FX-DXF-05 nhiều sheet |
| Acceptance criteria | 5/5 fixture đạt L2; FX-01..03 đạt L3 và L4 trên AutoCAD mục tiêu với biên bản; sai lệch kích thước theo REQ-CAD-002 |
| Status | NOT\_IMPLEMENTED |

#### 9.7.2 DWG Adapter (P1, chiến lược OPEN)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Drawing Model qua Export Model; cách đi (ghi trực tiếp qua SDK hoặc chuyển DXF→DWG) quyết định ở ADR-010 sau SPK-004 |
| Output format | DWG, phiên bản đích OPEN (OD-008) |
| Supported entities | Tập con đã kiểm chứng của DXF Adapter; danh sách cuối cùng TBD |
| Mapping rules | Dùng chung mapping với DXF Adapter; không tạo rule riêng trừ khi SDK bắt buộc |
| Unsupported entities | TBD theo SDK được chọn |
| Validation | Mở lại bằng SDK/AutoCAD, so sánh đếm entity/layer/block với DXF cùng nguồn, kiểm tra header phiên bản |
| External target | AutoCAD phiên bản mục tiêu |
| Test fixtures | Dùng lại FX-DXF-01..05 |
| Acceptance criteria | Đạt L3 và L4 trên fixture; license/chi phí/phân phối đã phê duyệt trước khi tích hợp; không đổi đuôi file |
| Status | NOT\_IMPLEMENTED; chiến lược OPEN |

#### 9.7.3 STEP Adapter (P1)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Geometry Model 3D: solid, assembly, vị trí, tên, đơn vị |
| Output format | STEP (application protocol TBD: OD-009), qua Open CASCADE |
| Supported entities (PROPOSAL) | Solid, compound/assembly có tên, transform; màu TBD |
| Mapping rules | Envelope thiết bị→solid; rail, duct, backplate, enclosure→solid; harness→phân đoạn ống dọc route (cách biểu diễn TBD sau M14) |
| Unsupported entities | Ngữ nghĩa điện (net, pin), PMI, cơ cấu động học |
| Validation | Đọc lại bằng OCC, kiểm tra shape hợp lệ, so bounding box/thể tích với kỳ vọng |
| External target | CAD 3D được chọn ở technical validation (OD-002) |
| Test fixtures | FX-STEP-01 box; 02 DIN rail; 03 duct; 04 assembly tủ nhỏ; 05 ống harness theo route |
| Acceptance criteria | 5/5 đạt L2; ít nhất 01..04 đạt L3 và L4 (kích thước trong sai số TBD) trên CAD 3D đích |
| Status | NOT\_IMPLEMENTED |

#### 9.7.4 IGES Adapter (P2)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Geometry Model 3D (như STEP) |
| Output format | IGES qua Open CASCADE |
| Supported entities | Mặt/solid chuyển đổi được; danh sách cuối TBD |
| Mapping rules | Dùng chung với STEP Adapter |
| Unsupported entities | Assembly có cấu trúc phân cấp, thuộc tính (hạn chế định dạng, cần xác minh) |
| Validation | Đọc lại bằng OCC, so bounding box |
| External target | CAD 3D được chọn (OD-002) |
| Test fixtures | FX-IGES-01..03 (box, rail, duct) |
| Acceptance criteria | Đạt L2 và L3 trên 3 fixture; hạn chế được ghi trong Export Report |
| Status | NOT\_IMPLEMENTED |

#### 9.7.5 GLB Adapter (P1)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Geometry Model đã tessellate kèm màu/vật liệu cơ bản |
| Output format | GLB (glTF 2.0 nhị phân) |
| Supported entities | Mesh, node phân cấp có tên, màu cơ bản |
| Mapping rules | Assembly→node cha; đơn vị mét theo đặc tả glTF, ghi rõ chuyển đổi từ mm |
| Unsupported entities | Topology CAD (B-rep), dữ liệu tham số, ngữ nghĩa điện |
| Validation | glTF validator độc lập, kiểm tra đếm mesh/node |
| External target | Trình xem GLB (TBD) |
| Test fixtures | FX-GLB-01 box; 02 assembly nhỏ; 03 cabinet |
| Acceptance criteria | 3/3 qua validator (L2) và hiển thị đúng hình dạng/màu (L3, L4) |
| Status | NOT\_IMPLEMENTED |

#### 9.7.6 SVG Adapter (P0)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Drawing Model một sheet |
| Output format | SVG vector (svgwrite hoặc tương đương) |
| Supported entities | Đoạn thẳng, polyline, cung, vòng, text, nhóm theo layer |
| Mapping rules | Layer→nhóm `<g>`; lineweight→stroke-width theo thang profile; symbol→`<use>` hoặc nhóm |
| Unsupported entities | Attribute block có ngữ nghĩa CAD (chuyển thành text), dimension có tính năng |
| Validation | XML well-formed, đếm phần tử khớp, render thử |
| External target | Trình duyệt và trình xem vector |
| Test fixtures | Dùng chung FX-DXF-01, 02 |
| Acceptance criteria | Hiển thị đúng hình, kích thước tỉ lệ theo viewBox; tiếng Việt đúng |
| Status | NOT\_IMPLEMENTED |

#### 9.7.7 PDF Adapter (P0) và PNG (P1)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Drawing Model nhiều sheet + khung tên/title block; Reports |
| Output format | PDF (ReportLab); PNG chỉ dùng preview, không phải dữ liệu sản xuất |
| Supported entities | Vector line/arc/text, đa trang, khổ giấy, nhúng font |
| Mapping rules | Sheet size→khổ trang; lineweight→độ dày nét theo profile in |
| Unsupported entities | Layer CAD chỉnh sửa được (PDF layer: TBD) |
| Validation | Mở được, đúng số trang và khổ giấy, font được nhúng, kiểm tra bằng bộ đọc PDF độc lập |
| External target | Trình đọc PDF phổ biến; in thử ra giấy theo tỉ lệ |
| Test fixtures | FX-PDF-01 một sheet; 02 nhiều sheet; 03 báo cáo bảng dài |
| Acceptance criteria | In 1:1 đo được kích thước đúng; tiếng Việt đúng; bảng dài ngắt trang không mất dòng |
| Status | NOT\_IMPLEMENTED |

#### 9.7.8 XLSX/CSV Adapter (P0)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Engineering Model: Devices, Connectors, Pins, Wires, Terminals, Connections, BOM, cut list |
| Output format | XLSX (openpyxl), CSV UTF-8 (BOM/không BOM: OD-012) |
| Supported entities | Mỗi danh sách là một sheet/file, tiêu đề, đơn vị trong header, kiểu dữ liệu |
| Mapping rules | Cột theo profile; khóa ngoại xuất dưới dạng mã truy vết được |
| Unsupported entities | Macro, công thức (chỉ xuất giá trị), định dạng phức tạp |
| Validation | Đọc lại, so số dòng và checksum nội dung với database; không ô nào chứa công thức ngoài ý muốn |
| External target | Microsoft Excel (phiên bản TBD) và bảng tính tương thích |
| Test fixtures | FX-XLS-01 xe nhỏ; 02 tủ nhỏ; 03 ký tự đặc biệt và tiếng Việt |
| Acceptance criteria | Round-trip xuất→import (M09.1) tái tạo dữ liệu tương đương trên 3 fixture; Excel mở không cảnh báo |
| Status | NOT\_IMPLEMENTED |

#### 9.7.9 JSON/YAML Adapter (P0/P1)

| Hạng mục | Nội dung |
| --- | --- |
| Input model | Engineering Model, manifest, revision information |
| Output format | JSON (P0), YAML (P1), có `schema_version` |
| Supported entities | Toàn bộ thực thể engineering dạng có cấu trúc và tham chiếu bằng ID |
| Mapping rules | Khóa ổn định, thứ tự khóa xác định để export tất định |
| Unsupported entities | Dữ liệu nhị phân lớn (geometry mesh) |
| Validation | JSON Schema theo phiên bản; round-trip import tái tạo đúng |
| External target | Bộ parser kiểm thử độc lập |
| Test fixtures | FX-JSON-01 xe nhỏ; 02 tủ nhỏ; 03 manifest |
| Acceptance criteria | Schema validation 3/3; round-trip không mất trường |
| Status | NOT\_IMPLEMENTED |

## 10. Architecture Overview

Kiến trúc là **Modular Monolith** (CONFIRMED): một tiến trình desktop duy nhất, chia module theo ranh giới rõ ràng, giao tiếp qua contract khái niệm, dùng chung Engineering Database. Stack dưới đây là **hướng định hướng ban đầu, chưa được xác minh tích hợp thành công**.

### 10.1 Mô hình lớp

```text
+--------------------------------------------------------------------------+
| PRESENTATION  (PyQt6)  Ribbon | Explorer | Inspector | 2D | 3D | Panels  |
+--------------------------------------------------------------------------+
| APPLICATION SERVICES   Command/Undo | Use cases | Job runner | Events    |
+--------------------------------------------------------------------------+
| DOMAIN MODULES                                                           |
|  +----------------+  +--------------------+  +----------------------+    |
|  | Automotive     |  | Shared Core        |  | Industrial           |    |
|  | (ECU,Harness,..)|->| Device/Pin/Net/Wire|<-| (Schematic,Cabinet..)|    |
|  +----------------+  | Graph, Validation  |  +----------------------+    |
|                      | BOM/Revision, Lib  |                              |
|                      | Drawing, Geometry  |                              |
|                      +--------------------+                              |
+--------------------------------------------------------------------------+
| CAD & ENGINEERING DATA EXCHANGE ENGINE                                   |
|  Orchestrator | Profiles | Adapter Registry | Mapping | Package/Manifest   |
+--------------------------------------------------------------------------+
| PERSISTENCE  SQLAlchemy | SQLite | Alembic | Backup/Recovery             |
+--------------------------------------------------------------------------+
```

Quy tắc phụ thuộc (PROPOSAL, kiểm tra tự động theo REQ-NFR-007): Presentation chỉ gọi Application Services; Domain module Automotive và Industrial chỉ phụ thuộc Shared Core, không phụ thuộc lẫn nhau; Exchange Engine đọc dữ liệu qua Export Model, không chạm trực tiếp UI; Persistence chỉ được truy cập qua repository của module sở hữu dữ liệu.

### 10.2 Bốn mô hình dữ liệu (CONFIRMED)

| Mô hình | Chứa | Không chứa |
| --- | --- | --- |
| Engineering Model | Thiết bị, connector, terminal, pin, wire, connection, topology, harness, cabinet, manufacturing data | Tọa độ bản vẽ, layer, style |
| Drawing Model | Symbol instance, layer, text, dimension, annotation, layout, tọa độ bản vẽ | Quyết định connectivity |
| Geometry Model | Hình học 2D/3D, route, vị trí, kích thước, quan hệ không gian | Ngữ nghĩa điện |
| Export Model | Biểu diễn trung gian theo từng định dạng, sinh từ 3 mô hình trên, không lưu lâu dài | Dữ liệu gốc |

Thay đổi layout không được đổi connectivity; thay đổi connectivity phải phản ánh sang bản vẽ qua quy trình cập nhật có kiểm soát (REQ-FR-015).

### 10.3 Luồng export

1. Yêu cầu export (một bản vẽ, nhiều bản vẽ, domain, Project Package) kèm Export Profile.
2. Pre-export Validation trên Engineering/Drawing/Geometry Model; ERROR chặn.
3. Export Model Builder áp dụng Symbol/Block Mapping, Layer Mapping, Unit and Coordinate Conversion.
4. Export Orchestrator chọn adapter từ Format Adapter Registry và chạy từng file.
5. Kiểm tra cấu trúc sau ghi (L2) và ghi kết quả theo từng file.
6. Package Builder tạo cấu trúc thư mục, Manifest Generator ghi manifest và checksum.
7. Export Report và Export History gắn project revision.

### 10.4 Thành phần CAD & Engineering Data Exchange Engine

| Thành phần | Trách nhiệm |
| --- | --- |
| Export Orchestrator | Điều phối job export, xử lý lỗi từng file, huy job |
| Export Profile Manager | Lưu, phiên bản hóa profile (định dạng, mapping, rule) |
| Format Adapter Registry | Đăng ký, tra cứu adapter theo định dạng và phiên bản |
| DXF, DWG, STEP, IGES, GLB, SVG, PDF, XLSX/CSV, JSON/YAML Adapter | Biến Export Model thành file đích (xem 9.7) |
| Symbol/Block Mapping, Layer Mapping | Ánh xạ theo cấu hình dữ liệu |
| Unit and Coordinate Conversion | Chuẩn hóa đơn vị, hệ tọa độ, tỉ lệ |
| Pre-export Validation | Rule trước export |
| Export Report | Báo cáo theo file: mức L1–L5, cảnh báo, entity không hỗ trợ |
| Export History và Revision Traceability | Lưu lịch sử, liên kết revision |
| Package Builder và Manifest Generator | Tạo package và manifest, checksum |

### 10.5 Stack định hướng và trạng thái xác minh

| Layer | Công nghệ định hướng | Trạng thái | Xác minh bằng |
| --- | --- | --- | --- |
| Desktop UI | Python 3.12, PyQt6; Qt Designer, không sửa file UI generated | CONFIRMED (UI); phiên bản Python cho các thư viện 3D chưa kiểm chứng | SPK-001 |
| 2D canvas | QGraphicsScene/QGraphicsView | CONFIRMED | SPK-002 |
| 3D geometry | Open CASCADE; binding Python đánh giá | CONFIRMED (hướng), binding OPEN | SPK-001, SPK-005 |
| 3D visualization | VTK/PyVista | CONFIRMED (hướng) | SPK-001 |
| DXF | ezdxf | PROPOSAL | SPK-003 |
| DWG | SDK/adapter thương mại hoặc giải pháp tương thích đã kiểm chứng | OPEN | SPK-004 |
| SVG, PDF, Excel | svgwrite (hoặc tương đương), ReportLab, openpyxl | PROPOSAL | Test adapter mức L2 |
| Database | SQLite + SQLAlchemy; Alembic migration | CONFIRMED (DB); Alembic PROPOSAL | SPK-002, M02 |
| Validation | Pydantic + rule engineering | PROPOSAL | M02, M04 |
| Graph/Geometry analysis | NetworkX; Shapely; thư viện 3D phù hợp | PROPOSAL | M04, M22 |
| Testing | pytest, pytest-qt | PROPOSAL | M00 |
| Packaging | Giải pháp build Windows desktop đánh giá | OPEN | SPK-006 |

### 10.6 Technical Spikes

Không cam kết khả thi tuyệt đối trước khi có prototype kiểm chứng. Mỗi spike có báo cáo kết quả (PASSED/FAILED/điều chỉnh baseline qua Change Request).

| ID | Nội dung kiểm chứng | Câu hỏi cần trả lời | Thời điểm đề xuất | Phase phụ thuộc |
| --- | --- | --- | --- | --- |
| SPK-001 | PyQt6 + Open CASCADE + VTK/PyVista: Qt event loop, viewport 2D/3D chung, GPU rendering/hiệu năng, picking, camera, import/export hình học, vòng đời bộ nhớ | Các thư viện này có chạy ổn định cùng nhau trong một tiến trình trên Windows không? | Sau M00, trước M06 (đề xuất chạy sớm, xem 26) | M06, M14, M23 |
| SPK-002 | QGraphicsView với nhiều item; SQLite với project lớn | Ngưỡng hiệu năng thực tế (entity, fps, thời gian mở) là bao nhiêu? | Cuối M02 và đầu M06 | M06, M08 |
| SPK-003 | DXF bằng ezdxf mở đúng ở AutoCAD mục tiêu: layer, text, block, unit, font | Mapping đề xuất có bảo toàn nội dung không? | Đầu M09.2 | M09.2 |
| SPK-004 | DWG: khảo sát SDK/giải pháp, license, chi phí, phân phối, chất lượng | Chọn SDK/chiến lược nào, với điều kiện gì? | M09.5 | M09.5, M19 |
| SPK-005 | STEP/IGES round-trip qua OCC và CAD 3D ngoài | Thực thể nào đọc đúng, sai số bao nhiêu? | Trước M23.2, đề xuất trước M14 | M14, M23.2 |
| SPK-006 | Đóng gói Windows (build, cài đặt, phụ thuộc Qt/OCC/VTK, license) | Giải pháp build nào phù hợp và kích thước/thời gian khởi động bao nhiêu? | Sau SPK-001, trước M25; đề xuất một lần sớm ở M06 | M25 |
| SPK-007 | Tính chiều dài harness theo route 3D | Phương pháp tính và độ chính xác so với dữ liệu thực? | Đầu M14 | M14, M17 |

## 11. Architecture Decision Records

Trạng thái ADR: ACCEPTED chỉ dành cho quyết định đã chốt ở mục 5 hoặc được Master Prompt bắt buộc trực tiếp; PROPOSED cho đề xuất chờ phê duyệt; DEFERRED cho quyết định thiếu thông tin. ACCEPTED không có nghĩa là đã kiểm chứng kỹ thuật: phần Validation Plan vẫn phải thực hiện.

| ADR | Tiêu đề | Trạng thái |
| --- | --- | --- |
| ADR-001 | Modular Monolith | ACCEPTED |
| ADR-002 | Shared Engineering Core | ACCEPTED |
| ADR-003 | Engineering Database as Single Source of Truth | ACCEPTED |
| ADR-004 | Logical/Physical Model Separation | ACCEPTED |
| ADR-005 | Engineering/Drawing/Geometry Model Separation | ACCEPTED |
| ADR-006 | 2D CAD Engine: QGraphicsScene/QGraphicsView | ACCEPTED (cần SPK-002) |
| ADR-007 | 3D CAD Engine: Open CASCADE + VTK/PyVista | ACCEPTED (cần SPK-001) |
| ADR-008 | CAD Export Adapter Architecture | ACCEPTED |
| ADR-009 | AutoCAD-first Compatibility | ACCEPTED |
| ADR-010 | DWG Adapter Strategy | DEFERRED |
| ADR-011 | Full Project Package | ACCEPTED |
| ADR-012 | Import/Export Validation | PROPOSED |
| ADR-013 | Revision and Release Management | PROPOSED |
| ADR-014 | Plugin/Adapter Extension Strategy | PROPOSED |
| ADR-015 | Project File Format và Migration | PROPOSED |

### ADR-001 Modular Monolith — ACCEPTED

- **Context:** Ứng dụng desktop đơn người dùng, dữ liệu nhất quán xuyên domain, đội nhỏ.
- **Decision:** Một tiến trình, module hóa theo domain và contract khái niệm (CONFIRMED).
- **Alternatives:** Microservices (bị loại theo baseline); monolith không phân module.
- **Consequences:** Triển khai đơn giản, transaction xuyên module dễ; cần kỷ luật ranh giới.
- **Risks:** Ranh giới bị xói mòn theo thời gian (RSK-014).
- **Validation Plan:** Kiểm tra phụ thuộc import tự động trong CI từ M01 (REQ-NFR-007).

### ADR-002 Shared Engineering Core — ACCEPTED

- **Context:** Hai domain dùng chung khái niệm device, connector, pin, wire, graph, drawing, BOM.
- **Decision:** Shared Core chứa mọi thứ dùng chung; domain module chỉ thêm hành vi riêng, không phụ thuộc lẫn nhau (theo mục 2 của Master Prompt).
- **Alternatives:** Hai code base riêng; Industrial kế thừa Automotive.
- **Consequences:** Giảm trùng lặp; schema phải đủ tổng quát.
- **Risks:** Schema thiên về Automotive vì ưu tiên trước (RSK-001, RSK-015).
- **Validation Plan:** Áp dụng fixture xe và tủ lên cùng schema ở M03/M04 (REQ-ENG-006); review schema đầu M20.

### ADR-003 Engineering Database as Single Source of Truth — ACCEPTED

- **Context:** Bản vẽ, danh sách sản xuất và file CAD phải nhất quán.
- **Decision:** Database là nguồn gốc; DXF/DWG/PDF/ảnh chỉ là đầu ra (CONFIRMED).
- **Alternatives:** Dùng DXF làm mô hình chính; lưu cả hai đồng quyền.
- **Consequences:** Mọi export là dẫn xuất; import chỉ đi qua pipeline kiểm tra.
- **Risks:** Mapping mất thông tin khi export (RSK-004); dữ liệu ngoài DB bị sửa tay.
- **Validation Plan:** REQ-EXP-008 và test nhất quán CAD–Excel–database.

### ADR-004 Logical/Physical Model Separation — ACCEPTED

- **Context:** Sơ đồ logic (net, endpoint) khác layout vật lý (route, vị trí, kích thước).
- **Decision:** Hai lớp mô hình có quan hệ tham chiếu rõ, vật lý không làm đổi logic điện.
- **Alternatives:** Một mô hình duy nhất.
- **Consequences:** Cần quy trình đồng bộ logic↔physical.
- **Risks:** Hai mô hình lệch nhau (RSK-003).
- **Validation Plan:** Rule đối chiếu logical↔physical ở M13/M14; test REQ-ENG-002.

### ADR-005 Engineering/Drawing/Geometry Model Separation — ACCEPTED

- **Context:** Master Prompt mục 4.4 yêu cầu tách Engineering, Drawing, Geometry và Export Model.
- **Decision:** Bốn mô hình như mục 10.2; Export Model là biểu diễn dẫn xuất.
- **Alternatives:** Gộp Drawing và Geometry.
- **Consequences:** Thêm lớp ánh xạ nhưng mỗi định dạng được sửa độc lập.
- **Risks:** Chi phí đồng bộ giữa mô hình; lệch trạng thái.
- **Validation Plan:** REQ-ENG-001/002; review schema M02.

### ADR-006 2D CAD Engine — ACCEPTED (cần xác minh)

- **Context:** Cần canvas 2D tích hợp PyQt6, chọn/sửa/snap/undo.
- **Decision:** QGraphicsScene/QGraphicsView (CONFIRMED).
- **Alternatives:** QPainter tự vẽ; OpenGL canvas; thư viện bên thứ ba.
- **Consequences:** Tích hợp Qt tốt; hiệu năng phụ thuộc số item và cách index.
- **Risks:** Chậm với project lớn (RSK-008).
- **Validation Plan:** SPK-002 với benchmark 20.000+ entity; nếu thất bại → Change Request, không đổi âm thầm.

### ADR-007 3D CAD Engine — ACCEPTED (cần xác minh)

- **Context:** Cần hình học 3D chính xác, STEP/IGES, hiển thị tương tác.
- **Decision:** Open CASCADE cho hình học và định dạng; VTK/PyVista cho hiển thị (CONFIRMED).
- **Alternatives:** Qt3D; chuyển hình học sang mesh thuần; engine riêng.
- **Consequences:** Mạnh về hình học; phức tạp tích hợp và đóng gói.
- **Risks:** Binding OCC không tương thích; xung đột event loop; đóng gói (RSK-007, RSK-019).
- **Validation Plan:** SPK-001, SPK-005, SPK-006 theo mục 10.6.

### ADR-008 CAD Export Adapter Architecture — ACCEPTED

- **Context:** Nhiều định dạng, độ ưu tiên khác nhau, cần mở rộng.
- **Decision:** Subsystem độc lập với Orchestrator, Profile Manager, Adapter Registry và adapter theo định dạng (CONFIRMED).
- **Alternatives:** Export rải rác trong từng module; một hàm export lớn.
- **Consequences:** Thêm adapter không sửa core; cần hợp đồng adapter chặt.
- **Risks:** Abstraction quá tổng quát gây mất thông tin đặc thù định dạng (RSK-004).
- **Validation Plan:** Hoàn thành adapter DXF và XLSX trước; đánh giá lại interface trước M09.4 và M23.2.

### ADR-009 AutoCAD-first Compatibility — ACCEPTED

- **Context:** Ưu tiên hệ sinh thái AutoCAD.
- **Decision:** DXF triển khai và kiểm chứng đầu tiên, mở được bằng AutoCAD mục tiêu; phiên bản mục tiêu do khảo sát (OD-001).
- **Alternatives:** Chỉ SVG/PDF; ưu tiên một CAD khác.
- **Consequences:** Cần quyền dùng AutoCAD để kiểm thử (chưa giả định đã có).
- **Risks:** DXF mở được nhưng sai layer/scale/text (RSK-005).
- **Validation Plan:** SPK-003, bộ test CAD Interoperability mục 22.

### ADR-010 DWG Adapter Strategy — DEFERRED

- **Context:** DWG là định dạng đóng; cần SDK hoặc bộ chuyển đổi; thiếu dữ liệu về license, chi phí, phân phối.
- **Decision:** Hoãn; chỉ đặt yêu cầu (không đổi đuôi, kiểm tra bằng AutoCAD mục tiêu). Không chọn SDK trước khi phân tích xong.
- **Alternatives:** (A) SDK thương mại nhúng; (B) bộ chuyển đổi DXF→DWG ngoài; (C) để người dùng tự chuyển bằng AutoCAD; (D) không hỗ trợ DWG. Chưa chọn.
- **Consequences:** Lộ trình giữ được linh hoạt; cam kết DWG chưa được phép.
- **Risks:** Chi phí, license, triển khai (RSK-006).
- **Validation Plan:** SPK-004 ở M09.5: bảng so sánh A–D theo license, chi phí, chất lượng, phân phối; đưa ADR lên PROPOSED sau spike.

### ADR-011 Full Project Package — ACCEPTED

- **Context:** Người dùng cần xuất trọn bộ để giao nhận và truy vết.
- **Decision:** Package có cấu trúc chuẩn, manifest và checksum (CONFIRMED export mode).
- **Alternatives:** Chỉ xuất từng file rời.
- **Consequences:** Giao nhận nhất quán; cần Package Builder và validation toàn bộ.
- **Risks:** Package thiếu file mà vẫn báo thành công (RSK-004).
- **Validation Plan:** Test completeness và checksum (mục 22).

### ADR-012 Import/Export Validation — PROPOSED

- **Context:** Dữ liệu vào/ra có thể sai hoặc thiếu.
- **Decision:** Pipeline nhiều tầng: schema → tham chiếu → engineering rule; ERROR chặn; WARNING ghi nhận.
- **Alternatives:** Chỉ validate khi hiển thị; validate sau khi ghi.
- **Consequences:** An toàn dữ liệu; trì hoãn nhập liệu.
- **Risks:** Rule quá chặt gây cản trở (RSK-010).
- **Validation Plan:** Fixture đúng/sai ở M09.1, M09.4; phê duyệt ADR sau M09.1.

### ADR-013 Revision and Release Management — PROPOSED

- **Context:** Cần truy vết mỗi export về revision và phân biệt bản nháp với bản phát hành.
- **Decision:** Revision là snapshot có ID; release = revision được khóa + package + báo cáo xác minh (chi tiết ở M24).
- **Alternatives:** Tích hợp Git; chỉ lưu lịch sử thay đổi.
- **Consequences:** Truy vết mạnh; cần lưu trữ snapshot hiệu quả.
- **Risks:** Truy vết thiếu (RSK-013); dung lượng lớn.
- **Validation Plan:** Prototype snapshot/diff ở M02, hoàn thiện ở M24.

### ADR-014 Plugin/Adapter Extension Strategy — PROPOSED

- **Context:** Muốn thêm định dạng/máy mới mà không sửa core.
- **Decision:** Adapter nội bộ đăng ký qua registry; plugin bên ngoài (nạp động) DEFERRED đến khi có nhu cầu và đánh giá bảo mật.
- **Alternatives:** Plugin động ngay; không mở rộng.
- **Consequences:** An toàn, đơn giản; mở rộng cần build lại trong giai đoạn đầu.
- **Risks:** Thứ tự phase M19 bị đòi hỏi sớm.
- **Validation Plan:** Thêm thử một adapter giả lập trong test mô-đun ở M09.4 mà không sửa Orchestrator (REQ-NFR-009).

### ADR-015 Project File Format và Migration — PROPOSED

- **Context:** Cần định dạng project, migration, backup.
- **Decision:** Một file SQLite làm project (đuôi riêng, ví dụ `.msees`), thư mục tài nguyên đính kèm nếu cần; schema version quản lý bằng Alembic, backup trước migration.
- **Alternatives:** Thư mục nhiều file; JSON.
- **Consequences:** Di chuyển dễ; file lớn khó diff.
- **Risks:** Hỏng file; migration lỗi (RSK-020).
- **Validation Plan:** Test migration/backup/recovery ở M02 (REQ-SEC-002, REQ-SEC-003).

## 12. Module Breakdown

Bảng dưới liệt kê 30 module (13 Shared Core, 9 Automotive, 8 Industrial). “Contract” là mức khái niệm; chữ ký chi tiết được đặc tả ở M01. Quy tắc chung: mỗi module chỉ sở hữu dữ liệu của mình, module khác chỉ truy cập qua service/contract, không đọc trực tiếp bảng của nhau. Cột “R/V” ghi rủi ro chính (RSK) và cách xác minh.

### 12.1 Shared Core

| Module | Responsibility | Input → Output | Owned Data | Depends on | Contract (khái niệm) | R/V | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SC-01 Project Manager | Vòng đời project: tạo, mở, lưu, backup, cấu hình | Lệnh người dùng, file project → project context | Metadata, settings project | Persistence | ProjectService: open/save/snapshot | File hỏng (RSK-020) / T: FR-001, SEC-003 | M02 |
| SC-02 Device/Component DB | Thiết bị, linh kiện, part number, thuộc tính | Thông tin thiết bị → device records | Device, Part | SC-01 | DeviceRepository | Schema thiếu (RSK-001) / T: FR-002 | M03 |
| SC-03 Connector/Terminal/Pin Model | Cây connector→terminal→pin, định danh endpoint | Device → endpoint identity | Connector, Terminal, Pin | SC-02 | EndpointRef (ID endpoint ổn định) | Thiếu endpoint (RSK-002) / T: FR-002, FR-003 | M03 |
| SC-04 Electrical Connectivity Graph | Net, connection, splice node, truy vấn đường | Endpoint → đồ thị kết nối | Net, Connection | SC-03 | ConnectivityService: connect/trace/query | Sai graph (RSK-002) / T: ENG-003 | M04 |
| SC-05 Wire/Cable Engine | Thuộc tính, quy tắc wire/cable, core | Connection → wire/cable đầy đủ | Wire type, Cable, Core | SC-04 | WireRules | Gauge sai (RSK-002) / T: FR-004 | M05 |
| SC-06 Drawing Engine | Drawing Model: sheet, layer, symbol, annotation, edit, routing, undo/redo | Engineering Model (đọc), lệnh edit → Drawing Model | Sheet, Layer, Symbol Instance, Annotation | SC-04, SC-13 | DrawingService, DrawingCommand | Hiệu năng (RSK-008) / T, D: FR-013..015 | M06–M08 |
| SC-07 Geometry Engine | Hình học 2D/3D, route, đặt vị trí, collision | Engineering Model, tham số → Geometry Model | Geometry object, Route | SC-04, Open CASCADE | GeometryService | OCC/VTK (RSK-007) / T: FR-010, FR-012 | M14, M23.1 |
| SC-08 Validation Engine | Registry rule, chạy rule, kết quả | Model bất kỳ → ValidationReport | Rule definition, kết quả | SC-04 | Rule interface, ValidationReport | Rule sai (RSK-002) / T: FR-016 | M02 khung; rule theo phase |
| SC-09 BOM/Revision Engine | BOM, snapshot revision, diff | Model → BOM, Revision | BOM snapshot, Revision | SC-02, SC-04 | RevisionService, BomService | Truy vết (RSK-013) / T: FR-017, REV-001..003 | M16–M18, M24 |
| SC-10 Import/Export Framework | Pipeline import nhiều tầng, transaction, báo cáo | File ngoài → dữ liệu đã kiểm tra | Import session, mapping template | SC-08 | ImportPipeline | Excel lệch (RSK-010) / T: IMP-001..007 | M09.1 |
| SC-11 CAD Export Engine | Subsystem CAD & Data Exchange (mục 10.4) | Export Model → file/package | Export profile, export history | SC-06, SC-07, SC-08 | ExportAdapter, ExportOrchestrator | Mất thông tin (RSK-004) / T: CAD, EXP | M09.2–M09.5, M19, M23.2 |
| SC-12 Reporting Engine | Báo cáo PDF/XLSX từ dữ liệu | Model → báo cáo | Report template | SC-11 | ReportService | Báo cáo lệch DB / T: FR-019 | M09.3, M18 |
| SC-13 Library Manager | Thư viện thiết bị, connector, symbol, trạng thái xác minh | Thông tin thư viện → library item | Library item, symbol definition, verification status | SC-02, SC-03 | LibraryService | Dữ liệu chưa xác minh (RSK-018) / T, I: FR-018 | Work package trong M03, M07 (không có phase riêng) |

### 12.2 Automotive

| Module | Responsibility | Input → Output | Owned Data | Depends on | Contract (khái niệm) | R/V | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AU-01 EE Architecture | Kiến trúc E/E logic: chức năng, hệ thống, vùng | Yêu cầu hệ thống → mô hình E/E | Function, System, Zone | SC-04 | EEArchitectureService | Phân rã sai, thiếu tiêu chuẩn OEM (OD-004) / I | M10 |
| AU-02 ECU Manager | ECU, connector ECU, pin assignment | Dữ liệu ECU → ECU records | ECU, ECU pin assignment | SC-03 | EcuService | Pin gán sai / T: FR-007 | M10 |
| AU-03 LV/HV Power Distribution | Nguồn, pin, phân phối LV/HV | Nguồn, tải → mạng phân phối | Power net, Power source | SC-04, AU-02 | PowerService | Rule HV thiếu (RSK-001) / T: ENG-008 | M11 |
| AU-04 Fuse/Relay/Protection | Fuse, relay, thiết bị bảo vệ và terminal in/out | Thiết bị bảo vệ → protection chain | Fuse, Relay, Protection rule | AU-03 | ProtectionService | Bảo vệ sai / T: FR-006 | M11 |
| AU-05 Network Architecture | CAN/LIN/Automotive Ethernet topology | Node, bus → topology | Bus, Network node, Gateway | AU-02 | NetworkService | Rule mạng thiếu / T: FR-008 | M12 |
| AU-06 Harness Topology | Harness, branch, splice, connector, clip, fixing | Connectivity → harness topology | Harness, Branch, Clip, Fixing point | SC-04, SC-05 | HarnessTopologyService | Topology sai (RSK-011) / T: FR-009 | M13 |
| AU-07 Harness Geometry | Route 3D, chiều dài wire | Topology, geometry → route, length | Route, Length result | AU-06, SC-07 | HarnessGeometryService | Length sai (RSK-011) / T, A: FR-010, SPK-007 | M14 |
| AU-08 Harness Drawing | Bản vẽ harness 2D (layout, formboard) | Topology, geometry → Drawing Model | Harness sheet, Table layout | AU-06, SC-06 | HarnessDrawingService | Layout sai ngữ nghĩa (RSK-003) / T, D | M15 |
| AU-09 Harness Manufacturing | Thực thể sản xuất, wire processing, BOM, instruction, inspection | Topology, geometry → manufacturing package | Cut list, Strip/Crimp data, Instruction, Inspection | AU-06, AU-07, SC-09 | HarnessMfgService | Không hợp máy (RSK-012) / T, I: MFG-001..003 | M16–M18, M19 |

### 12.3 Industrial

| Module | Responsibility | Input → Output | Owned Data | Depends on | Contract (khái niệm) | R/V | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IN-01 Electrical Schematic | Sơ đồ mạch lực và mạch điều khi, tham chiếu chéo | Connectivity → Drawing Model sơ đồ | Schematic sheet, Cross-reference | SC-04, SC-06 | SchematicService | Schema Industrial thiếu (RSK-001, RSK-015) / T, D | M20 |
| IN-02 PLC/IO | PLC, module IO, kênh IO, field device | IO list → IO mapping | PLC, IO module, IO channel, Field device | SC-03, SC-04 | PlcIoService | IO trùng/thiếu / T: FR-011 | M21 |
| IN-03 Protection/Power | Aptomat, contactor, bảo vệ motor, drive, phân phối điện | Thiết bị, tải → mạch bảo vệ | Protection device, Power circuit | SC-04, SC-05 | IndustrialPowerService | Bảo vệ sai / T | M20 |
| IN-04 Terminal Engineering | Terminal strip, terminal plan, cầu nối, danh sách | Connectivity → terminal plan | Terminal strip, Jumper | SC-03, SC-04 | TerminalPlanService | Terminal trùng/bỏ sót / T: MFG-004 | M21 |
| IN-05 Cabinet Manager | Tủ, enclosure, backplate, rail, duct, thiết bị trong tủ | Danh sách thiết bị → cấu trúc tủ | Cabinet, Enclosure, Backplate, Rail, Duct | SC-02 | CabinetService | Dữ liệu kích thước thiếu (RSK-018) / T | M22 |
| IN-06 Panel Layout | Bản vẽ bố trí panel 2D | Cabinet → Drawing Model panel | Panel layout sheet | IN-05, SC-06 | PanelLayoutService | Xung đột vị trí / T, D | M22 |
| IN-07 Cabinet 3D | Đặt thiết bị 3D, clearance, collision | Cabinet, geometry → Geometry Model | 3D placement, Clearance result | IN-05, SC-07 | Cabinet3DService | OCC/VTK (RSK-007) / T: FR-012 | M23.1 |
| IN-08 Cabinet Manufacturing | Khoan, cắt rail/duct, nhãn, BOM, hướng dẫn lắp ráp | Cabinet geometry → manufacturing package | Drilling plan, Cut list, Label list, Instruction | IN-07, SC-09 | CabinetMfgService | Không hợp xưởng (RSK-012) / T, I: MFG-004, MFG-005 | M23.3 |

## 13. Data Architecture

Dữ liệu tổ chức quanh endpoint. Mọi thực thể dưới đây là **mức khái niệm (PROPOSAL)**; schema vật lý được thiết kế ở M02–M05 và review trước khi khóa.

### 13.1 Quan hệ thực thể mức khái niệm

```text
Project 1--* Revision
Project 1--* Device *--1 Part (Library)
Device  1--* Connector 1--* Terminal/Pin
Endpoint = tham chiếu định danh tới {Pin | Terminal | Connector | SplicePort | FuseTerminal}
Connection *--2 Endpoint (A,B) ; Connection *--0..1 Wire/Core
Net 1--* Connection ; Splice (node) 1--* SplicePort
Cable 1--* Core(Wire)
Fuse/Relay 1--* FuseTerminal(in/out)
Harness 1--* Branch 1--* Route ; Branch *--* Clip/FixingPoint ; Wire *--* Route (qua Branch)
Cabinet 1--* Panel/Backplate 1--* Rail/Duct ; Panel 1--* PlacedDevice *--1 Device
PlcModule 1--* IoChannel *--0..1 FieldDevice ; TerminalStrip 1--* Terminal
Sheet 1--* Layer ; Sheet 1--* SymbolInstance *--1 SymbolDef ; SymbolInstance *--0..1 Device
GeometryObject *--0..1 Device/Route/Branch (quan hệ không gian)
ManufacturingItem *--1..* EngineeringRef + Revision
ExportRecord 1--* ExportFile (checksum, level L1-L5, status)
```

### 13.2 Nhóm thực thể

| Nhóm | Thực thể chính | Thuộc mô hình |
| --- | --- | --- |
| Project | Project, Revision, Settings, VerificationRecord | Engineering |
| Component | Device, Part, Connector, Terminal, Pin, LibraryItem | Engineering |
| Connectivity | Endpoint, Net, Connection, Splice, SplicePort, Wire, Cable, Core | Engineering |
| Automotive | ECU, PowerSource, Fuse, Relay, Bus, NetworkNode, Harness, Branch, Clip, FixingPoint | Engineering |
| Industrial | PlcModule, IoChannel, FieldDevice, TerminalStrip, Cabinet, Backplate, Rail, Duct, PlacedDevice | Engineering |
| Drawing | Sheet, Layer, SymbolDef, SymbolInstance, Annotation, Dimension | Drawing |
| Geometry | GeometryObject, Route, Placement, ClearanceResult | Geometry |
| Manufacturing | CutListItem, ProcessingItem, CrimpItem, DrillingItem, LabelItem, BomItem, Instruction | Engineering (dẫn xuất có lưu) |
| Export | ExportProfile, ExportRecord, ExportFile | Export |

### 13.3 Quy tắc Endpoint-based Connectivity

- Connection tham chiếu hai Endpoint cụ thể, không phải tên hai thiết bị (REQ-FR-003).
- Mức endpoint tối thiểu theo loại đối tượng: thiết bị có connector → Pin; terminal strip, cầu chì, relay → Terminal; splice → SplicePort; thiết bị chỉ có cọc dây trực tiếp → Terminal (hoặc Pin) được khai báo rõ.
- Cầu chì có terminal vào và terminal ra riêng; splice là node kỹ thuật riêng, không được mô hình hóa bằng cách nối hai wire “trực tiếp”.
- Endpoint do hệ thống cấp ID ổn định; tên hiển thị chỉ là thuộc tính.
- Endpoint chưa nối được liệt kê (dangling). Thông tin thiếu để UNKNOWN, không suy đoán (REQ-ENG-005).

### 13.4 Logical và Physical

| Lớp | Nội dung | Ghi chú |
| --- | --- | --- |
| Logical | Net, Connection, Endpoint, ECU/IO mapping, signal | Độc lập vị trí và hình dạng |
| Physical | Harness/Branch/Route, Cabinet/Panel/Placement, chiều dài, vị trí | Liên kết ngược đến Logical qua Endpoint/Connection; rule đối chiếu ở M13, M14 |

### 13.5 Drawing, Layer, Symbol, Annotation

Drawing Model tham chiếu Engineering Model bằng ID (SymbolInstance → Device; wire graphic → Connection), không sao chép ngữ nghĩa. Xóa hoặc di chuyển đối tượng vẽ không xóa Connection; xoá Device/Connection yêu cầu quy trình cập nhật bản vẽ có kiểm soát (hiển thị danh sách đối tượng vẽ bị ảnh hưởng).

### 13.6 Revision và Manufacturing Traceability

Mỗi ManufacturingItem lưu tham chiếu tới đối tượng engineering nguồn và Project Revision đã sinh ra nó; ExportRecord lưu revision, profile version, checksum, mức xác minh. Từ một dòng cut list truy ngược được Connection, Wire và Revision.

### 13.7 Project File Format, Migration, Backup (PROPOSAL, ADR-015)

| Chủ đề | Đề xuất | Xác minh |
| --- | --- | --- |
| File project | Một file SQLite, đuôi riêng (OD-013) | M02 |
| Schema version | Alembic, phiên bản schema ghi trong file | M02 |
| Migration | Tự động backup trước migration; migration một chiều có transaction | Test migration trên fixture cũ |
| Backup | Bản sao tự động theo sự kiện (trước migration, import lớn, release) | REQ-SEC-002 |
| Recovery | Phát hiện hỏng (integrity check), khôi phục từ backup gần nhất | REQ-SEC-003 |
| Revision | Snapshot theo revision, diff được | M02 (prototype), M24 |

## 14. UI/UX Plan

Giao diện PyQt6 theo hướng engineering desktop application, thiết kế bằng Qt Designer (không sửa tay file UI generated). Không thiết kế mockup hay viết code UI trong tài liệu này.

### 14.1 Thành phần giao diện

| Thành phần | Vai trò | Phase đầu tiên (PROPOSAL) |
| --- | --- | --- |
| Ribbon | Điều hướng lệnh theo ngữ cảnh domain | M01 (khung), mở rộng theo phase |
| Project Explorer | Cây project: domain, thiết bị, bản vẽ, các bảng dữ liệu | M02 |
| Properties Inspector | Xem/sửa thuộc tính đối tượng đang chọn, có kiểm tra đơn vị | M03 |
| 2D CAD Workspace | Soạn thảo bản vẽ | M06 |
| 3D CAD Workspace | Xem/đặt hình học 3D, picking, camera | M14 (harness), M23.1 (cabinet) |
| Layer Manager | Ẩn/khóa/gán layer, mapping layer xuất | M07 |
| Library Browser | Tìm, xem, chọn linh kiện/symbol kèm trạng thái xác minh | M03, M07 |
| Validation Panel | Danh sách lỗi/cảnh báo, nhảy tới đối tượng | M04 |
| Export Center | Chọn profile, xem trước file, chạy validation, xem kết quả | M09.2 (DXF), mở rộng M09.4 |
| Revision/History Panel | Lịch sử revision, export history | M24 (prototype M02) |
| Report Viewer | Xem báo cáo và danh sách sản xuất | M09.3 |

### 14.2 Các tab Ribbon dự kiến

| Tab | Vai trò ở mức kế hoạch |
| --- | --- |
| File | Mở/lưu/đóng project, backup, import/export nhanh, thiết lập |
| Project | Thuộc tính project, domain, revision, thư viện, cấu hình đơn vị |
| Home | Thao tác chung: chọn, copy, undo/redo, tìm kiếm |
| Automotive | ECU, power LV/HV, fuse/relay, network |
| Harness | Topology, route, geometry, bản vẽ harness |
| Industrial | PLC/IO, protection, terminal |
| Schematic | Chèn symbol, nối dây, tham chiếu chéo, sheet |
| Cabinet | Enclosure, backplate, rail, duct, đặt thiết bị, collision |
| CAD | Công cụ vẽ 2D/3D, layer, snap, dimension, text |
| Manufacturing | Danh sách cắt, terminal plan, BOM, hướng dẫn lắp ráp |
| Reports | Báo cáo, validation report, export report |
| View | Panel, workspace 2D/3D, zoom, camera, theme |

### 14.3 Nguyên tắc UX (PROPOSAL)

- Tab domain chỉ hiện khi project bật domain đó (giảm độ phức tạp, RSK-016).
- Thao tác dài (import, export, validation lớn) chạy nền, có tiến trình và hủy được.
- Mọi lỗi hiển thị có đối tượng liên quan và nhảy tới được; không dùng thông báo mơ hồ.
- Trạng thái xác minh (UNVERIFIED, NOT\_VERIFIED) luôn nhìn thấy ở Library, Export Center và Report Viewer.
- Chỉnh sửa bản vẽ không được đổi connectivity một cách âm thầm; thay đổi connectivity hiển thị xác nhận.
- Kiểm thử UI bằng pytest-qt cho luồng chính; đánh giá khả dụng với người dùng thật ở M08, M15 và M23.1.

## 15. Import/Export Plan

Export chi tiết nằm ở mục 9 (adapter, package, manifest) và mục 22 (kiểm thử). Mục này tập trung vào Import và cách Import/Export phối hợp.

### 15.1 Định dạng import

| Định dạng | Phạm vi | Phase | Ghi chú |
| --- | --- | --- | --- |
| XLSX | Danh sách thiết bị, connector, pin, wire, connection, terminal | M09.1 | Template cố định theo schema; cột có mapping |
| CSV | Như XLSX, UTF-8 | M09.1 | Quy ước dấu phân cách/mã hóa là OD-012 |
| JSON, YAML | Dữ liệu có cấu trúc, có `schema_version` | M09.1 | Round-trip với export |
| DXF | Layer/block đã khai báo và mapping được | Sau M09.2, PROPOSAL | COULD; entity ngoài mapping báo unsupported |
| Khác (EDIF, KBL/VEC, PLC export…) | Chỉ khi có specification phù hợp | Không lên kế hoạch | OD-014: xác định nhu cầu trước |

### 15.2 Quy trình import 10 bước

| Bước | Nội dung | Đầu ra | Quy tắc |
| --- | --- | --- | --- |
| 1 | Format detection | Định dạng, phiên bản template | File lạ bị từ chối |
| 2 | Field mapping | Bảng ánh xạ cột → trường | Người dùng xác nhận; lưu template để dùng lại |
| 3 | Preview | Danh sách dòng sẽ tạo/sửa | Không ghi DB |
| 4 | Schema validation | Lỗi kiểu, thiếu trường bắt buộc | Lỗi theo dòng/cột |
| 5 | Reference validation | Tham chiếu tới device/connector/pin tồn tại | Không tạo endpoint âm thầm |
| 6 | Engineering validation | Rule kỹ thuật (pin trùng, gauge, đơn vị) | ERROR chặn; thiếu dữ liệu → UNKNOWN |
| 7 | Duplicate/conflict handling | Chính sách đã chọn | Bỏ qua, ghi đè, hợp nhất hoặc hỏi từng dòng |
| 8 | Transactional import | Ghi nguyên tử | Một lỗi = rollback toàn bộ (hoặc theo lô đã chọn rõ) |
| 9 | Import report | Thành công/bỏ qua/lỗi/UNKNOWN theo dòng | Tổng khớp số dòng nguồn |
| 10 | Rollback/recovery | Backup trước import lớn; khôi phục | REQ-SEC-002 |

Không tự suy đoán pin, endpoint, wire gauge, connector mapping hay thông tin kỹ thuật còn thiếu: trường thiếu được ghi UNKNOWN kèm cảnh báo và chặn các bước cần dữ liệu đó.

### 15.3 Phối hợp Import/Export

- Template import được sinh từ cùng schema với export XLSX/CSV/JSON/YAML để round-trip được (kiểm tra ở M09.1).
- Import ghi vào Engineering Model; bản vẽ cập nhật qua quy trình mục 13.5.
- Export luôn chạy Pre-export Validation, cùng bộ rule với Import khi có thể (ADR-012).

## 16. Manufacturing Deliverables

Mọi deliverable sinh từ Engineering Database (không từ ảnh/pixel). Định dạng đầu ra phản ánh định dạng trao đổi chung; định dạng dành riêng cho máy cụ thể là OPEN (OD-006, M19).

### 16.1 Automotive Harness

| Deliverable | Dữ liệu nguồn | Định dạng đầu ra dự kiến | Phase |
| --- | --- | --- | --- |
| Harness drawing | Topology, geometry, Drawing Model | DXF, PDF, SVG | M15 |
| Wire cut list | Wire, route, chiều dài | XLSX, CSV, PDF | M17 |
| Wire processing list | Wire, strip, seal, đầu xử lý | XLSX, CSV | M17 |
| Connector list | Connector, part, số pin | XLSX, CSV | M16–M17 |
| Pin list | Pin, wire, signal | XLSX, CSV | M16 |
| Terminal/crimp list | Terminal, wire, yêu cầu crimp | XLSX, CSV | M17 |
| Splice list | Splice, wire nối | XLSX, CSV | M16 |
| Protection list | Bọc, ống, băng, clip | XLSX, CSV | M16–M17 |
| BOM | Part, số lượng từ DB | XLSX, CSV, PDF | M18 |
| Assembly instruction | Topology, danh sách, bản vẽ | PDF | M18 |
| Inspection report | Test/check list từ DB | PDF, XLSX | M18 |
| Machine-specific data | Wire processing | OPEN (định dạng máy) | M19 |

### 16.2 Industrial Cabinet

| Deliverable | Dữ liệu nguồn | Định dạng đầu ra dự kiến | Phase |
| --- | --- | --- | --- |
| Electrical schematic | Connectivity, Drawing Model | DXF, DWG (khi có adapter), PDF, SVG | M20 |
| Panel layout | Cabinet, placement | DXF, PDF, SVG | M22 |
| Terminal plan | Terminal strip, connection | XLSX, CSV, PDF | M21 |
| Wire list | Connection, wire | XLSX, CSV | M21 |
| Cable list | Cable, core | XLSX, CSV | M21 |
| Device BOM | Device, part | XLSX, CSV, PDF | M23.3 |
| Drilling plan | Placement, khối hình học | PDF, DXF, XLSX | M23.3 |
| DIN rail cutting list | Rail, kích thước | XLSX, CSV, PDF | M23.3 |
| Cable duct cutting list | Duct, kích thước | XLSX, CSV, PDF | M23.3 |
| Label list | Device, terminal, wire | XLSX, CSV | M23.3 |
| Assembly instruction | Placement, danh sách | PDF | M23.3 |
| 3D cabinet model | Geometry Model | STEP, IGES, GLB | M23.2 |

### 16.3 Điều kiện để coi là dữ liệu sản xuất đã xác minh

Một deliverable chỉ được gán PRODUCTION\_READY khi đủ tất cả:

1. Sinh từ một Project Revision đã qua validation không ERROR.
2. Đạt các mức L1–L4 (mục 9.3) với biên bản.
3. Kỹ sư sản xuất của đơn vị đích review nội dung và ký xác nhận (Dữ liệu khớp mẫu thật).
4. Chạy thử trên máy, quy trình hoặc xưởng đích đã xác định (OD-006), tạo sản phẩm mẫu đạt yêu cầu.
5. Kết quả được ghi trong VerificationRecord gắn revision, profile và máy/quy trình.

Trước đó mọi deliverable là NOT\_VERIFIED (hoặc PASSED ở mức kiểm thử đã có bằng chứng); Export Report phải nêu rõ mức hiện tại.

## 17. M00–M25 Master Roadmap

Roadmap giữ nguyên 26 phase và thứ tự của Master Prompt (CONFIRMED). **Thời lượng và ngày hoàn thành: TBD** vì chưa có dữ liệu về nhân lực, thời gian và năng lực máy (OD-011). Độ phức tạp là ước lượng tương đối của người lập kế hoạch, không phải cam kết.

| Phase | Tên | Kết quả chính | Phụ thuộc chính | Complexity | Domain |
| --- | --- | --- | --- | --- | --- |
| M00 | Repository & Environment Baseline | Kiểm tra môi trường, cấu trúc repo, quality baseline | – | Low | SH |
| M01 | Software Architecture | Kiến trúc, module boundary, contract, ADR | M00 | Medium | SH |
| M02 | Project & Database Engine | Project format, database, migration | M01 | Medium | SH |
| M03 | Device Engineering Model | Device, connector, terminal, pin | M02 | Medium | SH |
| M04 | Electrical Connectivity Engine | Net, wire, endpoint, connection graph | M03 | High | SH |
| M05 | Wire Engine | Thuộc tính wire/cable và rule | M04 | Medium | SH |
| M06 | 2D CAD Engine | Canvas, tọa độ, viewport, entity cơ bản | M02; SPK-001, SPK-002 | High | SH |
| M07 | Symbol & Annotation | Symbol, khái niệm block, text, dimension, layer | M06, M03 | Medium | SH |
| M08 | Drawing Editing & Routing | Editing, selection, routing, undo/redo | M07, M04 | Very High | SH |
| M09.1 | Data Exchange | Import/export XLSX/CSV/JSON/YAML | M02–M05 | Medium | SH |
| M09.2 | DXF Export | Sinh DXF và kiểm tra AutoCAD | M06–M08, SPK-003 | High | SH |
| M09.3 | SVG/PDF Export | Đầu ra tài liệu | M07, M08 | Medium | SH |
| M09.4 | Export Profile & Validation | Mapping, validation, báo cáo | M09.1–M09.3 | High | SH |
| M09.5 | DWG Technical Spike | Đánh giá adapter/SDK, tương thích | M09.2 | High | SH |
| M10 | ECU Management | ECU database và topology | M03, M04, M09.1 | Medium | AU |
| M11 | LV/HV & Protection | Power distribution, fuse, relay | M10, M05 | Medium | AU |
| M12 | Network Architecture | Topology CAN/LIN/Ethernet | M10 | Medium | AU |
| M13 | Harness Topology | Harness, branch, splice | M05, M10, M11 | High | AU |
| M14 | Harness Geometry | Route 3D và hình học | M13; SPK-001, 005, 007 | Very High | AU |
| M15 | Harness Drawing | Bản vẽ harness 2D | M13, M14, M08, M09.2 | High | AU |
| M16 | Manufacturing Data Model | Thực thể sản xuất, traceability | M13, M14 | High | AU |
| M17 | Wire Processing Data | Cut, strip, crimp, connector data | M16 | Medium | AU |
| M18 | Harness BOM & Instructions | Gói sản xuất harness | M17, M15, M09.3 | Medium | AU |
| M19 | Machine & CAD Adapters | Export theo máy cụ thể, mở rộng adapter CAD | M17, M09.4, M09.5; OD-006 | Very High (OPEN) | SH/AU |
| M20 | Industrial Schematic | Thiết kế sơ đồ điện công nghiệp | M04, M08, M09.2 | High | IN |
| M21 | PLC & Terminal Engineering | PLC IO, terminal plan | M20, M09.1 | Medium | IN |
| M22 | Cabinet 2D | Panel layout, bản vẽ tủ 2D | M20, M21, M08 | High | IN |
| M23.1 | Cabinet 3D | Enclosure, backplate, rail, duct, đặt thiết bị | M22; SPK-001 | Very High | IN |
| M23.2 | 3D Export | STEP, IGES, GLB và kiểm tra ngoài | M23.1; SPK-005 | High | SH/IN |
| M23.3 | Cabinet Manufacturing | Khoan, rail/duct, BOM, assembly | M23.1, M21, M22 | High | IN |
| M24 | Revision & Integration | Revision, tích hợp cross-domain | M18, M23.3 | High | SH |
| M25 | QA & Release | Validation hệ thống, đóng gói, release | M24; SPK-006 | High | SH |

### 17.1 Sub-phase đề xuất (PROPOSAL, không đổi thứ tự cốt lõi)

| Đề xuất | Nội dung | Lý do |
| --- | --- | --- |
| M00.S (spike prep) | Chuẩn bị môi trường và dữ liệu cho SPK-001 và SPK-006 | Giảm rủi ro tích hợp Qt/OCC/VTK sớm (RSK-007) |
| M06.0 | Chạy SPK-001/002 trước khi khóa thiết kế M06 | M06 phụ thuộc Qt canvas và hiệu năng |
| M03.L | Library work package (SC-13) trong M03 và M07 | Library Manager không có phase riêng |
| M09.1.F | Thu thập fixture thật (ECU, harness, tủ) | AS-04, nhu cầu test cho M09–M23 |
| M14.0 | SPK-005 + SPK-007 đầu phase | STEP/IGES và tính chiều dài cần kiểm chứng trước khi thiết kế geometry |

Mọi sub-phase trên cần Change Request trước khi đưa vào baseline (mục 24).

## 18. Detailed Phase Plans

**Quy ước chung cho mọi phase:** (1) Estimate thời gian = TBD (OD-011). (2) Exit Criteria luôn gồm Definition of Done chung (mục 24.8) và Phase Report; chỉ sau đó phase mới được đánh dấu COMPLETE. (3) Trạng thái hiện tại của mọi phase: NOT\_IMPLEMENTED. (4) Tên requirement trong “Acceptance” là yêu cầu phải đạt trong phase, theo mục 7–9. (5) Open Decision được liệt kê ở mục 26.

### M00 — Repository & Environment Baseline

- **Objective:** Thiết lập môi trường và baseline chất lượng để các phase sau lặp lại được.
- **Scope:** Kiểm kê môi trường Windows, Python 3.12, PyQt6, công cụ build; cấu trúc repo; lint/format/type-check; khung test; CI cơ bản; mẫu tài liệu.
- **Prerequisites:** Baseline mục 5 được duyệt; quyền truy cập máy phát triển và phần mềm cần kiểm tra.
- **Dependencies:** Không.
- **Work Packages:** WP0.1 kiểm kê môi trường và phiên bản; WP0.2 cấu trúc repo đề xuất theo module; WP0.3 quality baseline (lint, test khung, báo cáo coverage); WP0.4 template phase report/ADR/test report/Change Request; WP0.5 chuẩn bị môi trường cho SPK-001 và SPK-006.
- **Deliverables:** Environment Report; tài liệu cấu trúc repo; cấu hình quality baseline; bộ template.
- **Acceptance Criteria:** Môi trường dựng lại được từ tài liệu trên máy sạch; test khung chạy PASSED; không có code nghiệp vụ.
- **Test Strategy:** Cài lại trên máy sạch; CI smoke test.
- **Exit Criteria:** Environment Report được duyệt + DoD chung.
- **Risks:** RSK-007, RSK-019 (khác biệt môi trường).
- **Complexity:** Low.
- **Open Decisions:** OD-010, OD-011, OD-015, OD-016.

### M01 — Software Architecture

- **Objective:** Chốt module boundary, contract và ADR để các phase sau không phải suy đoán kiến trúc.
- **Scope:** Contract chi tiết cho 30 module; quy tắc phụ thuộc; mô hình lỗi/validation; command/undo; sự kiện nội bộ; quy tắc truy cập DB; điểm mở rộng adapter; cập nhật ADR.
- **Prerequisites:** M00.
- **Dependencies:** M00.
- **Work Packages:** WP1.1 contract catalog; WP1.2 dependency rules + công cụ kiểm tra; WP1.3 error/validation/command model; WP1.4 cập nhật ADR-001..015; WP1.5 khung UI và Ribbon (khái niệm).
- **Deliverables:** Architecture Specification v1; Contract Catalog; ADR Log; cấu hình kiểm tra phụ thuộc.
- **Acceptance Criteria:** Mỗi module có contract được review; đồ thị phụ thuộc module không có chu trình (REQ-NFR-007); ADR đúng trạng thái.
- **Test Strategy:** Review kiến trúc; kiểm tra phụ thuộc tự động trên skeleton.
- **Exit Criteria:** Architecture review ký duyệt + DoD chung.
- **Risks:** RSK-014 (ranh giới), thiết kế dư thừa.
- **Complexity:** Medium.
- **Open Decisions:** OD-013, OD-014.

### M02 — Project & Database Engine

- **Objective:** Có project file, schema nền, migration và backup đáng tin cậy.
- **Scope:** SQLite+SQLAlchemy (session, transaction, foreign key); Alembic; tạo/mở/lưu project; integrity check; backup/recovery; khung Validation Engine; prototype revision snapshot; benchmark DB (SPK-002 phần DB).
- **Prerequisites:** M01.
- **Dependencies:** M01.
- **Work Packages:** WP2.1 Project Manager; WP2.2 schema nền và base model; WP2.3 migration + backup + recovery; WP2.4 khung Validation Engine; WP2.5 prototype revision; WP2.6 benchmark DB.
- **Deliverables:** Project file spec; schema v0; migration scripts; test report; báo cáo benchmark.
- **Acceptance Criteria:** REQ-FR-001, REQ-SEC-001..003; migration trên fixture cũ thành công; file hỏng được phát hiện.
- **Test Strategy:** Unit; component (migration); test cố ý làm hỏng file.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-020 (SQLite/migration), RSK-001 (schema).
- **Complexity:** Medium.
- **Open Decisions:** OD-013.

### M03 — Device Engineering Model

- **Objective:** Mô hình device, connector, terminal, pin dùng chung cho cả hai domain.
- **Scope:** Device/Part, cây connector→terminal→pin, định danh endpoint, dữ liệu Library Manager (SC-13) ở mức dữ liệu.
- **Prerequisites:** M02.
- **Dependencies:** M02.
- **Work Packages:** WP3.1 entity Device/Part; WP3.2 Connector/Terminal/Pin; WP3.3 EndpointRef; WP3.4 Library data + trạng thái xác minh; WP3.5 fixture xe nhỏ và tủ nhỏ.
- **Deliverables:** Model v1; Library v0; fixtures FX-DEV.
- **Acceptance Criteria:** REQ-FR-002, REQ-FR-018 (mức dữ liệu), REQ-ENG-006; xóa device dìn các mục con; không pin mồ côi.
- **Test Strategy:** Unit; component; fixture hai domain nạp cùng schema.
- **Exit Criteria:** Review schema cùng Product Owner + DoD chung.
- **Risks:** RSK-001, RSK-018.
- **Complexity:** Medium.
- **Open Decisions:** OD-004, OD-005.

### M04 — Electrical Connectivity Engine

- **Objective:** Connectivity đúng đến endpoint, truy vấn và kiểm tra được.
- **Scope:** Net, Connection (hai endpoint), splice node, Connectivity Graph (NetworkX), rule cơ bản, Validation Panel (mức dữ liệu).
- **Prerequisites:** M03.
- **Dependencies:** M03.
- **Work Packages:** WP4.1 Connection/Net; WP4.2 Splice; WP4.3 Graph và truy vấn; WP4.4 rule validation cơ bản (pin trùng, dangling, thiếu endpoint); WP4.5 golden fixture.
- **Deliverables:** Connectivity Engine v1; rule set RS-CORE v1; fixtures FX-CONN.
- **Acceptance Criteria:** REQ-FR-003, FR-005, FR-016, ENG-003; connection thiếu endpoint bị từ chối; truy vết net khớp golden.
- **Test Strategy:** Unit; property test trên graph; so sánh golden.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-002, RSK-003.
- **Complexity:** High.
- **Open Decisions:** Quy ước đặt tên net/signal (OD-004).

### M05 — Wire Engine

- **Objective:** Thuộc tính và rule wire/cable chính xác, không suy đoán.
- **Scope:** Wire type, gauge, màu, cable/core, đơn vị và chuyển đổi, rule cơ bản.
- **Prerequisites:** M04.
- **Dependencies:** M04.
- **Work Packages:** WP5.1 wire/cable model; WP5.2 đơn vị (REQ-ENG-004); WP5.3 rule thuộc tính bắt buộc; WP5.4 dữ liệu UNKNOWN; WP5.5 fixture.
- **Deliverables:** Wire Engine v1; rule set RS-WIRE v1.
- **Acceptance Criteria:** REQ-FR-004, REQ-ENG-004, REQ-ENG-005; chuyển đổi đơn vị có sai số < 1e-9.
- **Test Strategy:** Unit; component; fixture.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-002, thiếu tiêu chuẩn wire OEM.
- **Complexity:** Medium.
- **Open Decisions:** OD-004.

### M06 — 2D CAD Engine

- **Objective:** Canvas 2D ổn định với hệ tọa độ, viewport và entity cơ bản.
- **Scope:** QGraphicsScene/QGraphicsView; hệ tọa độ và đơn vị; pan/zoom; entity line, polyline, arc, circle, text; grid/snap cơ bản; spatial index; Drawing Model nền; chạy SPK-001/002 (M06.0).
- **Prerequisites:** M02; kết quả SPK-001, SPK-002 được xem xét.
- **Dependencies:** M02, SPK-001, SPK-002.
- **Work Packages:** WP6.0 SPK-001/002; WP6.1 hệ tọa độ/đơn vị; WP6.2 scene/view/viewport; WP6.3 entity nguyên thủy; WP6.4 snap/grid; WP6.5 Drawing Model schema; WP6.6 benchmark.
- **Deliverables:** 2D Engine v1; Drawing Model v1; báo cáo SPK-001/002; báo cáo benchmark.
- **Acceptance Criteria:** Hình chuẩn lưu và nạp lại đúng toạ độ; REQ-NFR-001 (ngưỡng sau SPK-002); Drawing Model không ghi vào Engineering Model.
- **Test Strategy:** Unit hình học; pytest-qt; benchmark hiệu năng.
- **Exit Criteria:** Báo cáo spike + benchmark + DoD chung.
- **Risks:** RSK-008, RSK-007.
- **Complexity:** High.
- **Open Decisions:** OD-010 (máy tham chiếu), OD-015.

### M07 — Symbol & Annotation

- **Objective:** Symbol, text, dimension, layer và liên kết symbol với device.
- **Scope:** SymbolDef/SymbolInstance; khái niệm block; text style; dimension; Layer Manager; liên kết pin symbol ↔ endpoint; dữ liệu mapping layer/symbol (mức mô hình).
- **Prerequisites:** M06, M03.
- **Dependencies:** M06, M03.
- **Work Packages:** WP7.1 symbol model; WP7.2 text/dimension; WP7.3 Layer Manager; WP7.4 liên kết symbol↔device; WP7.5 symbol library v0 (SC-13).
- **Deliverables:** Symbol Engine v1; Layer Manager; symbol library v0 (UNVERIFIED).
- **Acceptance Criteria:** REQ-FR-014; symbol đổi → mọi instance cập nhật; symbol chưa xác minh mang nhãn UNVERIFIED.
- **Test Strategy:** Unit; pytest-qt.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-018, RSK-004 (mapping về sau).
- **Complexity:** Medium.
- **Open Decisions:** OD-004, OD-005.

### M08 — Drawing Editing & Routing

- **Objective:** Soạn thảo bản vẽ đầy đủ, routing và cập nhật bản vẽ có kiểm soát.
- **Scope:** Chọn, di chuyển, copy, quay, xóa; routing wire trên bản vẽ; tạo connection qua ConnectivityService; undo/redo; quy trình đồng bộ Engineering→Drawing.
- **Prerequisites:** M07, M04.
- **Dependencies:** M07, M04.
- **Work Packages:** WP8.1 công cụ edit; WP8.2 selection/snap; WP8.3 routing; WP8.4 command stack undo/redo; WP8.5 cập nhật bản vẽ có kiểm soát (REQ-FR-015); WP8.6 đánh giá khả dụng.
- **Deliverables:** Drawing Editor v1; routing v1; báo cáo khả dụng.
- **Acceptance Criteria:** REQ-FR-013, FR-015, ENG-002; undo/redo ≥100 bước; di chuyển symbol không đổi graph (so sánh).
- **Test Strategy:** Unit; pytest-qt; test trạng thái undo; so graph.
- **Exit Criteria:** Test evidence + báo cáo khả dụng + DoD chung.
- **Risks:** RSK-003, RSK-008, RSK-016.
- **Complexity:** Very High.
- **Open Decisions:** OD-017 (mức tự động của routing).

### M09.1 — Data Exchange

- **Objective:** Import/export dữ liệu bảng và dữ liệu có cấu trúc an toàn.
- **Scope:** Pipeline import 10 bước; export XLSX/CSV/JSON/YAML; template; round-trip; Import Report.
- **Prerequisites:** M02–M05.
- **Dependencies:** M02, M03, M04, M05.
- **Work Packages:** WP9.1.1 format detection và mapping; WP9.1.2 validation; WP9.1.3 transaction/rollback; WP9.1.4 export adapter dữ liệu; WP9.1.5 fixture thật (M09.1.F).
- **Deliverables:** Import Framework v1; Data Adapters v1; template; fixtures FX-XLS, FX-JSON.
- **Acceptance Criteria:** REQ-IMP-001..005, IMP-007; adapter 9.7.8, 9.7.9; round-trip không mất trường.
- **Test Strategy:** Unit; component; fixture đúng/sai; test rollback.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-010, RSK-002.
- **Complexity:** Medium.
- **Open Decisions:** OD-012, OD-014.

### M09.2 — DXF Export

- **Objective:** Sinh DXF mở đúng ở AutoCAD mục tiêu, nội dung được bảo toàn.
- **Scope:** DXF Adapter; Symbol/Block Mapping; Layer Mapping; Unit/Coordinate Conversion; kiểm tra L2–L4.
- **Prerequisites:** M06–M08; quyền dùng AutoCAD mục tiêu cho L3, L4 (OD-001).
- **Dependencies:** M06, M07, M08, SPK-003.
- **Work Packages:** WP9.2.1 SPK-003; WP9.2.2 adapter và mapping; WP9.2.3 fixture FX-DXF-01..05; WP9.2.4 kiểm tra cấu trúc; WP9.2.5 kiểm tra mở bằng AutoCAD, biên bản.
- **Deliverables:** DXF Adapter v1; mapping cho profile đầu tiên; Test Report CAD.
- **Acceptance Criteria:** REQ-CAD-001..005, CAD-011 (theo 9.7.1); 5/5 fixture L2; FX-01..03 L3 và L4.
- **Test Strategy:** Unit mapping; golden file; kiểm tra thủ công có biên bản trên AutoCAD mục tiêu.
- **Exit Criteria:** Không COMPLETE nếu chưa có bằng chứng L3; nếu chưa có AutoCAD thì phase dừng ở “L2 PASSED, L3 NOT\_VERIFIED” và ghi Known Issue.
- **Risks:** RSK-005, RSK-004.
- **Complexity:** High.
- **Open Decisions:** OD-001, OD-008.

### M09.3 — SVG/PDF Export

- **Objective:** Đầu ra tài liệu vector và in ấn.
- **Scope:** SVG Adapter, PDF Adapter, PNG preview, khung tên/title block, Report Viewer cơ bản.
- **Prerequisites:** M07, M08.
- **Dependencies:** M07, M08.
- **Work Packages:** WP9.3.1 SVG; WP9.3.2 PDF + title block; WP9.3.3 PNG preview; WP9.3.4 test in thử.
- **Deliverables:** SVG/PDF/PNG adapter v1; fixtures FX-PDF.
- **Acceptance Criteria:** Theo 9.7.6, 9.7.7; in 1:1 đo đúng kích thước.
- **Test Strategy:** Unit; kiểm tra bằng bộ đọc độc lập; in thử.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-004 (font, tỉ lệ).
- **Complexity:** Medium.
- **Open Decisions:** Khổ giấy và mẫu khung tên (OD-004).

### M09.4 — Export Profile & Validation

- **Objective:** Hoàn thiện subsystem export: profile, validation, báo cáo, package.
- **Scope:** Export Orchestrator, Profile Manager, Adapter Registry, Pre-export Validation, Export Report, Export History, Package Builder, Manifest Generator.
- **Prerequisites:** M09.1–M09.3.
- **Dependencies:** M09.1, M09.2, M09.3.
- **Work Packages:** WP9.4.1 Orchestrator + Registry; WP9.4.2 Profile versioning; WP9.4.3 Pre-export validation; WP9.4.4 Export Report + History; WP9.4.5 Package Builder + Manifest; WP9.4.6 adapter giả lập kiểm ADR-014.
- **Deliverables:** Export Engine v1; Export Center UI; test report.
- **Acceptance Criteria:** REQ-EXP-001..010, REQ-UI-004, REQ-SEC-004, 006; manifest đủ trường; checksum khớp.
- **Test Strategy:** Component; integration; test hỏng package.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-004, RSK-013.
- **Complexity:** High.
- **Open Decisions:** OD-013.

### M09.5 — DWG Technical Spike

- **Objective:** Chọn chiến lược DWG dựa trên bằng chứng, không cam kết hỗ trợ trước.
- **Scope:** Đánh giá phương án A–D (ADR-010), license, chi phí, phân phối, chất lượng chuyển đổi trên fixture, tác động đóng gói.
- **Prerequisites:** M09.2; AutoCAD mục tiêu.
- **Dependencies:** M09.2.
- **Work Packages:** WP9.5.1 khảo sát SDK/giải pháp; WP9.5.2 phân tích license/chi phí/phân phối; WP9.5.3 thử chuyển đổi trên FX-DXF; WP9.5.4 báo cáo và đề xuất ADR-010.
- **Deliverables:** SPK-004 Report; bảng so sánh A–D; ADR-010 cập nhật.
- **Acceptance Criteria:** Báo cáo nêu rõ điều kiện license/chi phí/phân phối và kết quả mở file bằng AutoCAD mục tiêu; không tích hợp SDK vào sản phẩm nếu chưa được phê duyệt.
- **Test Strategy:** Thử nghiệm có biên bản trên fixture.
- **Exit Criteria:** ADR-010 chuyển trạng thái (PROPOSED/ACCEPTED) hoặc ghi quyết định không hỗ trợ DWG kèm phê duyệt.
- **Risks:** RSK-006.
- **Complexity:** High.
- **Open Decisions:** OD-003, OD-008, OD-016.

### M10 — ECU Management

- **Objective:** Quản lý ECU, connector ECU, pin assignment và topology ECU mức logic.
- **Scope:** ECU database; gán tín hiệu vào pin; topology ECU; import danh sách ECU qua M09.1; EE Architecture mức cơ bản (AU-01).
- **Prerequisites:** M03, M04, M09.1.
- **Dependencies:** M03, M04, M09.1.
- **Work Packages:** WP10.1 ECU model; WP10.2 pin assignment + rule xung đột; WP10.3 EE Architecture cơ bản; WP10.4 UI ECU Manager; WP10.5 fixture ECU.
- **Deliverables:** ECU Manager v1; EE Architecture v0; fixtures FX-ECU.
- **Acceptance Criteria:** REQ-FR-007; pin gán trùng bị cảnh báo; import ECU không suy đoán pin thiếu.
- **Test Strategy:** Unit; component; fixture ECU thật.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-001, RSK-018.
- **Complexity:** Medium.
- **Open Decisions:** OD-004.

### M11 — LV/HV & Protection

- **Objective:** Mô hình phân phối nguồn và bảo vệ.
- **Scope:** Battery/nguồn, power net LV/HV, fuse/relay với terminal in/out, chuỗi bảo vệ, rule khi đủ dữ liệu (không tính toán tải đầy đủ theo chuẩn).
- **Prerequisites:** M10, M05.
- **Dependencies:** M10, M05.
- **Work Packages:** WP11.1 power model; WP11.2 fuse/relay; WP11.3 protection chain; WP11.4 rule LV/HV; WP11.5 fixture.
- **Deliverables:** Power & Protection v1; rule set RS-POWER v1.
- **Acceptance Criteria:** REQ-FR-006, REQ-ENG-008; wire dưới ngưỡng bảo vệ bị cảnh báo khi đủ dữ liệu.
- **Test Strategy:** Unit; component; fixture đúng/sai.
- **Exit Criteria:** Test evidence + DoD chung; rule HV chỉ dùng khi có nguồn tiêu chuẩn được xác nhận.
- **Risks:** RSK-001, RSK-002.
- **Complexity:** Medium.
- **Open Decisions:** OD-004.

### M12 — Network Architecture

- **Objective:** Mô hình topology CAN, LIN, Automotive Ethernet.
- **Scope:** Bus, node, gateway; rule cấu hình khi được khai báo; liên kết network node với ECU/pin.
- **Prerequisites:** M10.
- **Dependencies:** M10.
- **Work Packages:** WP12.1 bus/node/gateway; WP12.2 rule cơ bản; WP12.3 liên kết với pin vật lý; WP12.4 bản vẽ topology mạng.
- **Deliverables:** Network Architecture v1.
- **Acceptance Criteria:** REQ-FR-008; bus ≥3 node tạo được, rule báo thiếu cấu hình.
- **Test Strategy:** Unit; component.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-001.
- **Complexity:** Medium.
- **Open Decisions:** OD-014 (có cần import dữ liệu mạng chuyên dụng không).

### M13 — Harness Topology

- **Objective:** Topology harness: branch, splice, connector, clip, fixing point.
- **Scope:** Harness/Branch, gán wire vào branch, splice, clip, fixing, rule logic↔topology.
- **Prerequisites:** M05, M10, M11.
- **Dependencies:** M05, M10, M11.
- **Work Packages:** WP13.1 harness/branch; WP13.2 splice node; WP13.3 clip/fixing; WP13.4 gán wire→branch; WP13.5 rule đối chiếu logic↔topology; WP13.6 fixture FX-HAR.
- **Deliverables:** Harness Topology v1; rule set RS-HAR v1.
- **Acceptance Criteria:** REQ-FR-005, FR-009; wire không có route bị báo; topology đối chiếu khớp connectivity.
- **Test Strategy:** Unit; component; integration với Connectivity.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-003, RSK-011.
- **Complexity:** High.
- **Open Decisions:** OD-004.

### M14 — Harness Geometry

- **Objective:** Route 3D và chiều dài wire đáng tin cậy; 3D workspace lần đầu.
- **Scope:** Hình học branch, đường kính bundle, route, độ dài, 3D Workspace (picking, camera), xuất STEP thử cho harness (không phải M23.2).
- **Prerequisites:** M13; SPK-001 (dự kiến có kết quả ở M06.0), SPK-005, SPK-007.
- **Dependencies:** M13, SPK-001, SPK-005, SPK-007.
- **Work Packages:** WP14.0 SPK-005/007; WP14.1 Geometry Engine (OCC); WP14.2 route; WP14.3 tính chiều dài; WP14.4 3D Workspace; WP14.5 kiểm chứng với dữ liệu mẫu.
- **Deliverables:** Harness Geometry v1; 3D Workspace v1; báo cáo SPK-005/007.
- **Acceptance Criteria:** REQ-FR-010, REQ-UI-002, REQ-NFR-002 (ngưỡng sau spike); chiều dài khớp dữ liệu mẫu trong sai số đã chốt.
- **Test Strategy:** Unit hình học; so sánh dữ liệu mẫu; hiệu năng 3D.
- **Exit Criteria:** Test evidence + DoD chung; sai số được Product Owner chấp nhận.
- **Risks:** RSK-007, RSK-011, RSK-008.
- **Complexity:** Very High.
- **Open Decisions:** OD-002, OD-009, OD-015.

### M15 — Harness Drawing

- **Objective:** Bản vẽ harness 2D sinh từ topology và geometry.
- **Scope:** Layout harness (dạng formboard và sơ đồ), bảng chiều dài/connector trên bản vẽ, cập nhật có kiểm soát, xuất DXF/PDF; kiểm thử lại DXF với symbol harness.
- **Prerequisites:** M13, M14, M08, M09.2.
- **Dependencies:** M13, M14, M08, M09.2.
- **Work Packages:** WP15.1 layout; WP15.2 bảng/annotation; WP15.3 cập nhật khi topology đổi; WP15.4 xuất DXF/PDF; WP15.5 đánh giá khả dụng.
- **Deliverables:** Harness Drawing v1; fixtures FX-HDWG; Test Report CAD mở rộng.
- **Acceptance Criteria:** Chiều dài trên bản vẽ khớp Geometry Model; DXF harness đạt L2, L3, L4 trên AutoCAD mục tiêu.
- **Test Strategy:** Unit; integration; kiểm thử CAD có biên bản.
- **Exit Criteria:** Test evidence + báo cáo khả dụng + DoD chung.
- **Risks:** RSK-003, RSK-005, RSK-016.
- **Complexity:** High.
- **Open Decisions:** Quy ước bản vẽ harness của OEM (OD-004).

### M16 — Manufacturing Data Model

- **Objective:** Thực thể sản xuất và truy vết từ engineering đến sản xuất.
- **Scope:** ManufacturingItem, tham chiếu nguồn + revision, VerificationRecord, danh sách cơ bản (connector list, pin list, splice list).
- **Prerequisites:** M13, M14.
- **Dependencies:** M13, M14.
- **Work Packages:** WP16.1 entity sản xuất; WP16.2 traceability; WP16.3 VerificationRecord; WP16.4 sinh danh sách cơ bản.
- **Deliverables:** Manufacturing Data Model v1; danh sách connector/pin/splice.
- **Acceptance Criteria:** REQ-MFG-002 (phần danh sách), REQ-MFG-006, REQ-REV-002; truy ngược cut item→connection→revision.
- **Test Strategy:** Unit; component; test truy vết.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-012, RSK-013.
- **Complexity:** High.
- **Open Decisions:** OD-006.

### M17 — Wire Processing Data

- **Objective:** Dữ liệu cắt, tuốt, bấm, connector/terminal/seal.
- **Scope:** Cut list, processing list, terminal/crimp list, protection list; đầu xử lý wire; dữ liệu từ thư viện.
- **Prerequisites:** M16.
- **Dependencies:** M16, M14.
- **Work Packages:** WP17.1 cut list; WP17.2 processing (strip, seal); WP17.3 terminal/crimp; WP17.4 protection list; WP17.5 rà soát với kỹ sư sản xuất.
- **Deliverables:** Wire Processing Data v1; XLSX/CSV lists.
- **Acceptance Criteria:** REQ-MFG-001, MFG-002; danh sách khớp DB; review của kỹ sư sản xuất.
- **Test Strategy:** Unit; component; review.
- **Exit Criteria:** Test evidence + DoD chung; trạng thái NOT\_VERIFIED cho mức sản xuất.
- **Risks:** RSK-012, RSK-018.
- **Complexity:** Medium.
- **Open Decisions:** OD-005, OD-006.

### M18 — Harness BOM & Instructions

- **Objective:** Gói sản xuất harness đầy đủ.
- **Scope:** BOM, assembly instruction, inspection report, tích hợp vào Project Package thư mục Manufacturing.
- **Prerequisites:** M17, M15, M09.3.
- **Dependencies:** M17, M15, M09.3.
- **Work Packages:** WP18.1 BOM; WP18.2 assembly instruction; WP18.3 inspection; WP18.4 package tích hợp; WP18.5 review xưởng.
- **Deliverables:** Harness Production Package v1.
- **Acceptance Criteria:** REQ-FR-017, REQ-MFG-003; package đầy đủ theo manifest; review nội dung do kỹ sư sản xuất.
- **Test Strategy:** Integration; end-to-end trên fixture harness; review.
- **Exit Criteria:** Test evidence + DoD chung; mức L5 chỉ khi có xác nhận từ xưởng.
- **Risks:** RSK-012.
- **Complexity:** Medium.
- **Open Decisions:** OD-006.

### M19 — Machine & CAD Adapters

- **Objective:** Export theo máy cụ thể và mở rộng adapter CAD (bao gồm DWG nếu ADR-010 cho phép).
- **Scope:** Adapter máy cắt/crimp cụ thể, DWG adapter theo chiến lược đã duyệt, adapter CAD khác nếu có yêu cầu.
- **Prerequisites:** Máy đích và định dạng được xác định (OD-006); ADR-010 đã quyết định.
- **Dependencies:** M17, M09.4, M09.5.
- **Work Packages:** WP19.1 đặc tả định dạng máy; WP19.2 machine adapter; WP19.3 DWG adapter; WP19.4 kiểm thử trên máy thật.
- **Deliverables:** Adapter theo máy; DWG Adapter (nếu chọn); Test Report.
- **Acceptance Criteria:** Mỗi adapter đạt L2 và L3; adapter máy chạy thử trên máy đích đạt yêu cầu mẫu (mức L5); DWG theo 9.7.2.
- **Test Strategy:** Fixture; chạy thử trên máy; kiểm tra có biên bản.
- **Exit Criteria:** Không bắt đầu phase khi OD-006 chưa đóng; DoD chung.
- **Risks:** RSK-006, RSK-012.
- **Complexity:** Very High (OPEN, phụ thuộc dữ liệu máy).
- **Open Decisions:** OD-003, OD-006, OD-008, OD-016.

### M20 — Industrial Schematic

- **Objective:** Thiết kế sơ đồ điện công nghiệp trên nền Shared Core, chứng minh schema dùng chung đúng cho Industrial.
- **Scope:** Mạch lực và mạch điều khi, thiết bị bảo vệ, motor/drive, tham chiếu chéo, sheet, bản vẽ sơ đồ, xuất DXF/PDF/SVG; review schema Shared Core.
- **Prerequisites:** M04, M08, M09.2.
- **Dependencies:** M04, M08, M09.2.
- **Work Packages:** WP20.0 review schema (RSK-001, RSK-015); WP20.1 symbol Industrial; WP20.2 mạch lực/điều khi; WP20.3 cross-reference; WP20.4 rule Industrial; WP20.5 export schematic.
- **Deliverables:** Industrial Schematic v1; rule set RS-IND v1; fixtures FX-SCH.
- **Acceptance Criteria:** REQ-ENG-006 trên fixture tủ mở rộng; sơ đồ xuất DXF đạt L2, L3, L4.
- **Test Strategy:** Unit; integration; kiểm thử CAD có biên bản.
- **Exit Criteria:** Test evidence + DoD chung; nếu schema cần đổi thì có Change Request và migration đã kiểm thử.
- **Risks:** RSK-001, RSK-015, RSK-018.
- **Complexity:** High.
- **Open Decisions:** OD-004, OD-005.

### M21 — PLC & Terminal Engineering

- **Objective:** PLC IO và terminal plan nhất quán với connectivity.
- **Scope:** PLC module, IO channel, field device, terminal strip, jumper, terminal plan, wire list, cable list, import IO list.
- **Prerequisites:** M20, M09.1.
- **Dependencies:** M20, M09.1.
- **Work Packages:** WP21.1 PLC/IO model; WP21.2 mapping channel↔field device↔terminal; WP21.3 terminal strip/plan; WP21.4 wire list, cable list; WP21.5 import IO list.
- **Deliverables:** PLC & Terminal Engineering v1; terminal plan, wire list, cable list.
- **Acceptance Criteria:** REQ-FR-011, REQ-MFG-004 (phần danh sách); mỗi terminal xuất hiện đúng một lần.
- **Test Strategy:** Unit; component; fixture IO thật.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-010, RSK-002.
- **Complexity:** Medium.
- **Open Decisions:** OD-014.

### M22 — Cabinet 2D

- **Objective:** Dữ liệu tủ và bản vẽ panel layout 2D.
- **Scope:** Cabinet/Enclosure/Backplate/Rail/Duct, đặt thiết bị 2D, khoảng cách cơ bản, bản vẽ panel, xuất DXF/PDF/SVG.
- **Prerequisites:** M20, M21, M08.
- **Dependencies:** M20, M21, M08.
- **Work Packages:** WP22.1 Cabinet Manager; WP22.2 đặt thiết bị 2D; WP22.3 rule khoảng cách; WP22.4 bản vẽ panel; WP22.5 export.
- **Deliverables:** Cabinet 2D v1; fixtures FX-CAB2D.
- **Acceptance Criteria:** Thiết bị nằm trong backplate; chồng lấn 2D được báo; DXF panel đạt L2, L3, L4.
- **Test Strategy:** Unit hình học (Shapely); integration; kiểm thử CAD.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-018, RSK-005.
- **Complexity:** High.
- **Open Decisions:** OD-005.

### M23.1 — Cabinet 3D

- **Objective:** Mô hình 3D tủ với clearance và collision.
- **Scope:** Enclosure, backplate, rail, duct, đặt thiết bị 3D, clearance/collision, 3D Workspace cho tủ.
- **Prerequisites:** M22; SPK-001.
- **Dependencies:** M22, SPK-001.
- **Work Packages:** WP23.1.1 model 3D thiết bị (envelope); WP23.1.2 đặt và ràng buộc; WP23.1.3 collision/clearance; WP23.1.4 3D Workspace; WP23.1.5 đồng bộ 2D↔3D.
- **Deliverables:** Cabinet 3D v1.
- **Acceptance Criteria:** REQ-FR-012; collision đúng trên bộ mẫu; REQ-NFR-002 (ngưỡng sau spike).
- **Test Strategy:** Unit hình học 3D; integration; hiệu năng.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-007, RSK-008, RSK-003.
- **Complexity:** Very High.
- **Open Decisions:** OD-002, OD-015.

### M23.2 — 3D Export

- **Objective:** Xuất STEP, IGES, GLB và xác minh bằng phần mềm ngoài.
- **Scope:** Adapter STEP/IGES/GLB; fixture; kiểm thử import vào CAD 3D đích; kiểm tra GLB.
- **Prerequisites:** M23.1; SPK-005.
- **Dependencies:** M23.1, SPK-005.
- **Work Packages:** WP23.2.1 STEP; WP23.2.2 IGES; WP23.2.3 GLB; WP23.2.4 kiểm thử ngoài; WP23.2.5 tích hợp package.
- **Deliverables:** 3D Adapters v1; Test Report 3D.
- **Acceptance Criteria:** Theo 9.7.3–9.7.5; STEP đạt L3, L4 trên CAD 3D đã chọn.
- **Test Strategy:** Fixture; kiểm thử thủ công có biên bản trên CAD 3D đích.
- **Exit Criteria:** Không COMPLETE nếu chưa có CAD 3D đích; ghi Known Issue.
- **Risks:** RSK-009, RSK-007.
- **Complexity:** High.
- **Open Decisions:** OD-002, OD-009.

### M23.3 — Cabinet Manufacturing

- **Objective:** Gói sản xuất tủ điện.
- **Scope:** Drilling plan, DIN rail/duct cutting list, label list, device BOM, assembly instruction, tích hợp package.
- **Prerequisites:** M23.1, M21, M22.
- **Dependencies:** M23.1, M21, M22.
- **Work Packages:** WP23.3.1 drilling; WP23.3.2 cut lists; WP23.3.3 label; WP23.3.4 BOM; WP23.3.5 assembly instruction; WP23.3.6 review xưởng.
- **Deliverables:** Cabinet Production Package v1.
- **Acceptance Criteria:** REQ-MFG-004, MFG-005; tọa độ khoan khớp geometry; review do kỹ sư sản xuất.
- **Test Strategy:** Integration; end-to-end trên fixture tủ; review.
- **Exit Criteria:** Test evidence + DoD chung; L5 chỉ khi có xác nhận từ xưởng.
- **Risks:** RSK-012.
- **Complexity:** High.
- **Open Decisions:** OD-006.

### M24 — Revision & Integration

- **Objective:** Revision, khóa release và tích hợp đa domain.
- **Scope:** Snapshot/diff revision, release lock, project chứa cả hai domain, đồng bộ manifest/Export History, RTM đầy đủ, kiểm tra nhất quán CAD–Excel–database.
- **Prerequisites:** M18, M23.3.
- **Dependencies:** M18, M23.3.
- **Work Packages:** WP24.1 revision/diff; WP24.2 release lock; WP24.3 tích hợp cross-domain; WP24.4 RTM; WP24.5 kiểm tra nhất quán.
- **Deliverables:** Revision Engine v1; Integration Test Report; RTM.
- **Acceptance Criteria:** REQ-REV-001..005; project hai domain export package thành công; dữ liệu CAD, Excel và database khớp.
- **Test Strategy:** Integration; end-to-end; test truy vết.
- **Exit Criteria:** Test evidence + DoD chung.
- **Risks:** RSK-013, RSK-003.
- **Complexity:** High.
- **Open Decisions:** OD-013.

### M25 — QA & Release

- **Objective:** Xác nhận hệ thống, đóng gói và phát hành.
- **Scope:** End-to-end, hiệu năng, soak, đóng gói Windows (SPK-006), kiểm tra license, Release Acceptance Test, tài liệu, release checklist.
- **Prerequisites:** M24; SPK-006.
- **Dependencies:** M24, SPK-006.
- **Work Packages:** WP25.1 E2E; WP25.2 hiệu năng và soak; WP25.3 đóng gói và cài đặt; WP25.4 license audit; WP25.5 release checklist; WP25.6 đào tạo và tài liệu.
- **Deliverables:** Release candidate; Release Report; installer; tài liệu.
- **Acceptance Criteria:** REQ-NFR-005, NFR-008, SEC-007; toàn bộ MUST đạt PASSED có bằng chứng hoặc có Known Issue được chấp nhận; không blocker.
- **Test Strategy:** Release Acceptance Test (mục 21).
- **Exit Criteria:** Release checklist hoàn tất; chỉ gán PRODUCTION\_READY cho mục đã xác minh trên môi trường/quy trình đích.
- **Risks:** RSK-019, RSK-017.
- **Complexity:** High.
- **Open Decisions:** OD-007, OD-016.

## 19. Dependency Matrix

Bảng phụ thuộc từng phase ở mục 17 là nguồn chính. Mục này nêu các dependency cốt lõi bắt buộc, đồ thị phase và ma trận theo workstream.

### 19.1 Dependency cốt lõi (bắt buộc)

| ID | Dependency | Lý do | Phase trước → sau |
| --- | --- | --- | --- |
| DEP-01 | Engineering Model trước Drawing/Export | Bản vẽ và file export sinh từ dữ liệu gốc | M03–M05 → M06–M09 |
| DEP-02 | Connectivity Engine trước Wiring Diagram và Harness | Routing và topology cần endpoint đúng | M04 → M08, M13 |
| DEP-03 | 2D CAD trước DXF/DWG | Adapter cần Drawing Model | M06–M08 → M09.2, M09.5 |
| DEP-04 | Geometry Model trước STEP/IGES/GLB | Adapter 3D cần hình học | M14, M23.1 → M23.2 |
| DEP-05 | Manufacturing Data Model trước Manufacturing Package | Gói sản xuất cần thực thể truy vết | M16 → M17, M18, M23.3 |
| DEP-06 | Revision Model trước Release Package | Release cần snapshot và truy vết | M02 (prototype), M24 → M25 |
| DEP-07 | Export Profile & Validation trước Machine Adapters | Adapter máy dùng khung export chung | M09.4 → M19 |
| DEP-08 | SPK-001 trước khóa thiết kế 2D/3D | Rủi ro tích hợp Qt/OCC/VTK | SPK-001 → M06, M14, M23.1 |

### 19.2 Phase Dependency Graph (rút gọn)

```text
M00 -> M01 -> M02 -> M03 -> M04 -> M05 -> M09.1 -> M10 -> M11 -> M13 -> M14 -> M16 -> M17 -> M18 -> M24 -> M25
                |                 |                       \-> M12             \-> M15 ---^
                +-> M06 -> M07 --+-> M08 -> M09.2 -> M09.4 -> M19 (cần OD-006)
                                           |-> M09.3 ---> M18
                                           \-> M09.5 -> M19
                                  M04+M08+M09.2 -> M20 -> M21 -> M22 -> M23.1 -> M23.2
                                                                      \-> M23.3 --> M24
```

### 19.3 Ma trận theo workstream (X = hàng phụ thuộc cột)

| Workstream | WS-A Core Data M02–M05 | WS-B 2D CAD M06–M08 | WS-C Exchange M09.x | WS-D Automotive M10–M19 | WS-E Industrial M20–M23.3 | WS-F 3D M14, M23.x | WS-G Integration M24–M25 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| WS-A Core Data | – |  |  |  |  |  |  |
| WS-B 2D CAD | X | – |  |  |  |  |  |
| WS-C Exchange | X | X | – |  |  |  |  |
| WS-D Automotive | X | X (M15) | X | – |  | X (M14) |  |
| WS-E Industrial | X | X | X |  | – | X (M23.1) |  |
| WS-F 3D | X |  | X (M23.2) | X | X | – |  |
| WS-G Integration | X | X | X | X | X | X | – |

## 20. Critical Path

Chưa có dữ liệu nhân lực và thời lượng nên **không tính được critical path theo thời gian**. Dưới đây là đường dài nhất theo độ sâu phụ thuộc (số phase nối tiếp); khi có estimate (OD-011) cần tính lại theo thời lượng.

### 20.1 Đường tới hạn theo độ sâu phụ thuộc

M00 → M01 → M02 → M03 → M04 → M05 → M09.1 → M10 → M11 → M13 → M14 → M16 → M17 → M18 → M24 → M25 (16 phase).

Đường Industrial (M04 + M08 + M09.2 → M20 → M21 → M22 → M23.1 → M23.3 → M24) ngắn hơn nhiều phase, tức là có độ trễ phụ thuộc, nhưng baseline vẫn là Automotive first. M19 không nằm trên đường tới M24 theo roadmap; nếu cam kết xuất theo máy hoặc DWG cho release thì M19 trở thành gate bắt buộc trước M25 (OD-006).

### 20.2 Workstream có thể song song (không tạo dependency giả)

| Song song | Điều kiện | Rủi ro tích hợp cần quản lý |
| --- | --- | --- |
| M06–M08 (2D CAD) với M09.1 và M10–M12 | Cần xong M02 và M03; M10 không cần 2D | Chốt interface Engineering Model trước |
| M09.2 với M09.3 | Cùng Drawing Model | Mapping dùng chung |
| M09.5 (DWG spike) với M10+ | Cần M09.2 | Không chặn đường chính |
| M11 với M12 | Sau M10 | Chung bảng ECU/pin |
| M15 với M16–M17 | Sau M13, M14 | M15 cần M08/M09.2; M16 chỉ cần dữ liệu |
| M23.2 với M23.3 | Sau M23.1 | Cùng Geometry Model |
| Industrial (M20–M22) với Automotive (M13–M18) | Chỉ khi có đủ nhân lực (AS-03) và không làm trễ Automotive | Schema Shared Core đổi sẽ ảnh hưởng cả hai |

Không được coi là song song: M14 với M15 (M15 cần geometry); M19 với M09.4; M24 với M18/M23.3.

### 20.3 Integration Gates

| Gate | Sau phase | Điều kiện đi tiếp |
| --- | --- | --- |
| IG-01 Core Data Gate | M05 | Fixture xe và tủ nạp cùng schema; connectivity đúng; không có blocker schema |
| IG-02 First CAD Gate | M08 + M09.2 | Vẽ → DXF → mở AutoCAD mục tiêu (L3) có biên bản |
| IG-03 Export Engine Gate | M09.4 | Package + manifest + checksum đạt; adapter giả lập chạy |
| IG-04 Geometry Gate | M14 | Chiều dài khớp mẫu; 3D workspace ổn định; STEP thử đọc lại |
| IG-05 Automotive Package Gate | M18 | Package harness đầy đủ; review xưởng |
| IG-06 Industrial Package Gate | M23.2, M23.3 | STEP mở ở CAD 3D đích; package tủ đầy đủ |
| IG-07 Integration Gate | M24 | Revision, hai domain, nhất quán CAD–Excel–DB |
| IG-08 Release Gate | M25 | Release Acceptance Test và checklist hoàn tất |

Technical spikes đặt theo mục 10.6: SPK-001 và SPK-002 trước M06; SPK-003 đầu M09.2; SPK-004 ở M09.5; SPK-005 và SPK-007 đầu M14; SPK-006 sau SPK-001 và trước M25.

## 21. Verification & Validation Plan

Mọi nội dung dưới đây là kế hoạch kiểm thử; **chưa có bài kiểm thử nào được chạy**. Trạng thái hiện tại của mọi yêu cầu và test case là NOT\_IMPLEMENTED hoặc NOT\_VERIFIED.

### 21.1 Tám cấp kiểm thử

| Cấp | Phạm vi | Công cụ dự kiến | Bằng chứng |
| --- | --- | --- | --- |
| 1 Unit Test | Hàm, lớp, rule đơn lẻ | pytest | Báo cáo test, coverage |
| 2 Component Test | Một module với DB thật trong bộ nhớ/tệp tạm | pytest, pytest-qt | Báo cáo test |
| 3 Integration Test | Nhiều module (Connectivity→Drawing→Export) | pytest | Báo cáo + dữ liệu fixture |
| 4 Engineering Rule Validation | Rule kỹ thuật đúng/sai trên fixture có đáp án do kỹ sư xác nhận | pytest + review | Biên bản review rule |
| 5 CAD Interoperability Test | Mở/kiểm tra file ở phần mềm đích | AutoCAD, CAD 3D, trình xem (thủ công) | Biên bản kèm phiên bản ứng dụng, ảnh chụp/log |
| 6 Manufacturing Data Validation | Danh sách sản xuất đúng với mẫu thật | Review + chạy thử | Xác nhận của kỹ sư sản xuất |
| 7 End-to-End Test | Luồng đầy đủ từ nhập liệu đến package | pytest-qt + kịch bản thủ công | Báo cáo E2E |
| 8 Release Acceptance Test | Trên bộ cài, máy sạch, theo release checklist | Thủ công + tự động | Release Report |

### 21.2 Trạng thái xác minh và quy tắc dùng

| Trạng thái | Ý nghĩa | Điều kiện được dùng |
| --- | --- | --- |
| NOT\_IMPLEMENTED | Chưa hiện thực | Mặc định hiện tại cho mọi hạng mục |
| NOT\_VERIFIED | Đã hiện thực, chưa có bằng chứng | Sau khi code xong, trước khi test |
| FAILED | Test có bằng chứng không đạt | Có log/báo cáo lỗi |
| PASSED | Đạt test đã định nghĩa, có bằng chứng truy xuất được | Phải nêu cấp kiểm thử và mức L1–L4 nếu là file export |
| PRODUCTION\_READY | Đã xác minh trên môi trường hoặc quy trình sản xuất đích | Chỉ sau mục 16.3 |

### 21.3 Coverage target theo module (**đề xuất**, không phải kết quả thực tế)

| Nhóm module | Target line coverage đề xuất | Kết quả thực tế |
| --- | --- | --- |
| Data model, Connectivity, Validation, Revision (SC-01..05, 08, 09) | ≥90% | TBD, chưa đo |
| Import/Export logic, mapping, adapter (SC-10..12) | ≥85% | TBD, chưa đo |
| Domain module (AU, IN) | ≥80% | TBD, chưa đo |
| Geometry Engine, Drawing Engine (logic không GUI) | ≥80% | TBD, chưa đo |
| UI (luồng chính, pytest-qt) | ≥60% | TBD, chưa đo |

Coverage không thay thế test hành vi: mọi yêu cầu MUST phải có ít nhất một test case trên RTM (REQ-REV-004).

### 21.4 Quy tắc test case

- ID: TC-\<nhóm>-\<số> (ví dụ TC-CAD-001); mỗi test liên kết ít nhất một REQ.
- Fixture có ID (FX-...), ghi nguồn, phiên bản và đáp án kỳ vọng; fixture thật được làm sạch dữ liệu nhạy cảm.
- Test chạy trong CI không cần AutoCAD hay CAD 3D; test cần phần mềm đích là test thủ công có biên bản mẫu (phiên bản, ngày, người, kết quả, ảnh).
- Kết quả PASSED không được ghi nếu thiếu biên bản hoặc log.

## 22. CAD Interoperability Test Plan

Tất cả test dưới đây ở trạng thái NOT\_IMPLEMENTED. Không giả định đã có AutoCAD hoặc CAD 3D trên máy; môi trường đích chốt ở OD-001, OD-002.

| ID | Test | Format | Phương pháp | Tiêu chí đạt | Môi trường cần | Phase | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC-CAD-001 | DXF file structure validation | DXF | Audit + đọc lại bằng parser thứ hai | Không lỗi cấu trúc; đếm entity khớp | CI | M09.2 | NOT\_IMPLEMENTED |
| TC-CAD-002 | Open in target AutoCAD | DXF | Mở thủ công | Mở không lỗi/audit; không cần repair | AutoCAD mục tiêu | M09.2 | NOT\_IMPLEMENTED |
| TC-CAD-003 | Layer/linetype/lineweight | DXF | So với bảng mapping | 100% layer đúng tên, màu, linetype, lineweight | AutoCAD mục tiêu | M09.2 | NOT\_IMPLEMENTED |
| TC-CAD-004 | Symbol/block/attribute | DXF | Kiểm tra block, attribute, giá trị | Block tồn tại; attribute đủ và đúng giá trị | AutoCAD mục tiêu | M09.2 | NOT\_IMPLEMENTED |
| TC-CAD-005 | Text/dimension | DXF | So mắt + đo | Nội dung, chiều cao, font đúng; tiếng Việt đúng hoặc có cảnh báo | AutoCAD mục tiêu | M09.2 | NOT\_IMPLEMENTED |
| TC-CAD-006 | Units/scale/coordinate | DXF | Đo hình chuẩn | 100x100 mm đo đúng; gốc tọa độ đúng | AutoCAD mục tiêu | M09.2 | NOT\_IMPLEMENTED |
| TC-CAD-007 | DWG adapter verification | DWG | Mở + so entity với DXF cùng nguồn | Đạt L3 và L4; header đúng phiên bản | AutoCAD mục tiêu, SDK được chọn | M09.5, M19 | NOT\_IMPLEMENTED |
| TC-CAD-008 | STEP geometry validation | STEP | Đọc lại bằng OCC, kiểm tra shape | Shape hợp lệ; bbox/thể tích trong sai số | CI | M23.2 (thử sớm M14) | NOT\_IMPLEMENTED |
| TC-CAD-009 | STEP import in external 3D CAD | STEP | Import thủ công | Import không lỗi; kích thước đúng; assembly đúng | CAD 3D đã chọn | M23.2 | NOT\_IMPLEMENTED |
| TC-CAD-010 | IGES import | IGES | Import thủ công | Như TC-CAD-009, ghi hạn chế | CAD 3D đã chọn | M23.2 | NOT\_IMPLEMENTED |
| TC-CAD-011 | GLB visualization | GLB | Validator + xem trên viewer | Qua validator; hình dạng/màu đúng | Viewer đã chọn | M23.2 | NOT\_IMPLEMENTED |
| TC-CAD-012 | PDF/SVG fidelity | PDF, SVG | In 1:1 đo kích thước; xem trình duyệt | Sai lệch trong sai số in đã chốt; font đúng | Máy in, trình xem | M09.3 | NOT\_IMPLEMENTED |
| TC-PKG-001 | Project Package completeness | Package | So danh sách xem trước với file thực | Đủ file; không dư file ngoài danh sách | CI | M09.4 | NOT\_IMPLEMENTED |
| TC-PKG-002 | Manifest/checksum verification | Package | Tính lại checksum; sửa 1 byte | Checksum khớp; sửa byte bị phát hiện | CI | M09.4 | NOT\_IMPLEMENTED |
| TC-REV-001 | Revision traceability | Package, DB | Truy vết file→revision→đối tượng | Mọi file truy vết được | CI | M24 | NOT\_IMPLEMENTED |
| TC-DAT-001 | Consistency CAD–Excel–database | DXF, XLSX, DB | So số lượng và giá trị chéo | 100% mục khớp trên fixture | AutoCAD mục tiêu, Excel | M24 | NOT\_IMPLEMENTED |
| TC-XLS-001 | Excel round-trip | XLSX | Xuất→import | Dữ liệu tương đương; Excel mở không cảnh báo | Excel | M09.1 | NOT\_IMPLEMENTED |
| TC-JSN-001 | JSON/YAML schema | JSON, YAML | Validate schema + round-trip | Qua schema; không mất trường | CI | M09.1 | NOT\_IMPLEMENTED |

## 23. Risk Register

Giá trị Probability và Impact là đánh giá ban đầu của người lập kế hoạch (PROPOSAL), sẽ cập nhật ở mỗi phase report. Quy ước Severity: quy điểm Low=1, Medium=2, High=3, nhân Probability với Impact; ≥9 = Critical, 6 = High, 3–4 = Medium, ≤2 = Low. Owner là vai trò, chưa gán người.

| ID | Mô tả rủi ro | Prob. | Impact | Severity | Mitigation | Detection | Owner Role | Trigger | Contingency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| RSK-001 | Engineering schema không đáp ứng cả Automotive và Industrial | Medium | High | High | Fixture hai domain nạp cùng schema từ M03; review schema đầu M20 | Test REQ-ENG-006; review schema | Chief Architect | Phải thêm bảng riêng cho Industrial để biểu diễn đối tượng chung | Change Request + migration; tách lớp mở rộng có kiểm soát |
| RSK-002 | Connectivity graph sai hoặc thiếu endpoint | Medium | High | High | Endpoint ID ổn định; ràng buộc DB; golden fixture; property test | Validation, so graph với golden | Domain Lead | Connection đến thiết bị không truy vết được pin | Dừng phát hành dữ liệu liên quan; sửa model, chạy lại fixture |
| RSK-003 | Logical/physical model bị trộn lẫn | Medium | High | High | ADR-004; rule đối chiếu; cấm bảng drawing giữ ngữ nghĩa connectivity | Test REQ-ENG-002; review schema | Chief Architect | Di chuyển symbol làm đổi connection | Refactor; khóa ghi trực tiếp từ Drawing |
| RSK-004 | CAD export mất thông tin | High | High | Critical | Export Model + mapping tường minh; Export Report liệt kê không hỗ trợ; test L4 | TC-DAT-001; so sánh DB | CAD Lead | Entity xuất ra ít hơn DB mà không có cảnh báo | Bổ sung mapping; chặn export loại đối tượng đó |
| RSK-005 | DXF mở được nhưng sai layer/scale/text | High | Medium | High | SPK-003; fixture đo chuẩn; kiểm tra thủ công trên AutoCAD | TC-CAD-002..006 | CAD Lead | Lệch kích thước hoặc font trên AutoCAD mục tiêu | Chỉnh mapping; fallback font được báo cáo |
| RSK-006 | DWG SDK/license/deployment dependency | High | Medium | High | Spike M09.5; ADR-010 DEFERRED; không chọn SDK trước phân tích | SPK-004; license audit | Product Owner | SDK có license không phân phối được | Phương án C/D: người dùng chuyển bằng AutoCAD, hoặc không hỗ trợ DWG |
| RSK-007 | Tích hợp Qt/Open CASCADE/VTK | High | High | Critical | SPK-001 sớm; đánh giá binding; tách Geometry Engine khỏi UI | SPK-001 report; pytest-qt | Chief Architect | Crash event loop, rò bộ nhớ, không picking được | Change Request: đổi cách nhúng viewport, hoặc process riêng (vẫn trong monolith) |
| RSK-008 | Hiệu năng CAD với project lớn | Medium | High | High | Benchmark SPK-002; spatial index; lazy load | Benchmark mỗi phase | CAD Lead | Dưới ngưỡng fps/thời gian mở | Tối ưu, LOD, giới hạn sheet; xem xét Change Request |
| RSK-009 | STEP geometry không tương thích phần mềm đích | Medium | Medium | Medium | SPK-005; fixture đơn giản trước; chọn AP rõ | TC-CAD-008, 009 | CAD Lead | Import lỗi hoặc sai kích thước | Đổi biểu diễn (ví dụ sweep sang solid đơn giản), ghi hạn chế |
| RSK-010 | Import Excel không nhất quán; rule validation quá chặt hoặc quá lỏng | High | Medium | High | Template cố định; preview; rollback; UNKNOWN thay vì suy đoán | Import Report; test fixture sai | Domain Lead | Tỷ lệ dòng lỗi cao từ dữ liệu thật | Import theo lô, trình hướng dẫn sửa nguồn |
| RSK-011 | Harness routing và tính chiều dài sai | Medium | High | High | SPK-007; so dữ liệu mẫu; sai số chốt với PO | TC chiều dài; review xưởng | Domain Lead | Lệch chiều dài so với mẫu vượt ngưỡng | Đánh dấu chiều dài NOT\_VERIFIED; cho nhập tay có cảnh báo |
| RSK-012 | Manufacturing output chưa phù hợp máy/quy trình đích | High | High | Critical | Khảo sát máy sớm (OD-006); L5 chỉ sau chạy thử | Review xưởng; chạy thử | Manufacturing Engineer | Xưởng từ chối dữ liệu | Chỉnh định dạng; giữ đầu ra chung (XLSX/CSV) làm đường dự phòng |
| RSK-013 | Revision và traceability thiếu hoặc sai | Medium | High | High | ADR-013; prototype ở M02; RTM | TC-REV-001; audit RTM | QA Lead | File export không truy được về revision | Bổ sung snapshot, tái tạo lịch sử từ log |
| RSK-014 | Ranh giới module xói mòn trong monolith | Medium | Medium | Medium | Kiểm tra phụ thuộc tự động; review kiến trúc | CI dependency check | Chief Architect | Import chéo domain vượt quy tắc | Refactor định kỳ theo phase |
| RSK-015 | Industrial đến muộn; schema thiên về Automotive | Medium | Medium | Medium | Review schema tại IG-01 và đầu M20; fixture tủ từ M03 | IG-01, M20 | Product Owner | Phát hiện khái niệm Industrial không biểu diễn được | Change Request schema; điều chỉnh thứ tự |
| RSK-016 | UI quá phức tạp | Medium | Medium | Medium | Ribbon theo domain; đánh giá khả dụng ở M08, M15, M23.1 | Phản hồi người dùng | UX Lead | Người dùng không hoàn thành tác vụ chuẩn | Đơn giản hóa luồng, ẩn tính năng nâng cao |
| RSK-017 | Scope creep | High | High | Critical | Change Request; baseline khóa; Out of Scope rõ | Số CR; phase report | Project Manager | Yêu cầu mới ngoài baseline không qua CR | Từ chối/hoãn sang Future Extension |
| RSK-018 | Thư viện symbol/device thiếu dữ liệu xác minh | High | Medium | High | Nhãn UNVERIFIED; nguồn dữ liệu rõ; review thư viện | Library report | Domain Lead | Part thiếu kích thước/pin | Nhập tay có duyệt; không dùng cho sản xuất khi chưa xác minh |
| RSK-019 | Đóng gói và triển khai Windows (Qt/OCC/VTK) | Medium | High | High | SPK-006; thử sớm trên máy sạch | Build + cài thử | Release Manager | Bộ cài lỗi trên máy sạch | Đổi công cụ đóng gói; giảm phụ thuộc |
| RSK-020 | SQLite/migration lỗi hoặc hỏng file | Low | High | Medium | Backup trước migration; integrity check; transaction | Test migration, hỏng file | Chief Architect | Migration lỗi trên fixture | Khôi phục từ backup; script sửa |

## 24. Governance and Change Management

### 24.1 Baseline và tài liệu quản trị

| Tài liệu | Mục đích | Vai trò sở hữu | Thời điểm |
| --- | --- | --- | --- |
| Project Baseline (tài liệu này, MSEES-PP-001) | Phạm vi, quyết định, roadmap | Product Owner | Phê duyệt ở First Execution Gate; chỉ đổi qua CR |
| ADR Log | Quyết định kiến trúc và trạng thái | Chief Architect | Mỗi quyết định quan trọng |
| Requirement Traceability Matrix | REQ ↔ ADR ↔ phase ↔ test ↔ kết quả | QA Lead | Cập nhật mỗi phase |
| Phase Report | Kết quả, bằng chứng, known issue | Phase Lead | Cuối mỗi phase |
| Technical Spike Report | Kết quả spike, đề xuất | Spike Owner | Cuối mỗi spike |
| Test Report | Kết quả test theo cấp | QA Lead | Mỗi lần chạy chính thức |
| Risk Register | Rủi ro | Project Manager | Xem lại mỗi phase |
| Change Request Log | Thay đổi baseline | Project Manager | Khi có CR |
| Release Checklist | Điều kiện phát hành | Release Manager | Mỗi release |

### 24.2 Requirement Traceability Matrix (cấu trúc)

Mỗi dòng: Requirement ID → ADR liên quan → Phase triển khai → Test case ID → Fixture → Kết quả gần nhất (trạng thái, ngày, link bằng chứng) → Known issue. Release không được phát hành nếu có yêu cầu MUST không có test case hoặc chưa PASSED mà không có Known Issue được chấp nhận.

### 24.3 Điều kiện đánh dấu phase COMPLETE

Phase chỉ COMPLETE khi đủ tất cả:

1. Deliverables tồn tại.
2. Acceptance Criteria được kiểm tra.
3. Test evidence truy xuất được.
4. Known issues đã ghi lại.
5. Không có blocker bị che giấu.
6. Phase Report đã tạo.

Phase có hạng mục phụ thuộc môi trường chưa có (ví dụ AutoCAD) được ghi PARTIAL kèm danh sách hạng mục NOT\_VERIFIED, không ghi COMPLETE.

### 24.4 Change Request

| Bước | Nội dung |
| --- | --- |
| 1. Tạo CR | ID CR-xxx, mô tả, lý do, người đề xuất |
| 2. Phân tích tác động | Phạm vi, kiến trúc/ADR, requirement, phase, rủi ro, test, ngân sách (TBD) |
| 3. Phê duyệt | Product Owner và Chief Architect; thay đổi quyết định ở mục 5 cần ADR mới |
| 4. Cập nhật baseline | Cập nhật tài liệu, RTM, Risk Register; tăng phiên bản baseline |
| 5. Thông báo | Ghi trong Phase Report kế tiếp |

Không thay đổi âm thầm: rủi ro của một quyết định baseline được ghi Risk Register kèm cách xác minh, chỉ đổi qua CR.

### 24.5 Revision policy

- Baseline tài liệu: phiên bản MAJOR.MINOR (ví dụ 0.1 DRAFT → 1.0 APPROVED); mỗi CR chấp nhận tăng MINOR.
- Project Revision (dữ liệu người dùng): snapshot có ID, không sửa sau khi release lock (ADR-013).
- Phiên bản phần mềm MS EES: đề xuất MAJOR.MINOR.PATCH (PROPOSAL, OD-013 liên quan định dạng file); phiên bản ghi vào manifest.
- Schema DB: version trên Alembic; migration có backup.

### 24.6 Phase Report, Spike Report, Test Report (nội dung tối thiểu)

| Loại | Nội dung tối thiểu |
| --- | --- |
| Phase Report | Mục tiêu, phạm vi đã làm/chưa làm, deliverables, bảng đối chiếu acceptance, test evidence, known issues, rủi ro mới, CR đã dùng, OD mở/đã đóng, trạng thái COMPLETE/PARTIAL |
| Technical Spike Report | Câu hỏi, cách thử, môi trường (phiên bản), dữ liệu, kết quả đo, kết luận PASSED/FAILED, đề xuất, ảnh hưởng ADR/Rủi ro |
| Test Report | Test case, môi trường, kết quả, log/ảnh, lỗi, liên kết REQ |

### 24.7 Known Issues và Blocker

Known Issue phải có ID, mức độ, requirement bị ảnh hưởng, cách tránh, người chấp nhận. Blocker là lỗi làm hỏng đúng đắn dữ liệu hoặc chặn yêu cầu MUST; không được đóng phase khi còn blocker. Không được hạ mức độ để đóng phase.

### 24.8 Definition of Done (chung cho mọi phase)

- Code (khi thực thi) qua lint, type-check, test; không giảm coverage so với target đã duyệt mà không có lý do.
- Yêu cầu của phase có test case và bằng chứng; RTM được cập nhật.
- ADR liên quan được cập nhật trạng thái.
- Risk Register và Open Decisions được rà soát.
- Phase Report được tạo và duyệt.
- Không có blocker; known issue ghi đầy đủ.
- Không dữ liệu chưa xác minh nào bị trình bày là đã xác minh.

## 25. Release Strategy

Mốc phát hành theo Integration Gate; **ngày phát hành TBD** (OD-011). Các bản dưới đây là PROPOSAL.

### 25.1 Các mức phát hành

| Mức | Sau gate | Nội dung | Đối tượng | Điều kiện |
| --- | --- | --- | --- | --- |
| R0 Internal Technical | IG-02 | Luồng vẽ → DXF → AutoCAD | Nội bộ | L3 PASSED có biên bản |
| R1 Automotive Beta | IG-05 | Domain Automotive đầy đủ + package | Người dùng thử Automotive | Review xưởng; known issue công khai |
| R2 Industrial Beta | IG-06 | Industrial + 3D export | Người dùng thử Industrial | STEP mở ở CAD 3D đích |
| R3 Release Candidate | IG-07 | Tích hợp hai domain, revision | Kiểm thử chấp nhận | Không blocker |
| R4 General Release | IG-08 | Release Acceptance Test hoàn tất | Người dùng mục tiêu | Release checklist đầy đủ |

### 25.2 Release Checklist

- [ ] Tất cả yêu cầu MUST có test case và bằng chứng trên RTM; không blocker.
- [ ] Known issues đã được chấp nhận và ghi trong Release Notes.
- [ ] Kiểm thử CAD Interoperability (mục 22) đạt trên AutoCAD và CAD 3D đã chốt; ghi rõ phiên bản.
- [ ] Project Package mẫu đạt completeness và checksum.
- [ ] Migration từ phiên bản trước kiểm tra trên fixture.
- [ ] Bộ cài chạy trên máy Windows sạch; gỡ cài sạch.
- [ ] License audit (PyQt6, Open CASCADE, VTK, SDK DWG nếu có) hoàn tất.
- [ ] Mức xác minh mỗi deliverable sản xuất ghi đúng (NOT\_VERIFIED/PASSED/PRODUCTION\_READY).
- [ ] Tài liệu người dùng và hướng dẫn cài đặt.
- [ ] Phase Report cuối và Release Report đã duyệt.

### 25.3 Rollback và hỗ trợ

Giữ bản cài trước đó; migration có backup tự động để quay lại dữ liệu; phạm vi hỗ trợ (phiên bản Windows, AutoCAD, CAD 3D) ghi trong Release Notes theo các môi trường đã thực sự kiểm thử.

## 26. Open Decisions

### 26.1 Danh sách Open Decisions

| ID | Quyết định còn mở | Cách xác minh/đóng | Chần trên (cần đóng trước) | Vai trò quyết định |
| --- | --- | --- | --- | --- |
| OD-001 | Phiên bản AutoCAD mục tiêu và quyền truy cập để kiểm thử | Khảo sát môi trường CAD người dùng/khách hàng | Trước M09.2 (nên sớm hơn, M01) | Product Owner |
| OD-002 | Phần mềm CAD 3D để kiểm thử STEP/IGES | Khảo sát, chọn ở technical validation | Trước M14 (thử sớm), bắt buộc trước M23.2 | Product Owner |
| OD-003 | SDK/giải pháp DWG (license, chi phí, phân phối) | SPK-004 | Kết thúc M09.5 | Product Owner + Chief Architect |
| OD-004 | Tiêu chuẩn/quy ước OEM (đặt tên, ký hiệu, bản vẽ harness) | Thu thập tài liệu OEM thật; không tự bịa | Trước M03 (tối thiểu), M10 | Domain Lead |
| OD-005 | Thư viện linh kiện thương mại và nguồn dữ liệu xác minh | Xác định nhà cung cấp, license dữ liệu | Trước M07, M17 | Product Owner |
| OD-006 | Máy cắt/crimp/CNC và định dạng máy mục tiêu | Khảo sát xưởng sản xuất | Trước M16 (khảo sát), bắt buộc trước M19 | Manufacturing Engineer |
| OD-007 | Giải pháp đóng gói Windows | SPK-006 | Trước M25 | Release Manager |
| OD-008 | Phiên bản DXF/DWG mục tiêu | Theo OD-001 | Trước M09.2 | CAD Lead |
| OD-009 | Application protocol STEP (ví dụ AP203/AP214/AP242) | SPK-005 theo CAD 3D đích | Trước M23.2 | CAD Lead |
| OD-010 | Nền tảng mục tiêu (phiên bản Windows) và cấu hình máy tham chiếu (GPU, RAM) | Khảo sát máy người dùng | Trước M00 kết thúc | Product Owner |
| OD-011 | Nhân lực, thời gian, ngân sách (để có estimate) | Phân bổ nguồn lực, ước lượng theo phase sau M01 | Trước First Execution Gate | Product Owner |
| OD-012 | CSV encoding/delimiter và phiên bản Excel mục tiêu | Khảo sát người dùng | Trước M09.1 | Domain Lead |
| OD-013 | Đuôi file project và định dạng phiên bản phần mềm | Review tại M01/M02 | Trước M02 | Chief Architect |
| OD-014 | Định dạng import bổ sung (DXF import, dữ liệu mạng, trao đổi harness chuyên dụng) | Khảo sát nhu cầu; chỉ đưa vào khi có specification | Trước M09.1 | Product Owner |
| OD-015 | Python binding cho Open CASCADE | SPK-001, SPK-005 | Trước M06 (khóa thiết kế 3D), bắt buộc trước M14 | Chief Architect |
| OD-016 | Mô hình phân phối/giấy phép sản phẩm (nội bộ hay thương mại); điều kiện license PyQt6, OCC, VTK, SDK DWG | Phân tích license với người có thẩm quyền pháp lý | Trước M00 kết thúc; bắt buộc trước M09.5 | Product Owner |
| OD-017 | Mức tự động của routing bản vẽ (thủ công, hỗ trợ, tự động) | Khảo sát quy trình kỹ sư | Trước M08 | Domain Lead |
| OD-018 | Ngôn ngữ giao diện và bản địa hóa (Việt/Anh) | Khảo sát người dùng | Trước M01 kết thúc | Product Owner |

### 26.2 Kết quả rà soát nhất quán (không đổi baseline)

Rà soát giữa Product Scope, Software Specification, Architecture và Roadmap cho thấy các điểm dưới đây. Tất cả được xử lý bằng đề xuất trong kế hoạch hoặc Open Decision, không sửa baseline mục 5 và không đảo thứ tự M00–M25.

| # | Phát hiện | Xử lý đề xuất | Tham chiếu |
| --- | --- | --- | --- |
| F1 | Qt/OCC/VTK chỉ bị thử từ M14, muộn so với M06 (nền 2D/3D) | Chạy SPK-001 ở M00.S/M06.0, trước khi khóa thiết kế | 10.6, 17.1, RSK-007 |
| F2 | Library Manager thuộc Shared Core nhưng không có phase riêng | Work package trong M03 và M07 | SC-13 |
| F3 | Roadmap có DWG spike (M09.5) khi chưa biết phiên bản AutoCAD | Khảo sát OD-001 sớm hơn M09.2 | OD-001, OD-008 |
| F4 | Revision (M24) đến muộn so với yêu cầu traceability từ Export | Prototype ở M02, gắn revision vào manifest từ M09.4 | ADR-013, REQ-REV-002 |
| F5 | Package Builder (M09.4) xuất hiện trước các thư mục Manufacturing/3D | Builder tạo thư mục theo nội dung thực, mở rộng theo phase | REQ-EXP-010 |
| F6 | Machine adapter (M19) phụ thuộc dữ liệu máy có thể đổi Manufacturing Data Model (M16) | Khảo sát máy OD-006 trước M16 | OD-006, RSK-012 |
| F7 | M19 không nằm trên đường tới M24 dù có thể là yêu cầu release | Quyết định có cam kết xuất theo máy/DWG cho release hay không | 20.1 |
| F8 | STEP chỉ xuất ở M23.2 nhưng geometry harness có từ M14 | Thử STEP sớm ở M14 (TC-CAD-008); triển khai chính thức ở M23.2 | SPK-005 |
| F9 | Pre-export Validation cần rule của nhiều domain | Rule bổ sung dần theo phase; khung ở M09.4 | ADR-012 |
| F10 | Import DXF không được gán phase | COULD, OD-014; chưa lên kế hoạch | REQ-IMP-006 |

### 26.3 Giả định cần xác nhận (từ mục 4.4)

AS-01 đến AS-05 được xác nhận cùng các OD tương ứng (AS-01→OD-010; AS-03→OD-011; AS-05→OD-001).

## 27. Recommended First Execution Gate

First Execution Gate (FEG-0) là cửa kiểm tra bắt buộc trước khi bắt đầu M00. **Chưa bắt đầu M00 hoặc bất kỳ phase triển khai nào.**

### 27.1 Điều kiện để mở FEG-0

- [ ] Product Owner duyệt tài liệu này (MSEES-PP-001) thành baseline 1.0; các ADR ACCEPTED được xác nhận.
- [ ] Đóng hoặc giao người phụ trách OD-010, OD-011, OD-016 (cần trước khi học ước lượng và chọn thư viện).
- [ ] Bắt đầu khảo sát OD-001 (AutoCAD), OD-004 (OEM), OD-006 (máy sản xuất), OD-002 (CAD 3D); không chờ đóng hết để bắt đầu M00.
- [ ] Gán vai trò Chief Architect, QA Lead, Domain Lead (Automotive và Industrial), CAD Lead, Project Manager.
- [ ] Xác định nguồn fixture thật (ECU list, harness mẫu, tủ mẫu) và quy tắc làm sạch dữ liệu (AS-04).
- [ ] Đồng ý quy ước trạng thái xác minh và DoD (mục 21.2, 24.8).

### 27.2 Phạm vi đề xuất của M00 sau FEG-0

M00 chỉ gồm kiểm kê môi trường, cấu trúc repo, quality baseline và template (mục 18). Chạy SPK-001 (M00.S) được lập lịch ngay sau M00 để có kết quả trước khi khóa thiết kế M06.

### 27.3 Tóm tắt các quyết định quan trọng

| Quyết định | Trạng thái |
| --- | --- |
| Baseline mục 5 (Automotive first, full harness/cabinet, 2D+3D, AutoCAD-first, Modular Monolith, SSoT, PyQt6, QGraphicsView, Open CASCADE, VTK/PyVista, SQLite+SQLAlchemy) | CONFIRMED, giữ nguyên |
| Kiến trúc ADR-001..009, 011 | ACCEPTED (ADR-006, 007 cần spike xác minh) |
| ADR-010 chiến lược DWG | DEFERRED; không chọn SDK |
| ADR-012..015 | PROPOSED |
| Roadmap M00–M25 | Giữ nguyên; đề xuất sub-phase cần CR |
| Thời lượng, nhân lực | TBD |

**Xác nhận:** Tài liệu này chỉ là kế hoạch. Chưa viết code, chưa tạo project hay giao diện, chưa cài package, chưa tạo repository, chưa bắt đầu M00, chưa tạo file CAD mẫu, và không có yêu cầu nào được chuyển sang PASSED.
