# Test fixtures

Fixture có ID dạng `FX-<nhóm>-<số>` (Plan §21.4). Mỗi fixture ghi nguồn, phiên bản và đáp án kỳ vọng; fixture thật phải được làm sạch dữ liệu nhạy cảm (AS-04).

## FX-DEV (M03 — Device Engineering Model)

| ID | Nội dung | Nguồn | Phiên bản | Đáp án kỳ vọng |
|---|---|---|---|---|
| FX-DEV-01 | Xe nhỏ: ECU-Engine (4 pin), FuseBox-Front (3 terminal), Sensor-MAP (3 pin) | Synthetic — không phải dữ liệu OEM thật (AS-04 chưa có) | 1 | 3 device, 3 connector, 7 pin, 3 terminal, 10 endpoint |
| FX-DEV-02 | Tủ nhỏ: Contactor-K1 (6 terminal), PLC-S7 (4 pin), TerminalStrip-XT1 (8 terminal) | Synthetic — không phải dữ liệu xưởng thật | 1 | 3 device, 3 connector, 4 pin, 14 terminal, 18 endpoint |

Builder: `tests/fixtures/fx_dev.py`. Mọi part trong fixture đều `UNVERIFIED` (RSK-018).
