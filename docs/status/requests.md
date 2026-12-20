# Requests — dependency chờ duyệt (không cài trong M00)

Theo Phụ lục A4: cần dependency ngoài Plan → không cài, ghi vào đây và tiếp tục.

| ID | Dependency | Mục đích | Nguồn trong Plan | Phase cần | Trạng thái |
|---|---|---|---|---|---|
| REQ-DEP-001 | PyQt6 | Desktop UI (baseline) | Plan §5 BD-10, §10.5 | M01+ (khung UI) | **ĐÃ CÀI (M04)** — PyQt6 6.12.1 cho UI trial theo lệnh người dùng; log `m04-install-deps.log` |
| REQ-DEP-002 | pytest-qt | Test UI | Plan §10.5 (PROPOSAL) | M06+ | **ĐÃ CÀI (dev-only)** — pytest-qt 4.5.0, dùng trong `tests/ui1/` |
| REQ-DEP-003 | pythonocc-core (hoặc binding OCC khác) | 3D geometry | Plan §5 BD-12; OD-015 OPEN | SPK-001 | CHỜ DUYỆT — OD-015 chưa đóng |
| REQ-DEP-004 | VTK / PyVista | 3D visualization | Plan §5 BD-13 | SPK-001 | CHỜ DUYỆT |
| REQ-DEP-005 | SQLAlchemy (+ Alembic) | Database | Plan §5 BD-14; Alembic PROPOSAL | M02 | **ĐÃ CÀI (M02)** — SQLAlchemy 2.1.10 + Alembic 1.20.1, log `m02-install-deps.log` |
| REQ-DEP-006 | ezdxf | DXF export | Plan §10.5 (PROPOSAL) | M09.2 | CHỜ DUYỆT |
| REQ-DEP-007 | NetworkX | Graph analysis | Plan §10.5 (gán M04) | M04 | **ĐÃ CÀI (M04)** — networkx 3.7, log `m04-install-deps.log` |

## Ghi chú

- Không dependency nào ở trên được cài trong M00. M00 chỉ cần dev tools quality baseline (ruff/mypy/pytest/pytest-cov) — thuộc WP0.3, đã ghi trong decision-log D-002.
- Cảnh báo môi trường: proxy công ty chặn một số wheel nhị phân từ PyPI (mypy bị 403; xử lý bằng sdist). Khi cài thư viện 3D cho SPK-001 cần kiểm tra trước (KI-001, RSK-021 đề xuất).
