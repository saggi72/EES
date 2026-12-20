# ADR Log — MS EES

| Trường | Giá trị |
|---|---|
| Phase cập nhật gần nhất | M01 — Software Architecture (WP1.4) |
| Ngày | 2026-12-20 |
| Nguồn | MSEES-PP-001 §11 |

## 1. Bảng trạng thái

| ADR | Tiêu đề | Trạng thái | Ghi chú M01 |
|---|---|---|---|
| ADR-001 | Modular Monolith | ACCEPTED | Quy tắc R1–R4 (Architecture Spec §3) thực thi ranh giới module |
| ADR-002 | Shared Engineering Core | ACCEPTED | R1/R2 thực thi: domain không phụ thuộc lẫn nhau, shared không phụ thuộc domain |
| ADR-003 | Engineering DB as Single Source of Truth | ACCEPTED | Quy tắc truy cập DB (Spec §8) — repository theo module |
| ADR-004 | Logical/Physical Model Separation | ACCEPTED | Command model tách drawing/engineering (Spec §6) |
| ADR-005 | Engineering/Drawing/Geometry Model Separation | ACCEPTED | Contract catalog giữ 4 mô hình tách biệt |
| ADR-006 | 2D CAD Engine: QGraphicsScene/QGraphicsView | ACCEPTED (cần SPK-002) | Không đổi — chờ SPK-002 |
| ADR-007 | 3D CAD Engine: Open CASCADE + VTK/PyVista | ACCEPTED (cần SPK-001) | Không đổi — chờ SPK-001 |
| ADR-008 | CAD Export Adapter Architecture | ACCEPTED | Điểm mở rộng adapter (Spec §9) theo hợp đồng Plan §9.7 |
| ADR-009 | AutoCAD-first Compatibility | ACCEPTED | Không đổi |
| ADR-010 | DWG Adapter Strategy | DEFERRED | Không chọn SDK trong M01 |
| ADR-011 | Full Project Package | ACCEPTED | Không đổi |
| ADR-012 | Import/Export Validation | PROPOSED | Mô hình validation (Spec §5) là khung; phê duyệt sau M09.1 |
| ADR-013 | Revision and Release Management | PROPOSED | Prototype ở M02, hoàn thiện M24 |
| ADR-014 | Plugin/Adapter Extension Strategy | PROPOSED | Plugin động DEFERRED; adapter nội bộ qua registry |
| ADR-015 | Project File Format và Migration | PROPOSED | OD-013 còn mở — chưa chốt định dạng file project |

## 2. Ghi chú M01

- **Không có thay đổi trạng thái ADR trong M01** — chỉ xác nhận tính nhất quán với Architecture Spec v1.
- ADR-012..015 giữ PROPOSED đúng lộ trình validation của Plan §11.
- Mọi thay đổi trạng thái sau này phải qua Change Request (Plan §24.4) và ghi ngày + lý do.
