# M00 Phase Report — Repository & Environment Baseline

> Bản báo cáo cuối của phiên tự chạy: `docs/status/m00-report.md` (theo Phụ lục A8). File này là Phase Report deliverable của M00.

| Trường | Giá trị |
|---|---|
| Phase | M00 — Repository & Environment Baseline |
| Ngày | 2026-12-20 |
| Người thực hiện | AI agent (VitaCode) theo chỉ thị người dùng |
| Trạng thái | PARTIAL |

## 1. Kết luận

M00 PARTIAL — toàn bộ deliverable đã tạo và quality baseline chạy PASSED có log; còn chờ Product Owner duyệt Environment Report và kiểm chứng "máy sạch" (NOT_VERIFIED).

## 2. Bảng deliverable

| Deliverable (Plan §18) | Trạng thái | Bằng chứng |
|---|---|---|
| Environment Report (WP0.1) | DONE | `docs/environment/environment-report.md`; số liệu đo thật từ PowerShell CIM + `py -0p` + `pip list` |
| Tài liệu cấu trúc repo (WP0.2) | DONE | `docs/architecture/repo-structure.md`; cây `src/msees/` 36 package skeleton |
| Quality baseline (WP0.3) | PASSED | ruff 0.17.8: "All checks passed!"; ruff format: "38 files already formatted"; mypy 2.5.0: "Success: no issues found in 36 source files"; pytest 9.2.0: "1 passed", coverage 100% |
| Bộ template (WP0.4) | DONE | `docs/templates/` — 7 file: phase-report, adr, change-request, known-issue, spike-report, test-report, rtm |
| Chuẩn bị SPK-001/SPK-006 (WP0.5) | DONE (prep only) | `docs/spikes/spk-001-prep.md`, `docs/spikes/spk-006-prep.md` — NOT_STARTED, chỉ chuẩn bị + lập lịch |
| CI cơ bản | NOT_VERIFIED | `.github/workflows/ci.yml` đã tạo; chưa có remote repository để chạy |

## 3. Đối chiếu Acceptance Criteria (Plan §18)

| Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|
| Môi trường dựng lại được từ tài liệu trên máy sạch | NOT_VERIFIED (máy sạch thật) — fresh venv rebuild PASSED bằng wheelhouse | `docs/status/logs/rebuild-test.log`; quy trình PyPI trực tiếp FAILED do proxy (mypy/ruff 403) |
| Test khung chạy PASSED | PASSED | pytest 9.2.0, 1 passed in 0.51s (log mục 5) |
| Không có code nghiệp vụ | PASSED | Chỉ skeleton package + 1 smoke test; không logic nghiệp vụ |

## 4. Cây thư mục đã tạo

```text
MS EES/
├── .github/workflows/ci.yml
├── docs/
│   ├── baseline/README.md
│   ├── environment/environment-report.md
│   ├── architecture/repo-structure.md
│   ├── templates/ (7 template)
│   ├── spikes/spk-001-prep.md, spk-006-prep.md
│   └── reports/M00-phase-report.md
├── src/msees/
│   ├── __init__.py, py.typed
│   ├── shared/ (13 module package SC-01..SC-13)
│   ├── automotive/ (9 module package AU-01..AU-09)
│   ├── industrial/ (8 module package IN-01..IN-08)
│   ├── persistence/
│   └── presentation/
├── tests/
│   ├── test_smoke.py
│   ├── unit/, component/, fixtures/
├── pyproject.toml
├── README.md
├── .gitignore
└── .editorconfig
```

## 5. Test evidence

Chạy ngày 2026-12-20 trên VF-SANGNM5-L (Windows 11 Pro 26200, Python 3.12.3 trong `.venv`):

```text
.venv\Scripts\python.exe -m ruff check .
→ All checks passed!

.venv\Scripts\python.exe -m ruff format --check src tests
→ 38 files already formatted

.venv\Scripts\python.exe -m mypy
→ Success: no issues found in 36 source files

.venv\Scripts\python.exe -m pytest --cov=msees --cov-report=term-missing
→ 1 passed in 0.51s; TOTAL coverage 100% (1 stmt)
```

## 6. Known Issues

| ID | Mức độ | Mô tả | Cách tránh | Người chấp nhận |
|---|---|---|---|---|
| KI-001 | Medium | Proxy công ty chặn wheel nhị phân PyPI (mypy 403 MediaTypeBlocked) | Cài từ sdist (`--no-binary mypy`) — đã áp dụng thành công | Chờ duyệt |
| KI-002 | Low | `.idea/` đang staged sẵn trong git index từ trước M00; `.gitignore` mới không unstage | Cân nhắc `git rm --cached -r .idea` trước commit đầu | Chờ duyệt |
| KI-003 | Low | `main.py` (file mẫu PyCharm) còn ở root; chưa xóa | Đã loại khỏi ruff; chờ người dùng quyết định xóa | Chờ duyệt |
| KI-004 | Low | CI workflow chưa chạy thật | Cần remote repository/runner | Chờ duyệt |
| KI-005 | Medium | "Môi trường dựng lại được trên máy sạch" chưa kiểm chứng | Cần máy sạch để cài lại theo tài liệu | Chờ duyệt |
| KI-006 | Low | Bản chính thức MSEES-PP-001 chưa nằm trong `docs/baseline/` | Product Owner xuất file Markdown chính thức | Chờ duyệt |
| KI-007 | Medium | FEG-0 chưa được xác nhận từng mục; M00 thực thi theo chỉ thị "tự làm, không hỏi lại" của người dùng | Ghi nhận ASSUMPTION; cần xác nhận FEG-0 trước M01 | Chờ duyệt |

## 7. Rủi ro mới (đề xuất bổ sung Risk Register)

| ID | Mô tả | Prob. | Impact | Mitigation |
|---|---|---|---|---|
| RSK-021 (đề xuất) | Proxy/network công ty chặn tải wheel nhị phân từ PyPI — ảnh hưởng cài thư viện 3D cho SPK-001/SPK-006 | High | Medium | Dùng sdist, pip cache, hoặc mirror nội bộ; ghi nhận trong spike prep |

Ghi chú: máy dev không có AutoCAD (thuộc OD-001/RSK-005 đã có trong Plan); GPU tích hợp Intel UHD (liên quan OD-010 máy tham chiếu, RSK-007/RSK-008).

## 8. Change Request

Không có. Dev dependencies ruff/mypy/pytest/pytest-cov thuộc phạm vi WP0.3 (lint/test/coverage), không phải runtime dependency.

## 9. Open Decisions bị ảnh hưởng

| OD | Việc cần người dùng làm |
|---|---|
| OD-010 | Xác nhận máy tham chiếu (Windows, GPU, RAM); số liệu máy hiện tại đã ghi trong Environment Report |
| OD-011 | Cung cấp nhân lực/thời gian — FEG-0 vẫn mở |
| OD-015 | Chưa có Open CASCADE binding trên máy; cần hướng đánh giá trước SPK-001 |
| OD-016 | Chưa có kết luận license; `pyproject.toml` chưa khai license |
| OD-001 | AutoCAD không có trên máy này; cần môi trường kiểm thử L3/L4 |
| OD-007 | SPK-006 prep đã ghi nhận điều kiện |

## 10. Việc chưa làm và lý do

- Kiểm chứng "máy sạch" — không có máy sạch trong M00 (NOT_VERIFIED).
- CI chạy thật — chưa có remote repository.
- SPK-001/SPK-006 — ngoài phạm vi M00 (chỉ chuẩn bị + lập lịch).
- Lưu bản chính thức MSEES-PP-001 vào `docs/baseline/` — cần người dùng xuất file chính thức.
- Commit git — chưa được yêu cầu.
- FEG-0 — chưa xác nhận từng mục; thực thi theo chỉ thị mới nhất của người dùng (ASSUMPTION).

## 11. Xác nhận

M00 xong không tự động kéo theo M01; chờ phê duyệt gate của người dùng.
