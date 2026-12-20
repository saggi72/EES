# Pending Items — Tồn đọng M00 (remark)

| Trường | Giá trị |
|---|---|
| Cập nhật | 2026-12-20 18:56 (UTC+7) |
| Người cập nhật | AI agent (VitaCode) |
| Nguyên tắc | Chỉ đóng mục khi có bằng chứng chạy thật; không làm tròn kết quả |

## 1. Đã chạy được trong phiên này (nâng mức kiểm chứng)

| # | Hạng mục | Trước | Sau | Bằng chứng |
|---|---|---|---|---|
| C-01 | Editable install theo tài liệu (`pip install -e ".[dev]"`) | chưa kiểm chứng | **PASSED** | `docs/status/logs/editable-install.log` |
| C-02 | CI smoke run local (đúng 4 bước `ci.yml`) | NOT_VERIFIED | **PASSED (local)** | `docs/status/logs/ci-local-run.log` |
| C-03 | Rebuild test fresh venv (thay thế một phần "máy sạch") | NOT_VERIFIED | **PASSED (wheelhouse offline)** | `docs/status/logs/rebuild-test.log` |

## 2. Tồn đọng — cần người dùng hoặc môi trường ngoài

| # | Hạng mục | Trạng thái | Lý do tồn đọng | Cần gì để đóng | Remark |
|---|---|---|---|---|---|
| P-01 | Kiểm chứng "máy sạch" (Acceptance Criteria M00) | NOT_VERIFIED | Không có máy sạch/VM | Máy sạch cài theo README + wheelhouse | Fresh venv đã PASSED; khác biệt còn lại: OS/driver/cache máy |
| P-02 | CI chạy thật trên remote | NOT_VERIFIED | Chưa có remote repository | Tạo remote + push + chạy Actions | Các bước đã PASSED local (C-02) |
| P-03 | AutoCAD L3/L4 (OD-001) | NOT_VERIFIED | AutoCAD không có trên máy này | Môi trường AutoCAD mục tiêu | Thuộc M09.2+; không thuộc M00 |
| P-04 | FEG-0 mục 2–6 | UNCONFIRMED (gate M00 đã duyệt 19:03, nhưng các mục này vẫn mở) | Người dùng vắng mặt | Người dùng xác nhận/đóng từng mục trước M01 (FEG-1) | `docs/status/feg0.md` |
| P-05 | SPK-001 / SPK-005 / SPK-006 / SPK-007 / SPK-008 / SPK-009 | NOT_STARTED (prep only) | Cần môi trường thư viện 3D + dữ liệu mẫu | Lệnh rõ ràng + môi trường | `docs/spikes/` |
| P-06 | OCC binding, VTK/PyVista trong `.venv` | CHỜ DUYỆT (OD-015) | Chưa cần cho các phase đã làm | Duyệt `requests.md` | PyQt6/pytest-qt/SQLAlchemy/Alembic/ezdxf/openpyxl/PyYAML/svgwrite/reportlab **đã cài** theo phase |
| P-07 | Commit git đầu tiên | **DONE** — commit `5d7d082` + nhánh `night-2026-12-20` (2026-12-20 22:10) | — | — | Backup trước phiên đêm; `.idea/` vẫn staged (KI-002) |
| P-08 | `main.py` xóa hay giữ | CHỜ QUYẾT ĐỊNH | File của người dùng | Người dùng quyết định | KI-003 |
| P-09 | Environment Report duyệt (Exit Criteria M00) | **CLOSED** — người dùng phê duyệt gate M00 lúc 19:03 (UTC+7) | — | — | M00 vẫn `PARTIAL` do các mục NOT_VERIFIED còn lại (P-01, P-02, P-03) |
| P-10 | Proxy chặn binary wheel từ PyPI | OPEN | Hạ tầng mạng công ty | Mirror nội bộ hoặc wheelhouse chuẩn hóa | RSK-021 (đề xuất); wheelhouse đã kiểm chứng (C-03); ezdxf phải cài từ sdist |
| P-11 | M09.5 DWG Technical Spike | NOT_STARTED | ADR-010 DEFERRED — không chọn SDK | Người dùng quyết ADR-010 | Không chọn SDK trong phiên này |
| P-12 | M19 Machine & CAD Adapters | NOT_STARTED | OD-006 open — chưa có máy đích | Cung cấp máy đích + định dạng | `docs/reports/M19-M25-phase-report.md` |
| P-13 | STEP/IGES export (M23.2) | NOT_VERIFIED | OCC wheel (cadquery-ocp) bị proxy chặn 403 | Mirror nội bộ hoặc môi trường khác | GLB PASSED (thuần Python); VTK PASSED |
| P-14 | DXF L3/L4 trên AutoCAD | **HOÃN THEO CHỈ THỊ** — AutoCAD chưa tải được | Môi trường AutoCAD mục tiêu | DXF L2 PASSED; ưu tiên topology kéo thả trước (D-043) |
| P-17 | CAD export nâng cao (DXF L3/L4, DWG, STEP/IGES) | **HOÃN THEO CHỈ THỊ** — phát triển sau | AutoCAD + OCC mirror | Topology kéo thả đã hoàn thành thay thế |
| P-15 | GUI installer + soak 8h | NOT_VERIFIED | SPK-006 probe PASSED; GUI build chưa thử | Build GUI full-stack + máy sạch | Exe probe 8MB chạy độc lập |
| P-16 | CR-001 sub-phase (M08.S, M09.1.DXF, M15.JIG, M24.FILE) | **ĐÃ TRIỂN KHAI** | — | Duyệt đưa vào roadmap chính thức | `test_cr001_features.py` (11 test PASSED — sửa từ "12" theo self-audit F-A) |

## 3. Ghi chú

- Wheelhouse hiện nằm trong scratchpad phiên (temp, ngoài repo): `...\scratchpad\wheelhouse` — có thể tái tạo bằng lệnh ghi trong `docs/environment/environment-report.md` mục 7.
- Không dependency mới nào được thêm vào project; wheelhouse chỉ chứa các package đã có trong `pyproject.toml` + build tools chuẩn (setuptools, types-psutil, types-setuptools).
