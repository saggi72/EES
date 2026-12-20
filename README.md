# MS Electrical Engineering Studio (MS EES)

Desktop Engineering CAD platform for electrical engineering: **Automotive harness** (first) and **Industrial cabinet** (second), with 2D/3D CAD export (AutoCAD-first).

- Baseline plan: `MSEES-PP-001` — see `docs/baseline/`
- Current phase: **M00 — Repository & Environment Baseline** — see `docs/reports/M00-phase-report.md`
- Status: repository skeleton only; **no business logic implemented**

## Repository layout

See `docs/architecture/repo-structure.md` for the full tree and module mapping (SC/AU/IN).

## Development setup (Windows)

Requires Python 3.12.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

> **Lưu ý proxy (máy VF-SANGNM5-L):** PyPI chặn một số binary wheel (mypy, ruff) → `pip install -e ".[dev]"` có thể lỗi 403. Workaround đã kiểm chứng: wheelhouse offline + `--no-index --find-links`. Chi tiết: `docs/environment/environment-report.md` mục 7.

## Quality baseline

```powershell
.venv\Scripts\python.exe -m ruff check .
.venv\Scripts\python.exe -m ruff format --check src tests tools
.venv\Scripts\python.exe -m mypy
.venv\Scripts\python.exe -m pytest --cov=msees --cov-report=term-missing
.venv\Scripts\python.exe tools\check_dependencies.py
```

## Documentation map

| Thư mục | Nội dung |
|---|---|
| `docs/baseline/` | Tài liệu baseline đã duyệt |
| `docs/environment/` | Environment Report |
| `docs/architecture/` | Kiến trúc, cấu trúc repo |
| `docs/templates/` | Template phase report, ADR, CR, known issue, spike report, test report, RTM |
| `docs/spikes/` | Chuẩn bị và báo cáo technical spike |
| `docs/reports/` | Phase Report |
