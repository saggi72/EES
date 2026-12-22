# Decision Log — M00 (chế độ tự chạy)

Mỗi quyết định tự đưa ra khi không có người dùng (Phụ lục A4): giờ, vấn đề, lựa chọn, lý do, cách đảo ngược.

| ID | Giờ (UTC+7) | Vấn đề | Lựa chọn | Lý do | Cách đảo ngược |
|---|---|---|---|---|---|
| D-001 | 18:14 | Dùng Python nào cho project | Dùng `.venv` sẵn có (Python 3.12.3, 64-bit) | Đúng baseline Python 3.12; không đụng môi trường global | Xóa `.venv`, tạo lại bằng `py -3.12 -m venv .venv` |
| D-002 | 18:20 | Công cụ quality baseline | Cài ruff, mypy, pytest, pytest-cov vào `.venv` (dev-only) | Thuộc WP0.3 (lint, test khung, coverage); không phải runtime dependency | `pip uninstall ruff mypy pytest pytest-cov` |
| D-003 | 18:22 | mypy wheel bị proxy chặn (403 MediaTypeBlocked) | Cài mypy từ sdist (`--no-binary mypy`) | Cách duy nhất cài được trong môi trường hiện tại; đã thành công | Cài lại từ wheel khi proxy cho phép |
| D-004 | 18:30 | `main.py` mẫu PyCharm ở root | Không xóa; loại khỏi ruff (`extend-exclude`) | Tránh xóa file người dùng; an toàn, dễ đảo ngược | Xóa `main.py` hoặc bỏ dòng exclude trong `pyproject.toml` |
| D-005 | 18:30 | `.idea/` đang staged trong git index từ trước | Không unstage | Không đụng git index của người dùng khi chưa được yêu cầu | `git rm --cached -r .idea` trước commit đầu |
| D-006 | 18:25 | Layout package | `src/msees/` với package theo module Plan §12 (SC/AU/IN) | Theo đúng Module Breakdown; chỉ là thư mục skeleton | Đổi tên/di chuyển thư mục (chưa có code phụ thuộc) |
| D-007 | 18:35 | Bộ template nào | Hợp của Plan WP0.4 + Master Prompt §5 = 7 template | Không bỏ sót yêu cầu của nguồn nào | Xóa file template thừa |
| D-008 | 18:40 | CI workflow | Tạo `.github/workflows/ci.yml` nhưng không chạy | Chưa có remote repository; trạng thái NOT_VERIFIED | Xóa file nếu không dùng GitHub Actions |
| D-009 | 18:47 | FEG-0 khi không có người dùng | Xử lý theo Phụ lục A2: baseline = ASSUMED_BY_DELEGATION; còn lại UNCONFIRMED | Giao thức autorun ghi đè Master Prompt §4 | Người dùng xác nhận/đóng từng mục khi quay lại |
| D-010 | 18:48 | Lưu log bằng chứng | Ghi log vào `docs/status/logs/` (5 file) | Yêu cầu "chạy lệnh thật, lưu log" của autorun | Xóa thư mục log nếu không cần |
| D-011 | 18:50 | Vị trí báo cáo cuối | `docs/status/m00-report.md` (theo A8); giữ `docs/reports/M00-phase-report.md` làm Phase Report deliverable | A8 quy định cấu trúc status; Phase Report là deliverable M00 | Hợp nhất hai file nếu người dùng muốn |
| D-012 | 18:52 | Chỉ thị mới: chạy phần kiểm chứng được, remark phần tồn đọng | Chạy editable install + CI local + rebuild test | Tăng mức kiểm chứng trong phạm vi M00 | Chỉ thêm bằng chứng — không cần đảo |
| D-013 | 18:52 | Rebuild test không thể dùng máy sạch | Dùng fresh venv trong scratchpad | Thay thế gần nhất; không đụng máy thật | Xóa venv scratchpad |
| D-014 | 18:58 | Proxy chặn binary wheel (mypy, ruff) trong venv mới | Wheelhouse offline trong scratchpad (`pip download` + `--no-index --find-links`) | Cách chuẩn cho môi trường proxy; không thêm dependency runtime | Xóa wheelhouse; dùng mirror nội bộ khi có |
| D-015 | 18:59 | README thiếu ghi chú proxy | Thêm ghi chú ngắn trỏ về Environment Report mục 7 | Tránh người sau gặp lại lỗi 403 | Sửa/xóa ghi chú |
| D-016 | 19:06 | FEG-1 mục 2, 4 còn mở khi bắt đầu M01 | `ASSUMED_BY_DELEGATION` — người dùng lệnh "giao prompt M01" sau khi đã được nêu rõ | Tiền lệ M00; không chặn deliverable kỹ thuật của M01 | Người dùng đóng từng mục; ghi vào feg1.md |
| D-017 | 19:06 | Vị trí công cụ kiểm tra phụ thuộc | `tools/check_dependencies.py`, chỉ stdlib `ast` | Không thêm dependency; chạy được trong CI | Di chuyển/xóa; bỏ bước CI |
| D-018 | 19:06 | Mức chi tiết contract catalog | Mức khái niệm (PROPOSAL), chữ ký chi tiết theo phase | Đúng phạm vi M01; tránh chốt sớm khi OD-013/014 còn mở | Đặc tả chi tiết ở M02+ |
| D-019 | 19:07 | Vị trí báo cáo M01 | `docs/reports/M01-phase-report.md` | Nhất quán với Phase Report M00 | Hợp nhất/di chuyển nếu muốn |
| D-020 | 19:09 | Bắt đầu M02 khi gate M01 chưa ký | `ASSUMED_BY_DELEGATION` — lệnh trực tiếp "bất đầu m02" | Chỉ dẫn mới nhất của người dùng là ưu tiên 1 | Người dùng review M01; ghi vào feg2.md |
| D-021 | 19:09 | Đuôi file project (OD-013 mở) | `.msees` (ví dụ trong ADR-015), hằng số `PROJECT_EXTENSION` | An toàn, dễ đảo ngược | Đổi hằng số + migration nếu cần |
| D-022 | 19:09 | Validation Engine dùng gì | stdlib dataclasses (không cài Pydantic) | Pydantic là PROPOSAL, chưa cần cho khung | Thêm Pydantic ở M04 nếu duyệt |
| D-023 | 19:09 | Vị trí Alembic | `alembic.ini` + `alembic/` ở repo root; migration chạy qua connection attribute | Pattern chuẩn Alembic; hỗ trợ programmatic | Di chuyển vào package nếu muốn |
| D-024 | 19:10 | Quy ước backup trước migration | `<stem>.backup-<UTC timestamp><suffix>` cùng thư mục | Dễ tìm, không ghi đè | Đổi tên theo policy khác |
| D-025 | 19:27 | Bắt đầu M03 khi gate M02 chưa ký | `ASSUMED_BY_DELEGATION` — lệnh trực tiếp "bắt đầu M03" | Chỉ dẫn mới nhất của người dùng là ưu tiên 1 | Người dùng review M02; ghi vào feg3.md |
| D-026 | 19:27 | Vị trí model M03 | Model theo module sở hữu (devices/endpoints), Part thuộc SC-02 | Đúng Plan §12 (mỗi module sở hữu dữ liệu) | Di chuyển nếu cần |
| D-027 | 19:27 | Endpoint kinds trong M03 | PIN/TERMINAL/CONNECTOR; SplicePort/FuseTerminal để M04/M11 | Đúng roadmap; CHECK constraint mở rộng được | Thêm kind + migration khi cần |
| D-028 | 19:28 | Checker bỏ qua import trong `if TYPE_CHECKING:` | Sửa checker (visitor) + test | TYPE_CHECKING không phải dependency runtime; tránh false positive R4 | Hoàn nguyên nếu muốn kiểm cả type imports |
| D-029 | 19:28 | Fixture M03 | Synthetic FX-DEV-01/02, mọi part UNVERIFIED | AS-04 chưa có dữ liệu thật; trung thực theo RSK-018 | Thay bằng fixture thật khi có |
| D-030 | 19:33 | Bắt đầu M04 khi gate M03 chưa ký | `ASSUMED_BY_DELEGATION` — lệnh trực tiếp "oke m04 ko hỏi lại cần phê duyệt" | Chỉ dẫn mới nhất của người dùng là ưu tiên 1 | Người dùng review M03; ghi vào feg4.md |
| D-031 | 19:33 | Cài NetworkX + PyQt6 vào `.venv` | NetworkX 3.7 (Plan §10.5 gán M04); PyQt6 6.12.1 (baseline BD-10, UI trial theo lệnh người dùng) | Cả hai có căn cứ Plan; log `m04-install-deps.log` | `pip uninstall networkx PyQt6` |
| D-032 | 19:33 | pyqt6-sip 13.13.2 bị proxy chặn | Pin `pyqt6-sip==13.13.1` (bản cache từ global) | Cách an toàn, tái lập được trên máy này | Nâng lên bản mới khi proxy mở |
| D-033 | 19:37 | Migration 0004 recreate endpoint | Raw SQL (rename/create/copy/drop) thay vì batch mode | Batch mode Alembic áp naming convention lên constraint có tên → lỗi `ck_endpoint_ck_...`; raw SQL deterministic | Viết lại bằng batch mode nếu Alembic sửa lỗi |
| D-034 | 19:35 | Quy ước đặt tên net | Tạm `N-<tên>` (ví dụ N-IGN, N-GND) | Chờ OD-004; đổi bằng dữ liệu | Đổi tên theo quy ước OEM khi có |
| D-035 | 19:39 | UI trial là gì | Demo read-only PyQt6 (`tools/ui_demo.py`), ngoài scope dữ liệu M04 | Theo lệnh trực tiếp người dùng; không phải UI sản phẩm (M06+) | Xóa `tools/ui_demo.py` nếu không cần |
| D-036 | 20:17 | Cài VTK cho 3D | VTK 9.7.2 (Plan §10.5) | Theo lệnh "cho phép chạy tất cả"; VTK+Qt PASSED | `pip uninstall vtk` |
| D-037 | 20:17 | OCP (OCC binding) bị proxy chặn | Không cài được; ghi NOT_VERIFIED | Wheel 403; sdist cần build OCC từ source (không khả thi) | Cài qua mirror nội bộ khi có |
| D-038 | 20:19 | SPK-001 offscreen segfault | Dùng platform Windows thật cho 3D | Offscreen không có pixel format OpenGL | Đổi lại nếu offscreen được hỗ trợ |
| D-039 | 20:19 | Chụp VTK render | vtkWindowToImageFilter thay widget.grab() | widget.grab() trả ảnh đen với OpenGL | — |
| D-040 | 20:21 | Vị trí JIG Manager | automotive domain (`automotive/jig/`) thay vì shared (CR-001 đề xuất SC-15) | Dependency rule R2: shared không được import automotive | Di chuyển lại nếu tách interface |
| D-041 | 20:22 | GLB export thuần Python | Tự viết glTF 2.0 binary (struct+json) | OCC bị chặn; GLB không cần OCC | Thay bằng OCC khi có |
| D-042 | 20:25 | Packaging | PyInstaller 6.22.3 | SPK-006 probe PASSED, exe 8MB | Đổi công cụ nếu cần |
| D-043 | 20:30 | AutoCAD chưa tải được — ưu tiên topology kéo thả trước, CAD export sau | Xây editor topology tương tác (M08.S UI) trước; CAD export (DXF L3/L4, DWG, STEP/IGES) hoãn | Chỉ thị trực tiếp người dùng; topology không phụ thuộc AutoCAD | Làm CAD export khi có AutoCAD/mirror |
| D-044 | 20:36 | UI-1: Người dùng chọn làm UI trước, ngoài thứ tự M00–M25; chưa có CR | Xây prototype UI-1 trong `src/msees/ui1/` (domain/scene/ui/commands/io), JSON không DB | Chỉ thị trực tiếp; prompt UI-1 v1.0 | Xoá `src/msees/ui1/` nếu không dùng |
| D-045 | 20:36 | Cây thư mục prompt đề xuất `ms_ees/` | Adapt vào `src/msees/ui1/` giữ cấu trúc domain/scene/ui/commands/io | Nhất quán repo hiện có; không tạo package song song | Di chuyển nếu muốn tách repo riêng |
| D-046 | 20:36 | Bản editor DB cũ (M08.S) | Giữ nguyên, không sửa | Tránh phá vỡ 127 test hiện có; UI-1 là prototype riêng | Xoá khi UI-1 thay thế |
| D-047 | 20:52 | UI-1 pro features: màu dây theo mã màu (TBD map), validation rules VAL-001/002, clipboard UUID mới, auto-layout 4 cột | Tất cả trong prototype UI-1, không đổi domain model | Mở rộng tự nhiên, giữ ràng buộc domain/scene không Qt | Tắt nếu không cần |
| D-048 | 21:05 | UI-1 pro2: độ dài dây tính theo route orthogonal (mm), CSV UTF-8 BOM cho Excel, kéo dây pin→pin thay click-click (giữ cả hai) | Mở rộng tự nhiên; giữ click-click cho tương thích test cũ | Tắt nếu không cần |
| D-049 | 21:15 | main.py thay file mẫu PyCharm bằng entry point UI-1 | Chuẩn hóa khởi động qua main.py; --demo/--screenshot cho test | Khôi phục file mẫu nếu cần |
| D-050 | 21:25 | UI-1 DXF/Excel: DXF layer NODES/WIRES/TEXT, INSUNITS=mm; import chỉ đọc WIRES layer, snap endpoint vào pin gần nhất (tol 15mm), entity khác báo unsupported; Excel 2 sheet Pins/Wires, import resolve "Node.Pin" | Không đoán dữ liệu (REQ-IMP-006); roundtrip test PASSED | Tắt nếu không cần |
| D-051 | 21:11 | Template mẫu Excel/DXF đặt trong tools/templates/, sinh bằng script tools/make_templates.py | Tái lập được, verify tự động qua importer thật | Xóa nếu không cần |
| D-052 | 21:20 | Làm lại giao diện theo 5 mockup người dùng gửi | Menu bar + toolbar gọn; bảng pin 7 cột; thư viện 8 loại (BREAKOUT, LOAD); JigDialog/JigWindow/FilesWindow/NewProjectDialog; FileRegistry | Theo mockup; giữ nguyên domain/scene không Qt | Đổi lại nếu mockup thay đổi |
| D-053 | 21:20 | LayoutModel chuyển vào domain (scene re-export) | Phá vỡ import cycle domain->scene->domain (R4) | Dependency checker yêu cầu | Di chuyển lại nếu tách package |
| D-054 | 21:38 | Tính năng học từ EPLAN/KiCad/AutoCAD Electrical: auto-number 912/N, netlist union-find, BOM 3 sheet, PDF title block, find&replace, history dock | Mở rộng UI-1; VAL-003 mới | Tắt nếu không cần |
| D-055 | 21:40 | Hẹn lịch đêm bằng Windows Task Scheduler "MSEES-Nightly" (30 phút/lần, 21:45-06:15) | Runner tự no-op ban ngày (6h-21h); log nightly.log | Xóa task: Unregister-ScheduledTask MSEES-Nightly |
| D-056 | 21:50 | Thêm BATTERY/GROUND kinds + rating cho Fuse theo ảnh tham chiếu | Renderer vẽ ký hiệu battery/ground, badge rating đỏ; demo tái tạo sơ đồ tham chiếu | Mở rộng tự nhiên, giữ domain thuần | Tắt nếu không cần |
| D-057 | 22:10 | Backup trước phiên đêm khi repo chưa có commit | Commit toàn bộ trạng thái (`5d7d082`) rồi tạo nhánh `night-2026-12-20` | Mục 5 prompt đêm; repo có git nhưng 0 commit | `git reset --soft` / xóa nhánh nếu cần |
| D-058 | 22:11 | CR-001 đang ghi ACCEPTED trong tài liệu | Đổi thành PROPOSED — chờ người dùng duyệt | Chỉ thị người dùng 22:08: CR-001 chưa được duyệt | Người dùng duyệt thì đổi lại ACCEPTED |
| D-059 | 22:11 | 4 mục PASSED thiếu test (hover pin/dây, F1 help, menu DXF/Excel) | Hạ NOT_VERIFIED trong `ui1-report.md` | Quy tắc bằng chứng mục 3 prompt đêm | Thêm test rồi nâng lại PASSED |
| D-060 | 22:14 | Định dạng JSON dự án khi thêm cặp connector | Tăng `format_version` 1→2, vẫn nhập được v1 | Mục 5 prompt đêm: đổi định dạng thì tăng phiên bản | Giữ nguyên v2 nếu không dùng cặp |
| D-061 | 22:14 | Net traversal dùng union-find chung (`domain/nets.py`) cho netlist và JIG | Một nguồn logic duy nhất, splice + cặp connector cùng luật | Tránh hai cách hiểu net khác nhau | Tách lại nếu cần tối ưu |
| D-062 | 22:20 | Nhập CSV: dùng dialog ánh xạ cột, ghép dây vào dự án hiện tại | CSV thường chỉ chứa danh sách dây; pin lấy từ dự án đang mở | An toàn, dễ đảo (chỉ thêm dây) | Đổi thành thay thế nếu người dùng muốn |
| D-063 | 22:20 | Quy ước nhãn dây lưu `label_format.json` ở thư mục làm việc | Mục 4 F-C yêu cầu cấu hình, không cứng trong mã | Thiếu/tệp hỏng thì dùng mặc định | Xóa tệp để về mặc định |
| D-064 | 22:24 | Ngưỡng VAL-006 mặc định TBD (tắt) | Không bịa giới hạn tiết diện OEM | Mục 2 prompt đêm: chưa biết thì TBD | Điền `validation_config.json` khi có dữ liệu OEM |
| D-065 | 22:27 | Tự sắp xếp: vùng trái/giữa/dưới + thứ tự barycenter, ghim nút | Xác định, ít cắt dây, giữ chỉnh tay | Mục 4 F-E | Đổi thuật toán nếu cần |
| D-066 | 22:31 | Định dạng JSON dự án khi thêm nhiều sheet | Tăng `format_version` 2→3 (danh sách sheet), vẫn nhập được v1/v2 thành 1 sheet | Mục 5 prompt đêm | Giữ v3 |
| D-067 | 22:31 | Sửa 3 test cũ (test_io, test_connector_pairs) theo định dạng v3 | Test cũ khẳng định cấu trúc v2 đã thay đổi có chủ đích; hành vi (roundtrip, nạp v1) vẫn kiểm | Mục 3: chỉ sửa test khi test sai thật — ở đây test khẳng định định dạng cũ | Hoàn nguyên nếu cần giữ v2 |
| D-068 | 22:35 | PDF nhiều sheet: mỗi sheet 1 trang, khung tên + thước vùng | Mục 4 F-F | Kiểm bằng pdftotext (2 trang, EES-001, revision A) | Đổi bố cục nếu cần |
| D-069 | 22:39 | F1 help sinh từ `shortcut_help_text()` và có test đối chiếu QAction thật | Mục 4 F-G: danh sách phím tắt đúng với thực tế | Test so khớp tự động | Sửa help khi thêm phím mới |
| D-070 | 23:40 | Commit `-am` vô tình gộp thay đổi chưa commit của người dùng (.idea/*, nightly.log) | Sửa bằng `git reset --soft HEAD~1` + `git restore --staged` các file đó, commit lại chỉ progress.md; từ nay chỉ `git add <file cụ thể>` | Prompt mục 4.1: không gộp thay đổi của người dùng; soft reset không đụng working tree nên an toàn | — |
| D-071 | 23:41 | Object snap: ký hiệu pin=vuông, đầu dây=tròn, trung điểm=tam giác, giao điểm=X; bán kính 12mm; snap áp cho chọn điểm lệnh và kéo dây | Theo tinh thần CAD; ký hiệu khác nhau để đọc được khi zoom nhỏ | Tắt bằng nút SNAP/F3 | — |
