# M00 Scope — trích đúng như Plan viết

| Trường | Giá trị |
|---|---|
| Nguồn | MSEES-PP-001, mục 18 "Detailed Phase Plans" → "M00 — Repository & Environment Baseline" |
| File nguồn | `docs/baseline/MS EES - Project Plan tong the.md` (dòng 1082–1095) |
| Ngày trích | 2026-12-20 |

## Nội dung M00 (nguyên văn từ Plan)

> ### M00 — Repository & Environment Baseline
>
> - **Objective:** Thiết lập môi trường và baseline chất lượng để các phase sau lặp lại được.
> - **Scope:** Kiểm kê môi trường Windows, Python 3.12, PyQt6, công cụ build; cấu trúc repo; lint/format/type-check; khung test; CI cơ bản; mẫu tài liệu.
> - **Prerequisites:** Baseline mục 5 được duyệt; quyền truy cập máy phát triển và phần mềm cần kiểm tra.
> - **Dependencies:** Không.
> - **Work Packages:** WP0.1 kiểm kê môi trường và phiên bản; WP0.2 cấu trúc repo đề xuất theo module; WP0.3 quality baseline (lint, test khung, báo cáo coverage); WP0.4 template phase report/ADR/test report/Change Request; WP0.5 chuẩn bị môi trường cho SPK-001 và SPK-006.
> - **Deliverables:** Environment Report; tài liệu cấu trúc repo; cấu hình quality baseline; bộ template.
> - **Acceptance Criteria:** Môi trường dựng lại được từ tài liệu trên máy sạch; test khung chạy PASSED; không có code nghiệp vụ.
> - **Test Strategy:** Cài lại trên máy sạch; CI smoke test.
> - **Exit Criteria:** Environment Report được duyệt + DoD chung.
> - **Risks:** RSK-007, RSK-019 (khác biệt môi trường).
> - **Complexity:** Low.
> - **Open Decisions:** OD-010, OD-011, OD-015, OD-016.

## Bổ sung từ Master Prompt §5 (template)

Master Prompt §5 liệt kê template: báo cáo phase, ADR, Change Request, Known Issue, báo cáo spike, RTM. Hợp với Plan WP0.4 (phase report/ADR/test report/Change Request) → bộ template thực hiện gồm **7 file**:

1. phase-report.md
2. adr.md
3. change-request.md
4. known-issue.md
5. spike-report.md
6. test-report.md
7. rtm.md

## Đối chiếu nhanh (chi tiết trong `m00-report.md`)

| Deliverable | File |
|---|---|
| Environment Report | `docs/environment/environment-report.md` |
| Tài liệu cấu trúc repo | `docs/architecture/repo-structure.md` |
| Cấu hình quality baseline | `pyproject.toml` + log trong `docs/status/logs/` |
| Bộ template | `docs/templates/` (7 file) |
| WP0.5 chuẩn bị SPK-001/SPK-006 | `docs/spikes/spk-001-prep.md`, `docs/spikes/spk-006-prep.md` |
