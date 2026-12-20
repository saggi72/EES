# CR-001 Impact Matrix

| Trường | Giá trị |
|---|---|
| Document ID | CR-001-impact-matrix |
| Ngày lập | 2026-12-20 |
| CR tham chiếu | CR-001 |
| Baseline | MSEES-PP-001 (file `docs/baseline/`, ghi 0.1 DRAFT/PROPOSED) |

## 1. Ma trận R1–R5

| Yêu cầu | REQ | Module | Phase | RSK | ADR | OD | TC |
|---|---|---|---|---|---|---|---|
| **R1** Schematic Editor kéo thả | REQ-SCH-001..005 | SC-14 (mới), SC-06, SC-04, SC-03 | M06–M08 + M08.S (đề xuất) | RSK-026, RSK-003 | ADR-016 | OD-004 | TC-SCH-001..003 |
| **R2** Dây/pin theo bảng, Excel + JSON | REQ-WIRE-001..004, REQ-XLS-001..002, REQ-JSN-001..002 | SC-05, SC-03, SC-10, SC-11 | M05, M09.1 | RSK-024 | — | OD-021, OD-022 | TC-WIRE-001..002, TC-XLS-002, TC-JSN-002 |
| **R3** Nhập từ CAD (DXF) | REQ-CADIMP-001..003 | SC-10, SC-14 | M09.1 + M09.1.DXF (đề xuất) | RSK-022, RSK-027 | ADR-017, ADR-020 | OD-019, OD-020, OD-025 | TC-CADIMP-001..003 |
| **R4** Chế độ JIG | REQ-JIG-001..005 | SC-15 (mới), SC-04, SC-08, SC-06 | M13–M15 + M15.JIG (đề xuất) | RSK-025, RSK-023 | ADR-018 | OD-023, OD-024 | TC-JIG-001..003 |
| **R5** Quản lý dự án và tệp | REQ-FILE-001..002 | SC-16 (mới), SC-01, SC-11 | M02, M09.4, M24 + M24.FILE (đề xuất) | RSK-013 | ADR-019 | OD-013 | TC-FILE-001..002 |

## 2. Chi tiết theo REQ

| REQ | Ưu tiên | Module | Phase | RSK liên quan | ADR | OD | TC |
|---|---|---|---|---|---|---|---|
| REQ-SCH-001 | MUST | SC-14 | M08.S | RSK-026 | ADR-016 | OD-004 | TC-SCH-001 |
| REQ-SCH-002 | MUST | SC-14, SC-04 | M08.S | RSK-003 | ADR-016 | — | TC-SCH-002 |
| REQ-SCH-003 | MUST | SC-14 | M08.S | RSK-003 | ADR-016 | OD-004 | TC-SCH-001 |
| REQ-SCH-004 | MUST | SC-14, SC-06 | M08.S | RSK-003 | ADR-016 | — | TC-SCH-003 |
| REQ-SCH-005 | SHOULD | SC-14 | M08.S | RSK-023 | ADR-016 | OD-004 | TC-SCH-001 |
| REQ-WIRE-001 | MUST | SC-05 | M05 | RSK-024 | — | OD-021, OD-022 | TC-WIRE-001 |
| REQ-WIRE-002 | MUST | SC-03 | M05 | RSK-024 | — | OD-021 | TC-WIRE-001 |
| REQ-WIRE-003 | MUST | SC-10, SC-11 | M09.1 | RSK-024 | — | OD-021 | TC-WIRE-002, TC-XLS-002, TC-JSN-002 |
| REQ-WIRE-004 | SHOULD | SC-05 | M05 | RSK-024 | — | OD-021 | TC-WIRE-001 |
| REQ-CADIMP-001 | MUST | SC-10 | M09.1.DXF | RSK-022 | ADR-017 | OD-019 | TC-CADIMP-001 |
| REQ-CADIMP-002 | MUST | SC-10 | M09.1.DXF | RSK-022 | ADR-017 | OD-019 | TC-CADIMP-002 |
| REQ-CADIMP-003 | MUST | SC-10 | M09.1.DXF | RSK-022 | ADR-017 | OD-019 | TC-CADIMP-003 |
| REQ-JIG-001 | MUST | SC-15 | M15.JIG | RSK-025 | ADR-018 | OD-023 | TC-JIG-001 |
| REQ-JIG-002 | MUST | SC-15 | M15.JIG | RSK-025 | ADR-018 | OD-023 | TC-JIG-002 |
| REQ-JIG-003 | SHOULD | SC-15 | M15.JIG | RSK-023 | ADR-018 | OD-024 | TC-JIG-001 |
| REQ-JIG-004 | MUST | SC-15, SC-08 | M15.JIG | RSK-025 | ADR-018 | OD-023 | TC-JIG-003 |
| REQ-JIG-005 | MUST | SC-15, SC-04 | M15.JIG | RSK-025 | ADR-018 | OD-023 | TC-JIG-003 |
| REQ-FILE-001 | MUST | SC-16 | M24.FILE | RSK-013 | ADR-019 | OD-013 | TC-FILE-001 |
| REQ-FILE-002 | MUST | SC-16, SC-11 | M24.FILE | RSK-013 | ADR-019 | OD-013 | TC-FILE-002 |
| REQ-XLS-001 | MUST | SC-10, SC-11 | M09.1 | RSK-024 | — | OD-021 | TC-XLS-002 |
| REQ-XLS-002 | MUST | SC-10 | M09.1 | RSK-024 | — | OD-021 | TC-XLS-002 |
| REQ-JSN-001 | MUST | SC-10, SC-11 | M09.1 | RSK-024 | — | OD-021 | TC-JSN-002 |
| REQ-JSN-002 | SHOULD | SC-11 | M09.1 | RSK-024 | — | OD-021 | TC-JSN-002 |

## 3. ID mới (không trùng ID cũ)

| Loại | ID mới | Số lượng |
|---|---|---|
| REQ | SCH-001..005, WIRE-001..004, CADIMP-001..003, JIG-001..005, FILE-001..002, XLS-001..002, JSN-001..002 | 23 |
| Module | SC-14, SC-15, SC-16 | 3 |
| ADR | ADR-016..020 (PROPOSED) | 5 |
| RSK | RSK-022..027 | 6 |
| OD | OD-019..025 | 7 |
| AS | AS-06..10 | 5 |
| TC | SCH-001..003, WIRE-001..002, CADIMP-001..003, JIG-001..003, FILE-001..002, XLS-002, JSN-002 | 15 |
| SPK | SPK-008, SPK-009 | 2 |
| Sub-phase | M08.S, M09.1.DXF, M15.JIG, M24.FILE (đề xuất) | 4 |
| DEP | DEP-09, DEP-10, DEP-11 | 3 |

## 4. Kiểm tra không trùng ID

| Nhóm ID hiện có (Plan 1.0) | Dải đã dùng | Dải CR-001 | Kết luận |
|---|---|---|---|
| REQ-FR/ENG/IMP/MFG/REV/UI/NFR/SEC/CAD/EXP | 001..019 (tùy nhóm) | Nhóm mới SCH/WIRE/CADIMP/JIG/FILE/XLS/JSN | Không trùng |
| ADR | 001..015 | 016..020 | Không trùng |
| RSK | 001..020 (+ RSK-021 đề xuất ở M00) | 022..027 | Không trùng |
| OD | 001..018 | 019..025 | Không trùng |
| AS | 01..05 | 06..10 | Không trùng |
| TC | CAD-001..012, PKG-001..002, REV-001, DAT-001, XLS-001, JSN-001 | SCH/WIRE/CADIMP/JIG/FILE mới; XLS-002, JSN-002 nối tiếp | Không trùng |
| SPK | 001..007 | 008..009 | Không trùng |
| Module | SC-01..13, AU-01..09, IN-01..08 | SC-14..16 | Không trùng |
