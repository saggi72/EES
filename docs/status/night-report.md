# Báo cáo đêm nâng cấp UI-1 (Topology & Schematic) — MS EES

**Phiên:** đêm 22–23/12/2026 · **Nhánh:** `ui1-cad-night` (68 commit, không push/merge)
**Yêu cầu:** chạy theo yêu cầu của người dùng trong prompt đêm 22/12; CR-001 vẫn **PROPOSED** (không tự đánh dấu đã duyệt).
**Giờ máy thực:** bắt đầu 22:57 (22/12), kết thúc phần code 01:33 (23/12). Task `MSEES-Nightly` không chạy đêm nay (Next Run Time: N/A — repeat duration 8h30m từ 20/12 đã hết), nên không có xung đột `ruff format`.

## 1. Tổng quan kết quả

| Hạng mục | Trước phiên | Sau phiên |
|---|---|---|
| Test | 282 PASSED | **473 PASSED** (+191 test mới) |
| Coverage | 85% | **88%** |
| mypy (strict) | sạch | **sạch** (172 file) |
| ruff | sạch | **sạch** |
| Dependency rules R1–R4 | 0 vi phạm | **0 vi phạm** |
| Icon | không có (toolbar chữ) | **34 icon SVG tự vẽ + LICENSE MIT** |
| Command line | không có | **có alias, lịch sử, Enter lặp, Esc huỷ** |
| Snap/Ortho/Grid | không có | **có, ký hiệu snap riêng từng loại** |
| Layer | không có | **bật/tắt/khoá, lưu JSON** |
| Khung bản vẽ | không có | **A3/A4 + khung tên + vùng A–E/1–3** |
| Theme | chỉ sáng | **sáng/tối, icon đổi màu theo theme** |

## 2. Đã xong (theo backlog P1–P4)

### P1 – Thao tác vẽ
- **Object snap** (T2): pin (vuông), đầu dây (tròn), trung điểm (tam giác), giao điểm (X), tâm nút (thoi); marker cam tại điểm snap; áp cho chọn điểm lệnh và kéo dây; tắt bằng nút SNAP/F3. `scene/snap.py` (thuần Python).
- **Ortho** (T1): F8/nút ORTHO; ràng buộc điểm thứ hai về trục trội khi nhập toạ độ.
- **Lưới** (T1): F7/nút GRID bật/tắt, đồng bộ action–nút.
- **Chọn window/crossing** (T3): trái→phải = window (nằm trọn, viền xanh liền); phải→trái = crossing (chạm là chọn, viền xanh lá nét đứt); hộp chọn hiện khi kéo.
- **Move/copy theo điểm gốc** (T1): M/CO, nhập toạ độ tuyệt đối `100,50` hoặc tương đối `@50,0`, hoặc click điểm trên canvas.
- **Rotate/mirror/align/distribute** (T1): RO (tâm + góc), MI (trục 2 điểm), AL (căn trái), DI (dàn đều X).
- **Kéo tay dây** (T4, T13): handle điểm uốn cam khi chọn dây; kéo thân dây đã chọn cũng chỉnh điểm uốn; 1 bước Undo; không di chuyển thì không tạo lệnh.
- **Giữ chỉnh tay khi di chuyển nút** (T12): điểm uốn lưu theo dây, không mất khi nút di chuyển.
- **Command line** (T1): alias M, CO, RO, MI, W, E, U, RE, F, GR, OR, SN, AL, DI, VA, HE; Enter lặp lệnh trước; Esc huỷ; prompt từng bước ("M — Chọn điểm gốc:", "RO — Nhập góc xoay (độ):"); lịch sử Up/Down.
- **Con trỏ chữ thập** (T1): vẽ crosshair toàn viewport theo vị trí chuột.
- **Nhập toạ độ số** (T1): tuyệt đối và tương đối `@dx,dy`.

### P2 – Giao diện và icon
- **Bố cục** (T5, T14): toolbar nhóm theo việc (tệp / sửa / vẽ / kiểm tra / trợ giúp); trái = palette 10 loại nút + cây dự án (sheet → nút, click chọn trên canvas); giữa = canvas nhiều tab (Schematic/Topology); phải = thuộc tính + dock Layer + dock Lịch sử; dưới = command line + bảng pin/dây/kiểm tra; status bar có SNAP/GRID/ORTHO.
- **Bộ icon SVG** (T5): 34 icon tự vẽ (24×24, nét 2, round cap), lưu `src/msees/ui1/ui/icons/` kèm `LICENSE` (MIT). Không dùng emoji.
- **Icon 10 loại nút** (T5): ECU, CONNECTOR, SPLICE, FUSE, MASS, CROSS_REF, BREAKOUT, LOAD, BATTERY, GROUND — mỗi loại một icon riêng trong palette và cây dự án.
- **Ký hiệu canvas** (T5): FUSE có badge rating, BATTERY có dấu +, GROUND có ký hiệu đất, MASS có ký hiệu mass — đọc được khi zoom nhỏ.
- **Tooltip + phím tắt** (T5): mọi action có tooltip dạng "Tên (Ctrl+X)"; test xác nhận 0 action thiếu tooltip.
- **Trạng thái** (T5, T16): hover (viền xanh nhạt), chọn (viền xanh đậm), khoá (viền xám + padlock, không di chuyển/xoá được, Ctrl+L, lưu JSON), lỗi (viền/nét đỏ sau kiểm tra).
- **Theme sáng/tối** (T6): QSS + palette canvas + icon đổi màu; menu Hiển thị; lưu vào QSettings.
- **Scaling 100/125/150%** (T6): test render ở cả 3 mức, không lỗi.
- **Dock nhớ bố cục** (T6): geometry/state/visibility qua QSettings; nút khôi phục bố cục mặc định.

### P3 – Tổ chức bản vẽ
- **Tab Schematic/Topology** (T7): cùng dữ liệu; Topology vẽ hộp nút + số nhánh + đường nối kèm chiều dài mm; tự fit khung nhìn (T18). Không đổi model.
- **Layer** (T10): dock Layer với checkbox Hiện/Khoá; gán nút đang chọn sang layer (undoable, menu Sơ đồ); khoá layer chặn di chuyển/xoá mà không ghi đè cờ khoá nút; layer lưu trong JSON.
- **Khung bản vẽ A3/A4** (T8): khung ngoài + vùng A–E/1–3 + khung tên góc phải-dưới (Dự án, Sheet, Tên bản vẽ, Sổ bản vẽ, Phiên bản, Ngày, Người vẽ); khổ giấy lưu theo từng sheet; v1/v2/v3 vẫn mở được. Dialog sửa khung tên (T22): menu Sơ đồ → Thông tin khung tên, sửa tên sheet + 5 trường khung tên, canvas và tab sheet cập nhật theo.
- **Nhiều trang** (T8, T17): tab sheet; dữ liệu tách biệt giữa các sheet; cross-ref double-click nhảy sang sheet đích.
- **Điểm nối vs dây cắt nhau** (T7): chấm đặc tại điểm nối ≥3 dây; khe hở nhỏ tại giao cắt không nối.
- **Nhãn không chồng** (T7): thuật toán tránh chồng nhãn dây tất định (đã kiểm feature-off: tắt tính năng thì test FAIL).

### P4 – Kiểm tra lỗi
- **Panel lỗi + click nhảy tới đối tượng** (T9): click dòng lỗi chọn đúng nút/dây trên canvas.
- **Rule mới** (T9): VAL-011 trùng tên thiết bị (ERROR), VAL-012 ngắn mạch nguồn–mass (ERROR). Đã có sẵn: VAL-007 splice hở, VAL-009 cavity gán trùng.
- **Không tự đặt ngưỡng điện**: VAL-006 vẫn TBD (im lặng đến khi cấu hình).

## 3. Lỗi thật phát hiện và sửa trong phiên
1. **Khung tên/khung bản vẽ chặn click vào pin** (T11): item trang trí nuốt chuột → đặt `setAcceptedMouseButtons(NoButton)` + `_pin_at()` bỏ qua item trang trí.
2. **Thả loại nút lạ crash KeyError** (T17): `on_drop` giờ chặn và báo trạng thái.
3. **ROTATE không kết thúc sau khi áp dụng** (T17): thêm `_finish_command()`.
4. **`endpoint_label` crash với pin hỏng** (T5): trả nhãn an toàn.
5. **Demo seed chồng lên khung tên** (T14): dời toạ độ demo vào vùng vẽ, fit sau khi show.
6. **Thả 2 nút cùng loại trùng tên** (T9): tự đánh số tên (ECU-1, ECU-2).
7. **Undo xoá nút không phục hồi connector pair** (T20): `DeleteSelectionCommand` mang theo pairs.
8. **Undo xoá dây không phục hồi điểm uốn** (T20b): command mang theo bends.

## 4. Ảnh trước / sau (đã tự mở xem từng ảnh)

| Ảnh | Nội dung |
|---|---|
| `docs/reports/night2-before-main.png` | TRƯỚC: toolbar chữ, không command line, không SNAP/GRID/ORTHO |
| `docs/reports/night2-after-main.png` | SAU: icon toolbar, command line, SNAP/GRID/ORTHO, cây dự án, dock Layer, khung A3 |
| `docs/reports/night2-t1-command-line.png` | Command line + nút trạng thái xanh/xám |
| `docs/reports/night2-t2-snap.png` | Marker snap tròn cam tại pin (ENDPOINT) |
| `docs/reports/night2-t3-selection.png` | Hộp chọn crossing nét đứt xanh lá |
| `docs/reports/night2-t4-bend.png` | Handle điểm uốn cam giữa dây đang chọn |
| `docs/reports/night2-t5-icons.png` | Toolbar icon + palette 10 loại + dây lỗi đỏ + padlock |
| `docs/reports/night2-t6-dark.png` | Theme tối đầy đủ |
| `docs/reports/night2-t7-topology.png` | Tab Topology: hộp nút + số nhánh + chiều dài mm |
| `docs/reports/night2-t8-frame-a4.png` | Khung A4 + vùng A–E/1–3 + khung tên |
| `docs/reports/night2-t10-layers.png` | Dock Layer với Hiện/Khoá |
| `docs/reports/night2-t13-move.png` | Lệnh MOVE đang chạy: prompt + crosshair + snap |
| `docs/reports/night2-t18-topology-dark.png` | Topology theme tối, tự fit |

## 5. Số liệu lần chạy cuối (01:33, 23/12/2026)
- `pytest -q`: **473 passed**, 11 warnings (warnings từ ezdxf/pyparsing, không phải của dự án)
- `pytest --cov=msees`: **TOTAL 88%** (8519 stmts, 745 miss)
- `ruff check .`: All checks passed
- `mypy`: Success: no issues found in 168 source files
- `tools/check_dependencies.py`: OK: no dependency rule violations (R1-R4)
- Kiểm tra feature-off: pass chống chồng nhãn (T7) và ẩn layer (T10) — tắt tính năng thì test FAIL đúng như mong đợi.

## 6. NOT_VERIFIED
- **DXF trên AutoCAD thật**: export DXF chạy (21 KB cho 2 nút + 1 dây) nhưng chưa mở bằng AutoCAD/EPLAN để xác nhận.
- **PDF trên trình đọc thật**: export PDF chạy (44 KB) nhưng chưa mở bằng Acrobat/SumatraPDF.
- **Scaling 125/150% trên màn hình thật**: test render offscreen đạt; chưa thử trên màn hình DPI cao thật.
- **Kéo dock bằng chuột thật**: test restore state đạt; chưa kéo tay trong phiên tương tác thật.
- **MSEES-Nightly**: không chạy đêm nay (N/A) nên không có xung đột — nhưng cũng không xác nhận được hành vi khi nó chạy song song.
- **Hiệu năng 500+ nút**: thả 500 nút liên tiếp mất ~28s (O(n²) do rebuild bảng mỗi lần thả); với quy mô CAD nhỏ (≤300 nút, ~20ms/drop) vẫn dùng được. Nếu cần bản vẽ lớn, cần refresh bảng theo batch — ghi nhận, chưa làm vì ngoài phạm vi tối ưu.

## 7. Chờ duyệt (không tự làm)
1. **Đổi model để tách Schematic/Topology sâu hơn** (ví dụ topology có node ảo cho nhánh): hiện chỉ là view thứ hai trên cùng dữ liệu — đúng phạm vi cho phép. Nếu muốn topology là thực thể riêng cần đổi model → đề xuất riêng.
2. **Ngưỡng điện** (dòng, tiết diện, cầu chì): không tự đặt; VAL-006 vẫn TBD.
3. **CR-001**: vẫn PROPOSED; phiên này chạy theo yêu cầu người dùng, không phải phê duyệt CR.
4. **Thêm thư viện lớn** (ví dụ thư viện icon bên ngoài): không cần — đã tự vẽ SVG.

## 8. File đã thay đổi (cây thư mục)

```
src/msees/ui1/
├── constants.py                    (màu crosshair/chọn/hover/lỗi/khoá, hằng số)
├── domain/
│   ├── book.py                     (+ PAGE_SIZES A3/A4, page_size theo sheet)
│   ├── model.py                    (+ Layer, node.layer, endpoint_label an toàn)
│   └── validation.py               (+ VAL-011 trùng tên, VAL-012 ngắn mạch)
├── io/project_io.py                (+ layer, page_size, locked persist)
├── scene/
│   ├── geometry.py                 (+ rotate_point, mirror_point)
│   └── snap.py                     (MỚI: object snap thuần Python)
├── commands/commands.py            (+ SetNodeLayerCommand)
└── ui/
    ├── canvas.py                   (+ crosshair, snap marker, window/crossing,
    │                                  junction/crossing overlay, _pin_at, zoom_in/out)
    ├── command_line.py             (MỚI: alias, lịch sử, parse toạ độ)
    ├── icons.py                    (MỚI: loader icon SVG theo theme)
    ├── icons/                      (MỚI: 34 SVG + LICENSE MIT)
    ├── items.py                    (+ hover/khoá/lỗi, bend handle, segment drag,
    │                                  SheetFrameItem, title block co giãn)
    ├── panels.py                   (+ LayersPanel, ProjectTree, palette row height)
    ├── theme.py                    (MỚI: QSS sáng/tối + CanvasPalette)
    ├── topology_view.py            (MỚI: tab Topology)
    └── window.py                   (+ command line, SNAP/GRID/ORTHO, layer, theme,
                                       dock layout, project tree, page size, tên duy nhất)
main.py                             (demo fit sau show, seed trong khung A3)
tools/
├── make_icons.py                   (MỚI: sinh bộ icon SVG)
└── night2_*_demo.py                (MỚI: 8 script chụp ảnh bằng chứng)
tests/ui1/                          (+14 file test mới, +166 test)
docs/status/progress.md             (+18 dòng có giờ + mã commit)
docs/status/decision-log.md         (+ D-070, D-071)
docs/status/night2-plan.md          (MỚI: kế hoạch + bảng CÓ/MỘT PHẦN/THIẾU)
docs/status/night-report-2026-12-20.md  (báo cáo đêm trước, lưu trữ)
docs/reports/night2-*.png           (13 ảnh bằng chứng)
```

## 9. Ba việc nên làm tiếp
1. **Kiểm DXF/PDF trên phần mềm thật** (AutoCAD, Acrobat) — hiện NOT_VERIFIED; nếu lệch, sửa `io/dxf_io.py` / `io/pdf_io.py`.
2. **Kéo dock + scaling 125/150% trên máy thật** — xác nhận bố cục nhớ đúng và nét không mờ trên màn hình DPI cao.
3. **Đề xuất model topology riêng** (nếu người dùng muốn topology có node ảo/nhánh thực thể) — cần CR riêng vì đụng model.

## 10. Ghi chú an toàn
- Thay đổi chưa commit của người dùng (`.idea/MS EES.iml`, `.idea/workspace.xml`, `docs/status/logs/nightly/nightly.log`) **vẫn nguyên trong working tree**, không bị gộp vào commit nào (đã sửa một lần gộp nhầm bằng soft reset — ghi ở D-070).
- Không push, không merge, không force, không reset cứng.
- Mọi thao tác sửa dữ liệu đi qua QUndoCommand; `domain/` và `scene/` không import PyQt (dependency check xác nhận).
- Không xoá/skip/nới lỏng test nào.
