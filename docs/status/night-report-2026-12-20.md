# Báo cáo phiên đêm — 2026-12-20 (UI-1, F-A → F-G)

## 1. Tổng quan

- **Bắt đầu:** 2026-12-20 22:08 (UTC+7) — ghi bằng `date`.
- **Kết thúc:** 2026-12-20 22:45 (UTC+7).
- **Tổng kết một câu:** Đã hoàn thành đủ 7 mục F-A → F-G trong phạm vi UI-1, mỗi mục có test kiểm tra hành vi thật, có bằng chứng chạy thật (log + ảnh chụp), có kiểm tra "tắt tính năng thì test FAIL", bộ kiểm thử 282 PASSED, ruff/mypy/dependency sạch.

**Ranh giới đã giữ:** chỉ làm F-A → F-G. Không bắt đầu phase M-xx nào, không viết phase report, không thêm dependency, không đụng Task Scheduler/dịch vụ/biến môi trường, không đặt trạng thái cho CR/ADR/Open Decision/FEG-0 (CR-001 ghi `PROPOSED`).

## 2. Bảng F-A → F-G

| Mục | Trạng thái | Bằng chứng | Thử "tắt tính năng → test FAIL" |
| --- | --- | --- | --- |
| **F-A** Tự kiểm báo cáo cũ | **PASSED** | `docs/status/self-audit.md`; log `docs/status/logs/night-fa-{pytest,ruff,mypy,deps}.log`; pytest 213 passed/85%, ruff sạch, mypy 138 file, dependency OK; hạ 4 mục thiếu test về `NOT_VERIFIED` (hover pin, hover dây, F1 help, menu DXF/Excel); sửa 7 mâu thuẫn tài liệu (M20–M23.3 vs M23.2, CR-001 ACCEPTED→PROPOSED, "12 test"→11, "43 test/170"→86/213, "Chưa làm DXF/Excel"→đã làm, P-07, REQ-DEP-002) | — (mục kiểm toán, không có tính năng để tắt) |
| **F-B** Connector nối giữa chừng + net xuyên qua | **PASSED** | `tests/ui1/test_connector_pairs.py` (14 test); `docs/reports/night-fb-connector-pair.png` (cặp B01↔A02, nét tím đứt); JSON `format_version` 2, nhập được v1; dialog + lệnh undo; JIG lần xuyên qua cặp tới ECU đầu kia | Tắt union cặp trong `nets.py` → `test_net_through_pair_and_splice_is_one_net` FAIL; tắt lần xuyên trong `jig.py` → `test_jig_pair_traversal_reaches_far_ecu_without_splice` FAIL (đã chạy, đã khôi phục) |
| **F-C** Ánh xạ cột Excel/CSV + nhãn dây cấu hình | **PASSED** | `tests/ui1/test_column_mapping.py` (13 test); `docs/reports/night-fc-column-mapping.png` (dialog nhận diện cột, xem trước, "Không có lỗi: 12 pin, 3 dây"); `night-fc-label-format.png` (cột Dây đổi thành `B-912/5 (0.35)`); `label_format.json` mặc định trong `tools/templates/`; nhập tệp mẫu với tên cột đổi (Node Name/Pin Code/From/To…) | Tắt template nhãn → `test_label_template_custom` + `test_set_label_template_changes_canvas_labels` FAIL; tắt ánh xạ cột → `test_import_template_with_renamed_columns` + `test_csv_import_into_base_project` FAIL (đã chạy, đã khôi phục) |
| **F-D** Luật kiểm tra VAL-004 trở đi | **PASSED** | `tests/ui1/test_validation_rules.py` (18 test — mỗi luật 1 dương + 1 âm); `docs/reports/night-fd-validation.png` (VAL-004/005 ERROR + VAL-003/007/008/009 WARNING, "2 lỗi, 12 cảnh báo"); luật: VAL-004 số dây trùng khác net, VAL-005 đầu hở, VAL-006 tiết diện vượt ngưỡng (mặc định TBD = tắt), VAL-007 splice <2 dây, VAL-008 fuse không cổng ra, VAL-009 pin gán trùng, VAL-010 mass không nối; bấm dòng nhảy tới đối tượng | Tắt VAL-007 → `test_val007_splice_below_two_wires_fires` + `test_validation_panel_lists_new_rules_and_jumps` FAIL (đã chạy, đã khôi phục) |
| **F-E** Tự động sắp xếp có tùy chọn, giữ chỉnh tay | **PASSED** | `tests/ui1/test_auto_layout.py` (10 test); `docs/reports/night-fe-auto-layout.png` ("Đã tự sắp xếp 7 nút (1 ghim giữ nguyên)"); 3 sơ đồ mẫu 3/8/17 nút: không chồng, kết nối không đổi, 2 lần chạy giống nhau; nguồn/mass trái, ECU giữa, connector dưới; ghim nút; 1 bước Undo | Tắt ghim → `test_auto_layout_pinned_node_stays` FAIL (đã chạy, đã khôi phục) |
| **F-F** Nhiều sheet, khung tên, tham chiếu vùng | **PASSED** | `tests/ui1/test_sheets.py` (8 test); `docs/reports/night-ff-sheet1.png`, `night-ff-sheet2.png` (tab Sheet-01/02, khung tên, lưới A/B/C + 1/2/3, CROSS_REF nhảy sang Sheet-02); `night-ff-schematic.pdf` kiểm bằng `pdftotext`: 2 trang, khung tên có EES-001/revision A, thước vùng; JSON `format_version` 3, v1/v2 vẫn nhập được (thành 1 sheet) | Tắt nhảy CROSS_REF → `test_cross_ref_jumps_to_other_sheet` FAIL (đã chạy, đã khôi phục) |
| **F-G** Hoàn thiện giao diện | **PASSED** | `tests/ui1/test_ui_polish.py` (6 test); 6 ảnh `docs/reports/night-fg-*.png` (cửa sổ chính, F1 help, dialog cặp, dialog nhãn, dialog CROSS_REF, cửa sổ JIG); menu Hiển thị ẩn/hiện 4 panel; thanh trạng thái vừa 1100×750 (test đo mép phải); F1 help đối chiếu tự động với QAction thật; chữ tiếng Việt hiển thị đúng | Đưa lại help cũ (thiếu Ctrl+S/Ctrl+O/CROSS_REF) → `test_f1_help_lists_every_real_shortcut` + `test_f1_help_mentions_mouse_actions` FAIL (đã chạy, đã khôi phục) |

## 3. Số test và chất lượng

| Chỉ số | Trước phiên (22:08) | Sau phiên (22:45) |
| --- | --- | --- |
| Tổng test | **213 passed** | **282 passed** (+69) |
| Coverage | 85% | 82% (thêm nhiều mã UI mới chưa phủ hết) |
| ruff | sạch | sạch (`night-final-ruff.log`) |
| mypy | 138 file, sạch | 152 file, sạch (`night-final-mypy.log`) |
| check_dependencies | OK | OK, 132 file (`night-final-deps.log`) |
| `main.py --demo` | chạy được | chạy được, ảnh `night-final-demo.png` |

Test mới theo nhóm: `test_connector_pairs.py` 14, `test_column_mapping.py` 13, `test_validation_rules.py` 18, `test_auto_layout.py` 10, `test_sheets.py` 8, `test_ui_polish.py` 6. Tổng UI-1: 86 → 155 test.

## 4. Tệp thay đổi

70 tệp (nhiều hơn 5) → đóng gói **`docs/reports/night-package.zip`** giữ cấu trúc. Tóm tắt:

```
src/msees/ui1/
  domain/   book.py (mới), nets.py (mới), model.py, jig.py, label.py, validation.py
  io/       column_mapping.py (mới), label_config.py (mới), project_io.py (v3),
            pdf_io.py (nhiều sheet), netlist_io.py
  scene/    layout_engine.py (mới)
  ui/       column_mapping_dialog.py, connector_pair_dialog.py, cross_ref_dialog.py,
            label_format_dialog.py (mới), window.py, canvas.py, items.py,
            jig_dialog.py, constants.py, commands/commands.py
tests/ui1/  test_connector_pairs.py, test_column_mapping.py, test_validation_rules.py,
            test_auto_layout.py, test_sheets.py, test_ui_polish.py (mới),
            test_io.py, test_connector_pairs.py (sửa theo v3)
tools/      night_fc/fd/fe/ff/fg_screenshot.py (mới), templates/label_format.json (mới)
docs/       status/self-audit.md, night-plan.md, night-report.md, decision-log.md,
            progress.md, requests.md, pending-items.md, ui1-report.md,
            BAO-CAO.md, cr/CR-001.md; reports/night-*.png|pdf|zip; logs/night-*.log
main.py     (demo có cặp connector)
```

Git: nhánh `night-2026-12-20`, 7 commit (backup `5d7d082` + F-A…F-G).

## 5. Quyết định tự đưa ra cần người dùng duyệt

Từ `docs/status/decision-log.md` (D-057 → D-069):

1. **D-057** Backup bằng commit `5d7d082` + nhánh `night-2026-12-20` (repo có git nhưng 0 commit).
2. **D-058** CR-001: `ACCEPTED` → `PROPOSED` theo chỉ thị 22:08.
3. **D-060/D-066** Định dạng JSON dự án: v1 → v2 (cặp connector) → v3 (nhiều sheet); v1/v2 vẫn nhập được (có test).
4. **D-061** Net traversal dùng chung union-find (`domain/nets.py`) cho netlist và JIG.
5. **D-062** Nhập CSV ghép dây vào dự án đang mở (không thay thế dự án).
6. **D-063** Quy ước nhãn dây lưu `label_format.json` ở thư mục làm việc.
7. **D-064** Ngưỡng VAL-006 mặc định **TBD** (luật tắt) — không bịa giới hạn OEM; điền `validation_config.json` khi có dữ liệu.
8. **D-065** Thuật toán tự sắp xếp: vùng trái/giữa/dưới + thứ tự barycenter + ghim nút.
9. **D-067** Sửa 3 test cũ (`test_io.py`, `test_connector_pairs.py`) theo định dạng v3 — lý do: test khẳng định cấu trúc v2 đã thay đổi có chủ đích, hành vi (roundtrip, nạp v1) vẫn được kiểm.
10. **D-068** PDF nhiều sheet: mỗi sheet 1 trang, khung tên + thước vùng.
11. **D-069** F1 help sinh từ `shortcut_help_text()` và có test đối chiếu QAction thật.

## 6. Lỗi còn lại, mục PARTIAL/FAILED, yêu cầu chờ duyệt

- **Không có mục FAILED.** Không có mục PARTIAL.
- **Chờ người dùng duyệt:** CR-001 (`PROPOSED`), các quyết định D-057…D-069 ở trên, ngưỡng tiết diện OEM cho VAL-006 (hiện TBD).
- **Lưu ý:** `docs/status/logs/nightly/nightly.log` thay đổi do task "MSEES-Nightly" có sẵn tự ghi — không phải do phiên này sửa; task giữ nguyên.

## 7. Điểm chưa chắc hoặc chưa kiểm

1. **PDF chưa xem bằng mắt:** máy không có công cụ render PDF (không có Ghostscript/poppler-render/pypdf; Edge headless bị lỗi đường dẫn trong môi trường này). Đã kiểm bằng `pdftotext`: 2 trang, khung tên đúng giá trị, thước vùng có chữ cái/số. Bố cục hình học của PDF chưa được xác nhận bằng ảnh.
2. **Chữ tiếng Việt trong PDF:** font TTF hệ thống (Arial) được nhúng; `pdftotext` đọc ra ký tự lạ do bảng mã trích xuất, chưa xác nhận bằng mắt trên trình đọc PDF.
3. **F-E "ít cắt dây nhất có thể":** thuật toán giảm giao cắt bằng barycenter (xác định, không chồng), chưa chứng minh tối ưu toàn cục — đúng mức "có thể" nhưng không có số đo giao cắt trước/sau trong báo cáo.
4. **Nhập CSV:** chỉ ghép dây vào dự án đang mở; nếu tệp CSV chứa pin mới thì báo "Thiếu pin" (đúng thiết kế D-062, nhưng người dùng có thể mong nhập cả pin).
5. **Ghim vị trí nút:** lưu trong phiên, **không** lưu vào tệp JSON dự án (chưa nằm trong yêu cầu F-E; nếu cần lưu lâu dài phải thêm vào định dạng).
6. **Coverage giảm 85% → 82%:** do thêm nhiều mã UI (dialog, menu) chưa có test phủ hết; không có test nào bị bỏ qua (skip) ngoài nhánh `pdftotext` khi thiếu công cụ (máy này có).
7. **`test_ui_polish.py::test_panels_toggle`** kiểm `isVisibleTo` (trạng thái logic), không kiểm pixel thật trên màn hình.

## 8. Kết

**Chưa làm gì ngoài F-A đến F-G. Chờ người dùng duyệt.**
