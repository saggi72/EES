# Environment Report — M00 (WP0.1)

| Trường | Giá trị |
|---|---|
| Ngày đo | 2026-12-20 |
| Người thực hiện | AI agent (VitaCode) theo chỉ thị người dùng |
| Máy | VF-SANGNM5-L |
| Cách đo | Lệnh hệ thống: PowerShell CIM (`Get-CimInstance`), `py -0p`, `pip list`, kiểm tra thư mục/registry. Log trong M00 Phase Report. |

## 1. OS và phần cứng

| Hạng mục | Giá trị đo được |
|---|---|
| OS | Microsoft Windows 11 Pro, Version 10.0.26200, Build 26200, 64-bit |
| CPU | 13th Gen Intel Core i5-13420H, 8 core / 12 logical, 2100 MHz |
| RAM | 16.845.541.376 bytes (≈ 15,7 GiB) |
| GPU | Intel UHD Graphics (tích hợp), driver 32.0.101.7082 |
| Ổ C: | Đã dùng 316.817.481.728 bytes (≈ 295 GiB); còn trống 194.052.935.680 bytes (≈ 180,7 GiB) |

## 2. Python và công cụ

| Hạng mục | Giá trị |
|---|---|
| Python trong `.venv` (dùng cho project) | 3.12.3 (64-bit) |
| pip trong `.venv` | 23.2.1 |
| `py` launcher — các bản cài | 3.13 (mặc định), 3.12 (64-bit), 3.12-32, 3.9, 3.9-32, uv CPython 3.12.16 |
| `python` trên PATH | 3.12-32 (`...\Python312-32\python.exe`) — không dùng cho project |
| Git | 2.45.1.windows.1 |
| node/npm | không có trên máy này |
| uv | có Python do uv quản lý; binary `uv` không có trên PATH |

## 3. Công cụ quality baseline (cài trong `.venv`)

| Công cụ | Phiên bản | Ghi chú |
|---|---|---|
| ruff | 0.17.8 | lint + format |
| mypy | 2.5.0 | cài từ sdist (wheel bị proxy chặn 403 — xem Known Issue KI-001) |
| pytest | 9.2.0 | test runner |
| pytest-cov | 7.1.0 | coverage (coverage 7.18.0) |

## 4. Thư viện baseline (kiểm tra có/không)

| Thư viện | Trong `.venv` project | Trên máy (Python 3.12 global) |
|---|---|---|
| PyQt6 | không có | có — 6.12.1 |
| PySide6 | không có | có — 6.12.1 |
| Open CASCADE (pythonocc-core) | không có | không có |
| VTK | không có | không có |
| PyVista | không có | không có |
| SQLAlchemy | không có | không có |
| ezdxf | không có | không có |

## 5. Phần mềm CAD

| Phần mềm | Trạng thái |
|---|---|
| AutoCAD | **không có trên máy này** (không có thư mục Autodesk, không có `acad.exe`, không có registry key) |
| FreeCAD | có — 1.1 (`C:\Program Files\FreeCAD 1.1\bin\freecad.exe`) |
| KiCad | có — 10.0 (`C:\Program Files\KiCad`) |
| Siemens Teamcenter | có — Teamcenter13 (`C:\Program Files\Siemens\Teamcenter13`) |
| CAD 3D thương mại khác (SolidWorks/Inventor/NX/CATIA) | không thấy trong `C:\Program Files` |

## 6. Kết luận và khoảng trống

- Python 3.12.3 (64-bit) đã sẵn sàng trong `.venv`; quality baseline chạy được.
- **AutoCAD không có trên máy này** → mọi kiểm thử L3/L4 cho DXF/DWG (M09.2, M09.5) sẽ là NOT_VERIFIED cho đến khi có môi trường AutoCAD mục tiêu (OD-001).
- Chưa có Open CASCADE binding, VTK, PyVista → SPK-001 cần môi trường riêng (OD-015).
- Proxy công ty chặn một số wheel nhị phân từ PyPI (mypy wheel bị 403; đã xử lý bằng sdist) — cần lưu ý khi cài thư viện 3D ở SPK-001.
- Máy tham chiếu (OD-010) chưa được Product Owner xác nhận; số liệu trên là của máy phát triển hiện tại.

## 7. Kiểm chứng rebuild (fresh venv, 2026-12-20 18:52–18:58 UTC+7)

Thay thế một phần cho tiêu chí "máy sạch" (không có máy sạch trong phiên này). Log đầy đủ: `docs/status/logs/rebuild-test.log`.

| Bước | Kết quả | Ghi chú |
|---|---|---|
| Tạo fresh venv bằng `py -3.12 -m venv` (scratchpad) | PASSED | Python 3.12.3, pip 24.0 |
| Attempt 1: `pip install -e ".[dev]"` (quy trình tài liệu, PyPI trực tiếp) | **FAILED** | mypy wheel 403 MediaTypeBlocked |
| Attempt 2: `pip install -e ".[dev]" --no-binary mypy` | **FAILED** | ruff wheel 403 MediaTypeBlocked |
| Attempt 3: wheelhouse offline — `pip download` + `pip install --no-index --find-links` | **PASSED** | 18 file (wheel + sdist); install ExitCode 0 |
| Quality checks trong fresh venv (ruff, ruff format, mypy, pytest) | **PASSED** | 4/4 ExitCode 0 |

**Kết luận:** môi trường dựng lại được trên máy này bằng **wheelhouse offline**; quy trình PyPI trực tiếp bị proxy chặn (mypy, ruff). "Máy sạch" thật vẫn `NOT_VERIFIED`.

### Lệnh tái tạo wheelhouse (đã kiểm chứng)

```powershell
# Trong project venv (.venv) — tải wheel vào thư mục wheelhouse
.venv\Scripts\python.exe -m pip download -d wheelhouse ruff==0.17.8 pytest==9.2.0 pytest-cov==7.1.0 setuptools types-psutil types-setuptools
.venv\Scripts\python.exe -m pip download -d wheelhouse --no-binary mypy mypy==2.5.0

# Trong venv mới — cài hoàn toàn offline
<venv>\Scripts\python.exe -m pip install --no-index --find-links=wheelhouse -e ".[dev]"
```
