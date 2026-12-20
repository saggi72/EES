# MS EES – Project Plan v1.1 (redline)

| Trường | Giá trị |
|---|---|
| Document ID | MSEES-PP-001 |
| Phiên bản | **1.1 – REDLINE (CR-001)** |
| Trạng thái | PROPOSED — chờ phê duyệt CR-001 |
| Ngày lập redline | 2026-12-20 |
| Baseline gốc | `docs/baseline/MS EES - Project Plan tong the.md` (ghi 0.1 DRAFT/PROPOSED) |
| CR tham chiếu | CR-001 |

**Quy ước redline:**
- `[CR-001-ADD]` — nội dung mới thêm.
- `[CR-001-MOD]` — nội dung sửa; nội dung cũ giữ trong ~~strikethrough~~.
- `[CR-001-REPLACE]` — nội dung thay thế; nội dung cũ giữ trong ~~strikethrough~~.
- Mục không liệt kê trong redline = **giữ nguyên v1.0**.

## Redline Index

| Mục | Loại | Nội dung thay đổi | CR |
|---|---|---|---|
| §1 | MOD | Phiên bản 1.1, trạng thái, tài liệu liên quan | CR-001 |
| §2 | ADD | Năng lực mới trong Executive Summary | CR-001 |
| §3 | ADD | V10–V12 | CR-001 |
| §4.1 | ADD | Schematic Editor, JIG, File management, DXF import | CR-001 |
| §4.6 | ADD | OD-019..025 | CR-001 |
| §6 | ADD | Nhóm REQ SCH, WIRE, CADIMP, JIG, FILE, XLS, JSN | CR-001 |
| §7 | ADD | Bảng REQ mới (23 REQ) | CR-001 |
| §9.1 | ADD | DXF import (P0) | CR-001 |
| §10.4 | ADD | DXF Import Adapter, JIG View Builder | CR-001 |
| §10.5 | MOD | ezdxf cho DXF import + export | CR-001 |
| §10.6 | ADD | SPK-008, SPK-009 | CR-001 |
| §11 | ADD | ADR-016..020 (PROPOSED) | CR-001 |
| §12 | ADD | SC-14, SC-15, SC-16 | CR-001 |
| §13 | ADD | Wire/WireSegment/Cavity/ExternalRef/JigView/FileRecord | CR-001 |
| §14 | ADD | Schematic Editor, JIG view, File Manager | CR-001 |
| §15 | MOD | DXF import COULD → MUST | CR-001 |
| §17 | ADD | Sub-phase đề xuất | CR-001 |
| §18 | ADD | Scope bổ sung cho M05, M06–M08, M09.1, M09.2, M13–M15, M24 | CR-001 |
| §19 | ADD | DEP-09..11 | CR-001 |
| §20 | MOD | Ghi chú critical path | CR-001 |
| §21/§22 | ADD | TC mới | CR-001 |
| §23 | ADD | RSK-022..027 | CR-001 |
| §26 | ADD | OD-019..025 | CR-001 |
| §27 | ADD | Điều kiện CR-001 | CR-001 |

---

## §1 Cover / Document Control — [CR-001-MOD]

~~Phiên bản 0.1 – DRAFT~~ → **Phiên bản 1.1 – REDLINE (CR-001)**
~~Trạng thái PROPOSED – chờ review và phê duyệt baseline~~ → **PROPOSED — chờ phê duyệt CR-001**
Tài liệu liên quan: thêm `CR-001`, `CR-001-impact-matrix`, `CR-001-review`.

## §2 Executive Summary — [CR-001-ADD]

Bổ sung bullet: "CR-001 mở rộng phạm vi: Schematic Editor kéo thả, dữ liệu dây/pin Excel/JSON, nhập DXF, chế độ JIG, quản lý tệp — xem CR-001."

## §3 Product Vision — [CR-001-ADD]

| # | Năng lực mục tiêu | Ý nghĩa kiểm chứng được |
|---|---|---|
| V10 | Soạn sơ đồ kéo thả | Tạo sơ đồ trong project mới; layout không đổi connectivity |
| V11 | Dẫn xuất JIG | Chọn ECU → JIG view đúng tập connector/pin + nguồn |
| V12 | Quản lý tệp và truy vết | Mỗi tệp có vai trò, revision, trạng thái xác minh, log nhập/xuất |

## §4.1 In Scope — [CR-001-ADD]

| Domain | Hạng mục bổ sung |
|---|---|
| Shared | Schematic Editor (kéo thả), File Registry |
| Automotive | JIG view, DXF import cho sơ đồ harness |
| Import | DXF (nâng từ COULD lên MUST theo CR-001) |

## §4.6 Các phần chưa xác định (OPEN) — [CR-001-ADD]

Thêm OD-019..025 (chi tiết §26).

## §6 Software Specification — [CR-001-ADD]

Nhóm mới: SCH (Schematic), WIRE (dây/pin), CADIMP (nhập CAD/DXF), JIG, FILE (quản lý tệp), XLS (mở rộng), JSN (mở rộng).

## §7 Functional Requirements — [CR-001-ADD]

### 7.7 Schematic Editor (REQ-SCH)

| ID | Mô tả hành vi | Ưu tiên | Domain | Verif. | Acceptance Criteria |
|---|---|---|---|---|---|
| REQ-SCH-001 | Schematic Editor kéo thả symbol: ECU, connector, splice, fuse, mass, tham chiếu ECU khác | MUST | SH | T/D | Tạo sơ đồ trong project mới; kéo thả đủ 6 loại symbol; lưu/mở lại giữ layout |
| REQ-SCH-002 | Nối dây giữa pin/endpoint bằng thao tác kéo; chú thích dây và chân pin | MUST | SH | T/D | Nối hai pin tạo connection endpoint-based; chú thích lưu và hiển thị |
| REQ-SCH-003 | Tham chiếu sang ECU khác (cross-reference) | MUST | AU | T | Symbol tham chiếu hiển thị, truy vết được; không tạo connection ảo |
| REQ-SCH-004 | Di chuyển layout không đổi kết nối | MUST | SH | T | So sánh graph trước/sau di chuyển bằng nhau (mở rộng REQ-ENG-002) |
| REQ-SCH-005 | Layout giống PDF sơ đồ mẫu xuất từ CAD | SHOULD | SH | D | So sánh trực quan với mẫu — mẫu chưa có trong workspace → TBD |

### 7.8 Dây và pin (REQ-WIRE)

| ID | Mô tả hành vi | Ưu tiên | Domain | Verif. | Acceptance Criteria |
|---|---|---|---|---|---|
| REQ-WIRE-001 | Dây có: số dây, số đoạn (dạng `912/5`), tiết diện, màu, loại dây (ví dụ FLRY-A), tên hiển thị, đầu nối từ/tới | MUST | SH | T | Tạo dây đủ trường; thiếu trường bắt buộc bị validation chặn |
| REQ-WIRE-002 | Pin có: connector ID, mã pin, tên tín hiệu | MUST | SH | T | Pin record đủ trường; truy vết pin ↔ connection |
| REQ-WIRE-003 | Bảng pin và bảng dây nhập/xuất qua Excel và JSON | MUST | SH | T | Round-trip không mất trường (mở rộng 9.7.8/9.7.9) |
| REQ-WIRE-004 | Đọc số đoạn sau dấu `/` theo quy ước được chốt | SHOULD | SH | T | Parser theo OD-021; fixture có `912/5` |

### 7.9 Nhập từ CAD (REQ-CADIMP)

| ID | Mô tả hành vi | Ưu tiên | Domain | Verif. | Acceptance Criteria |
|---|---|---|---|---|---|
| REQ-CADIMP-001 | Nhập DXF (layer/block mapping khai báo) tạo dữ liệu sơ đồ/connectivity | MUST | SH | T | Fixture DXF import đúng mapping; entity ngoài mapping báo unsupported |
| REQ-CADIMP-002 | Import Report cho DXF (thành công/bỏ qua/lỗi theo dòng) | MUST | SH | T | Tổng dòng = thành công + bỏ qua + lỗi (mở rộng REQ-IMP-007) |
| REQ-CADIMP-003 | Thiếu dữ liệu → UNKNOWN, không suy đoán | MUST | SH | T | DXF thiếu pin/gauge → UNKNOWN + cảnh báo |

### 7.10 JIG (REQ-JIG)

| ID | Mô tả hành vi | Ưu tiên | Domain | Verif. | Acceptance Criteria |
|---|---|---|---|---|---|
| REQ-JIG-001 | Chọn ECU → dẫn xuất JIG view: connector/pin của ECU chọn + nguồn cần thiết (KL30, KL15, ACC, KL31, fuse) | MUST | AU | T | Fixture chọn 1 ECU → JIG view đúng tập connector/pin |
| REQ-JIG-002 | Net đi sang ECU không chọn → cổng breakout, tải giả, thiết bị mô phỏng | MUST | AU | T | Net ra ngoài được gắn breakout/load; báo cáo danh sách |
| REQ-JIG-003 | Layout JIG tự động hoặc thủ công | SHOULD | AU | D/T | Layout theo rule (OD-024) hoặc kéo thả; lưu được |
| REQ-JIG-004 | Kiểm tra dữ liệu JIG (pin gán hai lần, net không xác định) | MUST | AU | T | Rule báo lỗi trên fixture lỗi |
| REQ-JIG-005 | Lần theo net qua splice và connector nối giữa chừng | MUST | AU | T | Trace xuyên splice + inline connector khớp golden |

### 7.11 Quản lý tệp (REQ-FILE)

| ID | Mô tả hành vi | Ưu tiên | Domain | Verif. | Acceptance Criteria |
|---|---|---|---|---|---|
| REQ-FILE-001 | Danh sách tệp theo vai trò (sơ đồ, nhập, nhập từ CAD, xuất), định dạng, revision, trạng thái xác minh | MUST | SH | T | FileRecord đủ trường; truy vết theo revision |
| REQ-FILE-002 | Mỗi lần nhập/xuất ghi thời điểm, nguồn, kết quả kiểm tra | MUST | SH | T | Log record khớp thao tác thực |

### 7.12 Mở rộng Excel/JSON (REQ-XLS, REQ-JSN)

| ID | Mô tả hành vi | Ưu tiên | Domain | Verif. | Acceptance Criteria |
|---|---|---|---|---|---|
| REQ-XLS-001 | Mở rộng adapter XLSX/CSV: cột bảng dây/pin (số đoạn, loại dây, đầu nối từ/tới, connector ID, mã pin, tên tín hiệu) | MUST | SH | T | Round-trip Excel đủ cột mới |
| REQ-XLS-002 | Template Excel cho bảng dây/pin có header đơn vị và kiểu dữ liệu | MUST | SH | T | Template mở không cảnh báo; import đúng |
| REQ-JSN-001 | Mở rộng schema JSON/YAML: wire, wire_segment, pin, jig_view, file_record với `schema_version` | MUST | SH | T | JSON Schema validate; round-trip không mất trường |
| REQ-JSN-002 | Export tất định cho bảng dây/pin (thứ tự khóa xác định) | SHOULD | SH | T | Hai lần export cùng revision → checksum nội dung giống nhau |

## §9.1 Định dạng và ưu tiên — [CR-001-ADD]

| Nhóm | Định dạng | Mục đích | Ưu tiên | Phase đầu tiên |
|---|---|---|---|---|
| Import CAD | DXF | Nhập sơ đồ từ CAD | P0 (CR-001) | M09.1.DXF (đề xuất) |

## §10.4 Exchange Engine — [CR-001-ADD]

Thêm thành phần: **DXF Import Adapter** (parse DXF + mapping khai báo), **JIG View Builder** (dẫn xuất JIG view từ Engineering Model).

## §10.5 Stack định hướng — [CR-001-MOD]

~~DXF | ezdxf | PROPOSAL | SPK-003~~ → **DXF (export + import) | ezdxf | PROPOSAL | SPK-003, SPK-008**

## §10.6 Technical Spikes — [CR-001-ADD]

| ID | Nội dung kiểm chứng | Câu hỏi cần trả lời | Thời điểm đề xuất | Phase phụ thuộc |
|---|---|---|---|---|
| SPK-008 | DXF import: layer/block mapping, độ tin cậy trên fixture thật | Mapping nào bảo toàn nội dung? | Đầu M09.1.DXF | M09.1.DXF |
| SPK-009 | Hiệu năng Schematic Editor với sơ đồ lớn | Ngưỡng entity/fps thực tế? | Trước M08.S | M08.S |

## §11 Architecture Decision Records — [CR-001-ADD]

| ADR | Tiêu đề | Trạng thái |
|---|---|---|
| ADR-016 | Schematic Editor Architecture | PROPOSED |
| ADR-017 | DXF Import Strategy | PROPOSED |
| ADR-018 | JIG View Derivation | PROPOSED |
| ADR-019 | File Registry & Traceability | PROPOSED |
| ADR-020 | PDF as Import Source | PROPOSED |

- **ADR-016:** Context: cần soạn sơ đồ kéo thả. Decision đề xuất: module riêng SC-14 trên QGraphicsView, tái dùng SC-06. Alternatives: editor trong SC-06; thư viện ngoài. Risks: hiệu năng (RSK-026).
- **ADR-017:** Context: nhập DXF từ CAD nguồn. Decision đề xuất: ezdxf + mapping khai báo, unsupported báo rõ. Alternatives: thư viện khác; không import. Risks: RSK-022.
- **ADR-018:** Context: JIG view dẫn xuất. Decision đề xuất: lưu JigView + revision, dẫn xuất từ Engineering Model. Alternatives: không lưu; project riêng. Risks: RSK-025.
- **ADR-019:** Context: quản lý tệp. Decision đề xuất: bảng FileRecord trong DB + manifest export. Alternatives: manifest ngoài; cả hai. Risks: RSK-013.
- **ADR-020:** Context: PDF mẫu không có text layer. Decision đề xuất: không dùng PDF làm nguồn nhập chính. Alternatives: OCR; phân tích hình học. Risks: RSK-027.

## §12 Module Breakdown — [CR-001-ADD]

| Module | Responsibility | Depends on | Phase |
|---|---|---|---|
| SC-14 Schematic Editor | Soạn sơ đồ kéo thả, symbol, nối dây, chú thích, cross-reference | SC-06, SC-04, SC-03 | M08.S (đề xuất) |
| SC-15 JIG Manager | Dẫn xuất JIG view, xử lý net ra ngoài, layout JIG, rule JIG | SC-04, SC-08, SC-06 | M15.JIG (đề xuất) |
| SC-16 File Registry | FileRecord, log nhập/xuất, truy vết revision | SC-01, SC-11 | M24.FILE (đề xuất) |

## §13 Data Architecture — [CR-001-ADD]

| Thực thể | Loại | Thuộc mô hình | Quan hệ |
|---|---|---|---|
| Wire (mở rộng SC-05) | Mở rộng | Engineering | Connection *--0..1 Wire; Wire 1--* WireSegment |
| WireSegment | Mới | Engineering (dẫn xuất có lưu) | Wire 1--* Segment; Segment *--0..1 Route |
| Cavity (mở rộng SC-03) | Mở rộng | Engineering | Connector 1--* Cavity |
| ExternalRef | Mới | Drawing + Engineering link | SymbolInstance *--0..1 ExternalRef |
| JigView | Mới | Derived | JigView *--1..* EngineeringRef + Revision |
| FileRecord | Mới | Project/Export | FileRecord *--1 Revision; *--0..1 ExportRecord |

## §14 UI/UX Plan — [CR-001-ADD]

| Thành phần | Vai trò | Phase đầu tiên |
|---|---|---|
| Schematic Editor Workspace | Soạn sơ đồ kéo thả | M08.S |
| JIG View | Xem/dẫn xuất layout JIG | M15.JIG |
| File Manager Panel | Danh sách tệp, revision, trạng thái xác minh | M24.FILE |

## §15 Import/Export Plan — [CR-001-MOD]

~~DXF | Layer/block đã khai báo và mapping được | Sau M09.2, PROPOSAL | COULD~~ → **DXF | Layer/block đã khai báo và mapping được | M09.1.DXF (đề xuất) | MUST (CR-001)**

## §17 M00–M25 Master Roadmap — [CR-001-ADD]

Sub-phase đề xuất (PROPOSAL, cần duyệt; **không tự đưa vào roadmap, không đảo thứ tự M00–M25**):

| Đề xuất | Nội dung | Lý do |
|---|---|---|
| M08.S | Schematic Editor (SC-14) | R1 |
| M09.1.DXF | DXF Import | R3 |
| M15.JIG | JIG View (SC-15) | R4 |
| M24.FILE | File Registry (SC-16) | R5 |

## §18 Detailed Phase Plans — [CR-001-ADD]

- **M05:** thêm thuộc tính dây mới (số đoạn, loại dây) — REQ-WIRE-001/004.
- **M06–M08:** nền Schematic Editor (SC-14) — REQ-SCH-001..005.
- **M09.1:** bảng dây/pin Excel/JSON mở rộng — REQ-WIRE-003, REQ-XLS, REQ-JSN.
- **M09.2:** DXF import sibling (M09.1.DXF) — REQ-CADIMP-001..003.
- **M13–M15:** JIG view (SC-15) — REQ-JIG-001..005.
- **M24:** File Registry (SC-16) — REQ-FILE-001..002.

## §19 Dependency Matrix — [CR-001-ADD]

| ID | Dependency | Phase trước → sau |
|---|---|---|
| DEP-09 | DXF import sau M09.2 (hoặc song song) | M09.2 → M09.1.DXF |
| DEP-10 | JIG sau M13–M15 | M13–M15 → M15.JIG |
| DEP-11 | File Registry sau M02/M09.4 | M02, M09.4 → M24.FILE |

## §20 Critical Path — [CR-001-MOD]

Nếu JIG/SCH là yêu cầu release: đường phụ thuộc dài thêm 1 sub-phase (M15.JIG). Không đặt thời lượng (OD-011).

## §21/§22 V&V — [CR-001-ADD]

| TC | Nội dung | Phase |
|---|---|---|
| TC-SCH-001..003 | Schematic Editor (tạo, nối dây, layout) | M08.S |
| TC-WIRE-001..002 | Dây/pin + round-trip Excel/JSON | M05/M09.1 |
| TC-CADIMP-001..003 | DXF import, report, UNKNOWN | M09.1.DXF |
| TC-JIG-001..003 | JIG view, net ra ngoài, trace | M15.JIG |
| TC-FILE-001..002 | FileRecord, log | M24.FILE |
| TC-XLS-002, TC-JSN-002 | Mở rộng cột/schema | M09.1 |

## §23 Risk Register — [CR-001-ADD]

| ID | Mô tả | Prob. | Impact | Severity | Mitigation |
|---|---|---|---|---|---|
| RSK-022 | DXF import không tin cậy | High | High | Critical | Mapping khai báo; SPK-008; unsupported báo rõ |
| RSK-023 | Dữ liệu mẫu không đầy đủ | High | Medium | High | AS-09; thu thập mẫu trước phase |
| RSK-024 | Quy ước đặt tên dây chưa rõ | Medium | Medium | Medium | OD-021; parser cấu hình được |
| RSK-025 | Trace net qua splice + inline connector sai | Medium | High | High | Golden fixture; rule JIG-004 |
| RSK-026 | Hiệu năng sơ đồ lớn | Medium | High | High | SPK-009; spatial index |
| RSK-027 | PDF import không tin cậy | High | High | Critical | ADR-020: không dùng làm nguồn chính |

## §26 Open Decisions — [CR-001-ADD]

| ID | Quyết định còn mở | Cách xác minh | Chặn trên | Vai trò |
|---|---|---|---|---|
| OD-019 | Phần mềm CAD nguồn và phiên bản | Khảo sát môi trường CAD | Trước M09.1.DXF | Product Owner |
| OD-020 | Thứ tự ưu tiên nhập DXF hay Excel | Khảo sát quy trình | Trước M09.1 | Product Owner |
| OD-021 | Quy ước đặt tên dây (cách đọc số đoạn sau `/`) | Thu thập tài liệu OEM | Trước M05 | Domain Lead |
| OD-022 | Danh sách mã màu và loại dây | Thu thập tài liệu OEM | Trước M05 | Domain Lead |
| OD-023 | Quy tắc xử lý net ra ngoài JIG | Khảo sát quy trình test bench | Trước M15.JIG | Domain Lead |
| OD-024 | Quy tắc layout tự động JIG | Khảo sát quy trình | Trước M15.JIG | Domain Lead |
| OD-025 | PDF có là nguồn nhập hay không | Đánh dấu mặc định: không | Trước M09.1 | Product Owner |

## §27 Recommended First Execution Gate — [CR-001-ADD]

Điều kiện bổ sung: **CR-001 được duyệt trước khi đưa sub-phase M08.S/M09.1.DXF/M15.JIG/M24.FILE vào roadmap.**

---

## Mục giữ nguyên v1.0

§5 Baseline Decisions (không đổi), §8 Non-functional Requirements, §16 Manufacturing Deliverables, §24 Governance, §25 Release Strategy.
