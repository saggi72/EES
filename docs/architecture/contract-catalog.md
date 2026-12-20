# Contract Catalog — MS EES (M01)

| Trường | Giá trị |
|---|---|
| Phase | M01 — Software Architecture (WP1.1) |
| Trạng thái | PROPOSAL — chữ ký chi tiết được đặc tả theo từng phase (M02+) |
| Nguồn | MSEES-PP-001 §12 (Module Breakdown) |

**Quy ước:** mọi contract là mức khái niệm; operations là tên hành vi dự kiến, không phải code. Mỗi module chỉ sở hữu dữ liệu của mình; module khác truy cập qua contract.

## 1. Shared Core (SC-01..SC-13)

| Module | Contract | Operations (conceptual) | Owned data | Depends on | REQs |
|---|---|---|---|---|---|
| SC-01 Project Manager | ProjectService | create, open, save, close, snapshot, backup, integrity_check | Metadata, project settings | Persistence | FR-001, SEC-002, SEC-003 |
| SC-02 Device/Component DB | DeviceRepository | add_device, update_device, delete_device (cascade), find_devices | Device, Part | SC-01 | FR-002 |
| SC-03 Connector/Terminal/Pin | EndpointRef | add_connector, add_terminal, add_pin, resolve_endpoint, list_endpoints | Connector, Terminal, Pin | SC-02 | FR-002, FR-003 |
| SC-04 Connectivity Graph | ConnectivityService | connect, disconnect, trace_net, query_path, list_dangling | Net, Connection | SC-03 | FR-003, FR-005, ENG-003 |
| SC-05 Wire/Cable Engine | WireRules | create_wire, validate_wire, convert_units | Wire type, Cable, Core | SC-04 | FR-004, ENG-004, ENG-005 |
| SC-06 Drawing Engine | DrawingService, DrawingCommand | create_sheet, add_symbol, move_entity, undo, redo, update_from_engineering | Sheet, Layer, SymbolInstance, Annotation | SC-04, SC-13 | FR-013..015, ENG-002 |
| SC-07 Geometry Engine | GeometryService | create_route, place_device, check_collision, compute_length | Geometry object, Route | SC-04, Open CASCADE | FR-010, FR-012 |
| SC-08 Validation Engine | Rule, ValidationReport | register_rule, run(model, profile) | Rule definition, results | SC-04 | FR-016, ENG-007 |
| SC-09 BOM/Revision Engine | RevisionService, BomService | create_revision, diff, build_bom | BOM snapshot, Revision | SC-02, SC-04 | FR-017, REV-001..003 |
| SC-10 Import/Export Framework | ImportPipeline | detect_format, map_fields, preview, validate, commit (transactional), rollback | Import session, mapping template | SC-08 | IMP-001..007 |
| SC-11 CAD Export Engine | ExportAdapter, ExportOrchestrator | supports, validate_input, export, describe; run_job, cancel | Export profile, export history | SC-06, SC-07, SC-08 | CAD-*, EXP-* |
| SC-12 Reporting Engine | ReportService | render(template, model, revision) | Report template | SC-11 | FR-019 |
| SC-13 Library Manager | LibraryService | search, get, verification_status | Library item, symbol definition, verification status | SC-02, SC-03 | FR-018 |

## 2. Automotive (AU-01..AU-09)

| Module | Contract | Operations (conceptual) | Owned data | Depends on | REQs |
|---|---|---|---|---|---|
| AU-01 EE Architecture | EEArchitectureService | define_function, define_system, define_zone | Function, System, Zone | SC-04 | — (M10) |
| AU-02 ECU Manager | EcuService | add_ecu, assign_signal, list_ecus | ECU, ECU pin assignment | SC-03 | FR-007 |
| AU-03 LV/HV Power | PowerService | add_source, create_power_net, assign_load | Power net, Power source | SC-04, AU-02 | ENG-008 |
| AU-04 Fuse/Relay/Protection | ProtectionService | add_fuse, add_relay, check_protection_chain | Fuse, Relay, Protection rule | AU-03 | FR-006 |
| AU-05 Network Architecture | NetworkService | add_bus, add_node, add_gateway, validate_topology | Bus, Network node, Gateway | AU-02 | FR-008 |
| AU-06 Harness Topology | HarnessTopologyService | create_harness, add_branch, add_splice, assign_wire_to_branch, add_clip, add_fixing_point | Harness, Branch, Clip, Fixing point | SC-04, SC-05 | FR-005, FR-009 |
| AU-07 Harness Geometry | HarnessGeometryService | route_branch, compute_wire_length | Route, Length result | AU-06, SC-07 | FR-010 |
| AU-08 Harness Drawing | HarnessDrawingService | layout_harness, add_length_table | Harness sheet, Table layout | AU-06, SC-06 | — (M15) |
| AU-09 Harness Manufacturing | HarnessMfgService | build_cut_list, build_processing_list, build_bom, build_instruction, build_inspection | Cut list, Strip/Crimp data, Instruction, Inspection | AU-06, AU-07, SC-09 | MFG-001..003 |

## 3. Industrial (IN-01..IN-08)

| Module | Contract | Operations (conceptual) | Owned data | Depends on | REQs |
|---|---|---|---|---|---|
| IN-01 Electrical Schematic | SchematicService | create_schematic_sheet, add_power_circuit, add_control_circuit, cross_reference | Schematic sheet, Cross-reference | SC-04, SC-06 | — (M20) |
| IN-02 PLC/IO | PlcIoService | add_plc, add_io_module, map_channel | PLC, IO module, IO channel, Field device | SC-03, SC-04 | FR-011 |
| IN-03 Protection/Power | IndustrialPowerService | add_protection_device, create_power_circuit | Protection device, Power circuit | SC-04, SC-05 | — (M20) |
| IN-04 Terminal Engineering | TerminalPlanService | create_terminal_strip, add_terminal, add_jumper, build_terminal_plan | Terminal strip, Jumper | SC-03, SC-04 | MFG-004 |
| IN-05 Cabinet Manager | CabinetService | create_cabinet, add_enclosure, add_backplate, add_rail, add_duct, place_device | Cabinet, Enclosure, Backplate, Rail, Duct | SC-02 | — (M22) |
| IN-06 Panel Layout | PanelLayoutService | layout_panel, check_overlap | Panel layout sheet | IN-05, SC-06 | — (M22) |
| IN-07 Cabinet 3D | Cabinet3DService | place_device_3d, check_clearance, check_collision | 3D placement, Clearance result | IN-05, SC-07 | FR-012 |
| IN-08 Cabinet Manufacturing | CabinetMfgService | build_drilling_plan, build_cut_lists, build_label_list, build_bom, build_instruction | Drilling plan, Cut list, Label list, Instruction | IN-07, SC-09 | MFG-004, MFG-005 |

## 4. Ghi chú

- 30 module đúng theo Plan §12 (13 Shared Core + 9 Automotive + 8 Industrial).
- Contract chưa được review bởi người dùng → Acceptance "Mỗi module có contract được review" ở trạng thái `NOT_VERIFIED` cho đến khi có ký duyệt.
- Thay đổi contract sau M01 phải qua Change Request (Plan §24.4).
