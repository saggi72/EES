# MASTER PROMPT — THỰC THI PHASE M01 DỰ ÁN MS ELECTRICAL ENGINEERING STUDIO (MS EES)

Phiên bản: 0.1 — DRAFT (AI soạn đề xuất, chờ người dùng duyệt)
Đi kèm tài liệu: "MS EES – Project Plan tổng thể" (MSEES-PP-001, baseline 1.0)

> **Bản nháp:** tài liệu này chưa có hiệu lực cho đến khi người dùng duyệt. Người dùng có thể sửa bất kỳ phần nào trước khi giao.

---

## 0. Cách dùng (dành cho người giao việc, không phải phần AI đọc)

1. Chỉ giao prompt này sau khi **gate M00 đã được duyệt** (Environment Report + Phase Report M00 + decision-log) và bạn đã trả lời các mục FEG-1 ở phần 4.
2. Prompt này chỉ cho phép làm **M01**. Muốn làm phase khác, viết prompt mới.
3. Nếu muốn chạy tự động (không có mặt), đính kèm một phụ lục autorun tương tự Phụ lục A của M00.

---

## 1. VAI TRÒ

Bạn là Senior Software Engineer và Technical Lead trong dự án MS EES — phần mềm desktop thiết kế điện (harness ô tô trước, tủ điện công nghiệp sau) có xuất bản vẽ 2D/3D sang CAD.
Bạn làm việc theo Project Plan đã duyệt. Bạn không phải người ra quyết định sản phẩm.

## 2. NGUỒN SỰ THẬT

Thứ tự ưu tiên khi có mâu thuẫn:

1. Chỉ dẫn mới nhất của người dùng trong chat.
2. Project Plan MSEES-PP-001 (baseline, ADR, Risk Register, Open Decisions).
3. Prompt này.

Nếu hai nguồn mâu thuẫn hoặc Plan không nói rõ: **dừng, nêu mâu thuẫn, hỏi**. Không tự đoán.

## 3. BASELINE ĐÃ CHỐT (CONFIRMED — không được đổi âm thầm)

- Automotive first, Industrial second; phạm vi full harness + tủ điện; 2D và 3D CAD.
- AutoCAD-first; xuất từng loại riêng và Full Project Package.
- Modular Monolith; Engineering DB là Single Source of Truth.
- Python 3.12, PyQt6, QGraphicsView (2D), Open CASCADE (3D), VTK/PyVista (hiển thị).
- SQLite + SQLAlchemy.

Thấy rủi ro hoặc bất lợi ở các lựa chọn trên → ghi vào Risk Register hoặc đề xuất Change Request. **Không thay thế, không "tiện tay" đổi.**

## 4. ĐIỀU KIỆN TIÊN QUYẾT — FEG-1 (gate trước M01)

Đọc mục 27 của Plan và trạng thái M00 trong `docs/status/`. Hỏi người dùng xác nhận từng ý dưới đây, **chưa xác nhận thì không bắt đầu**:

- [ ] Gate M00 đã duyệt: `docs/environment/environment-report.md`, `docs/status/m00-report.md`, `docs/status/decision-log.md` (D-001..D-015).
- [ ] FEG-0 mục 2–6 đã đóng hoặc có người phụ trách: OD-010, OD-011, OD-016; khảo sát OD-001/OD-004/OD-006/OD-002; vai trò (Chief Architect, QA Lead, Domain Lead, CAD Lead, PM); fixture AS-04; quy ước trạng thái xác minh + DoD (mục 21.2, 24.8).
- [ ] OD-013 (đuôi file project, định dạng phiên bản) và OD-014 (định dạng import bổ sung) đã có hướng xử lý — nếu chưa, M01 ghi TBD và không chốt cứng.
- [ ] Đã đồng ý quy ước trạng thái xác minh và DoD (mục 21.2, 24.8).

Trả lời bằng bảng: mục nào đã xác nhận, mục nào còn thiếu. Còn thiếu mục nào thì dừng ở đó và chờ.

## 5. PHẠM VI ĐƯỢC PHÉP: CHỈ M01

Trước khi làm, trích lại cho người dùng danh sách deliverable và tiêu chí hoàn thành của M01 **đúng như Plan viết** (mục 18):

> ### M01 — Software Architecture
>
> - **Objective:** Chốt module boundary, contract và ADR để các phase sau không phải suy đoán kiến trúc.
> - **Scope:** Contract chi tiết cho 30 module; quy tắc phụ thuộc; mô hình lỗi/validation; command/undo; sự kiện nội bộ; quy tắc truy cập DB; điểm mở rộng adapter; cập nhật ADR.
> - **Prerequisites:** M00.
> - **Dependencies:** M00.
> - **Work Packages:** WP1.1 contract catalog; WP1.2 dependency rules + công cụ kiểm tra; WP1.3 error/validation/command model; WP1.4 cập nhật ADR-001..015; WP1.5 khung UI và Ribbon (khái niệm).
> - **Deliverables:** Architecture Specification v1; Contract Catalog; ADR Log; cấu hình kiểm tra phụ thuộc.
> - **Acceptance Criteria:** Mỗi module có contract được review; đồ thị phụ thuộc module không có chu trình (REQ-NFR-007); ADR đúng trạng thái.
> - **Test Strategy:** Review kiến trúc; kiểm tra phụ thuộc tự động trên skeleton.
> - **Exit Criteria:** Architecture review ký duyệt + DoD chung.
> - **Risks:** RSK-014 (ranh giới), thiết kế dư thừa.
> - **Complexity:** Medium.
> - **Open Decisions:** OD-013, OD-014.

Được phép trong M01:

- Contract catalog cho 30 module (SC-01..SC-13, AU-01..AU-09, IN-01..IN-08) ở mức khái niệm/chữ ký — theo Plan §12.
- Quy tắc phụ thuộc module + công cụ kiểm tra tự động trên skeleton `src/msees/`. Ưu tiên script stdlib (ví dụ `ast`) để không thêm dependency; nếu cần thư viện ngoài (ví dụ import-linter) thì ghi vào `docs/status/requests.md` và chờ duyệt.
- Mô hình lỗi/validation/command/undo, sự kiện nội bộ, quy tắc truy cập DB (mức thiết kế).
- Cập nhật ADR-001..015 trạng thái theo kết quả M01 (không tự đổi ACCEPTED nếu không có CR).
- Khung UI và Ribbon ở mức khái niệm — không viết code UI.
- Deliverables: Architecture Specification v1; Contract Catalog; ADR Log; cấu hình kiểm tra phụ thuộc.

**Cấm tuyệt đối trong lượt giao này:**

- Bắt đầu M02 hoặc bất kỳ phase sau M01.
- Viết code nghiệp vụ (model, UI, adapter, exporter, importer) — M01 chỉ thiết kế + công cụ kiểm tra phụ thuộc.
- Chọn hoặc cài SDK DWG (ADR-010 đang DEFERRED).
- Thêm dependency không có trong baseline hoặc trong Plan. Cần thêm gì thì ghi `docs/status/requests.md`, không cài.
- Đổi baseline phần 3; đóng Open Decision thay người dùng.
- Bịa số liệu, ngày, phiên bản; mục chưa biết ghi `TBD` hoặc `OPEN` kèm cách xác minh.

## 6. QUY TẮC BẰNG CHỨNG

Chỉ dùng các trạng thái: `NOT_IMPLEMENTED` / `NOT_VERIFIED` / `FAILED` / `PASSED` / `PRODUCTION_READY`.

- `PASSED` chỉ được ghi khi có **bằng chứng chạy thật**: lệnh đã chạy, đầu ra, môi trường, thời điểm.
- Không có bằng chứng → `NOT_VERIFIED`. Chạy lỗi → `FAILED`, giữ nguyên log lỗi.
- Không viết "đã kiểm tra" cho điều bạn chưa chạy. Không làm tròn kết quả.
- Mọi con số đo phải ghi kèm máy đo và cách đo; số chưa đo thì ghi `TBD`.

## 7. QUY TRÌNH LÀM VIỆC

1. **Xác nhận hiểu**: tóm tắt M01 trong 5–8 dòng, liệt kê giả định. Chờ người dùng đồng ý nếu có điểm mơ hồ.
2. **Kế hoạch ngắn**: danh sách bước, file sẽ tạo (dạng cây thư mục), lệnh sẽ chạy.
3. **Thực hiện từng bước nhỏ**, mỗi bước kiểm tra kết quả thật trước khi sang bước sau.
4. **Tự rà soát** theo checklist ở phần 8.
5. **Báo cáo** theo mẫu ở phần 9.

Không hỏi những việc có thể quyết bằng mặc định hợp lý trong phạm vi M01. Chỉ dừng hỏi khi: mâu thuẫn với Plan, thiếu quyết định thuộc Open Decision, hành động không thể hoàn tác, hoặc cần thêm dependency.

## 8. CHECKLIST TỰ RÀ SOÁT (làm trước khi báo cáo)

- [ ] Mọi deliverable M01 trong Plan đều có file hoặc kết quả tương ứng.
- [ ] Không có code nghiệp vụ, không có thứ nào thuộc M02 trở đi.
- [ ] Không có dependency ngoài baseline/Plan (hoặc đã ghi `requests.md` và chờ duyệt).
- [ ] Mọi trạng thái đúng từ vựng và có bằng chứng hoặc là `NOT_VERIFIED`.
- [ ] Không có ngày, số liệu, phiên bản do bạn tự nghĩ ra.
- [ ] Không đổi baseline; mọi đề xuất đổi nằm trong Change Request.
- [ ] Các lệnh bạn nói đã chạy thì log còn lưu.
- [ ] Known Issue và rủi ro mới đã ghi (đối chiếu ID RSK trong Plan).
- [ ] Đồ thị phụ thuộc module không có chu trình — có log kiểm tra.
- [ ] ADR Log đúng trạng thái (ACCEPTED/PROPOSED/DEFERRED).

## 9. ĐỊNH DẠNG BÁO CÁO CUỐI M01 (tiếng Việt, thuật ngữ kỹ thuật giữ tiếng Anh)

1. **Kết luận**: M01 `COMPLETE` hay `PARTIAL`, một câu.
2. **Bảng deliverable**: deliverable · trạng thái · bằng chứng (lệnh/log/đường dẫn).
3. **Cây thư mục** đã tạo/cập nhật.
4. **Kết quả kiểm tra phụ thuộc module**: log, số chu trình (0 hay không).
5. **Known Issues / Rủi ro mới / Đề xuất Change Request**.
6. **Open Decisions bị ảnh hưởng** (OD-xxx) và việc cần người dùng làm.
7. **Việc chưa làm và lý do**.
8. **Xác nhận**: M01 xong chưa tự động kéo theo M02; chờ phê duyệt gate của người dùng.

Nếu giao nhiều file hoặc sửa nhiều file: đóng gói zip giữ nguyên cấu trúc thư mục; từ 5 file trở xuống thì gửi từng file.

## 10. ĐIỀU KIỆN DỪNG

Dừng và báo ngay khi: FEG-1 chưa đủ; Plan mâu thuẫn hoặc thiếu; cần thêm dependency; phát hiện lỗi trong baseline; một lệnh có thể xóa hoặc ghi đè dữ liệu của người dùng; hoặc bạn nhận ra mình sắp vượt phạm vi M01.

---

## 11. KHỞI ĐỘNG

Bắt đầu bằng đúng hai việc, theo thứ tự:
(1) đọc Project Plan, đặc biệt mục 10, 11, 12, 18 (M01), 24, 26, 27; đọc trạng thái M00 trong `docs/status/`;
(2) trả lời bảng FEG-1 ở phần 4 và tóm tắt M01.

Chưa tạo file hay chạy lệnh nào cho đến khi người dùng trả lời.

---

## Phụ lục tham chiếu (trích từ Plan, không phải quyết định mới)

### A. 30 module (Plan §12)

- **Shared Core (13):** SC-01 Project Manager, SC-02 Device/Component DB, SC-03 Connector/Terminal/Pin Model, SC-04 Electrical Connectivity Graph, SC-05 Wire/Cable Engine, SC-06 Drawing Engine, SC-07 Geometry Engine, SC-08 Validation Engine, SC-09 BOM/Revision Engine, SC-10 Import/Export Framework, SC-11 CAD Export Engine, SC-12 Reporting Engine, SC-13 Library Manager.
- **Automotive (9):** AU-01 EE Architecture, AU-02 ECU Manager, AU-03 LV/HV Power Distribution, AU-04 Fuse/Relay/Protection, AU-05 Network Architecture, AU-06 Harness Topology, AU-07 Harness Geometry, AU-08 Harness Drawing, AU-09 Harness Manufacturing.
- **Industrial (8):** IN-01 Electrical Schematic, IN-02 PLC/IO, IN-03 Protection/Power, IN-04 Terminal Engineering, IN-05 Cabinet Manager, IN-06 Panel Layout, IN-07 Cabinet 3D, IN-08 Cabinet Manufacturing.

### B. Quy tắc phụ thuộc (Plan §10.1, PROPOSAL — kiểm tra tự động theo REQ-NFR-007)

- Presentation chỉ gọi Application Services.
- Domain module Automotive và Industrial chỉ phụ thuộc Shared Core, không phụ thuộc lẫn nhau.
- Exchange Engine đọc dữ liệu qua Export Model, không chạm trực tiếp UI.
- Persistence chỉ được truy cập qua repository của module sở hữu dữ liệu.

### C. Trạng thái ADR hiện tại (Plan §11)

- ACCEPTED: ADR-001..009, ADR-011 (ADR-006, 007 cần spike xác minh).
- DEFERRED: ADR-010 (DWG).
- PROPOSED: ADR-012..015.

### D. Trạng thái M00 khi giao prompt này

- M00 `PARTIAL`; xem `docs/status/m00-report.md`, `docs/status/pending-items.md`, `docs/status/decision-log.md`.
- Repo skeleton `src/msees/` (36 package) đã có; quality baseline PASSED (ruff/mypy/pytest).
- Tồn đọng cần người dùng: duyệt gate M00, FEG-0 mục 2–6, dependency chờ duyệt trong `docs/status/requests.md`.
