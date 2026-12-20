# DB Benchmark Report — SPK-002 (DB part) · M02 · WP2.6

| Trường | Giá trị |
|---|---|
| Ngày đo | 2026-12-20 19:11 (UTC+7) |
| Máy đo | VF-SANGNM5-L — Windows 11 Pro 26200, i5-13420H (8C/12T), 16 GB RAM, SSD (ổ C) |
| Phần mềm | Python 3.12.3, SQLAlchemy 2.1.10, Alembic 1.20.1, SQLite (stdlib) |
| Cách đo | `tools/benchmark_db.py` — `time.perf_counter()`, 3 lần chạy, báo min + median |
| Log | `docs/status/logs/m02-benchmark.log` |
| Trạng thái | PASSED (đo thật, không phải ước lượng) |

## Kết quả (10.000 dòng `setting`, 3 lần chạy)

| Phép đo | Min | Median |
|---|---|---|
| Tạo project mới (migration 0001+0002) | 33,0 ms | 36,6 ms |
| Bulk insert 10.000 dòng (batch 1.000) | 33,9 ms | 43,4 ms |
| Save (commit) | 5,0 ms | 5,3 ms |
| Canonical dump + checksum SHA-256 | 48,5 ms | 60,5 ms |
| `PRAGMA integrity_check` | 2,6 ms | 2,9 ms |
| Count query | 0,6 ms | 0,9 ms |
| Mở lại project | 7,9 ms | 8,1 ms |

## Nhận xét

- SQLite đáp ứng tốt ở quy mô 10.000 dòng cho các thao tác vòng đời project; chưa thấy điểm nghẽn ở mức DB cho M02.
- Đây **chưa phải** benchmark SPK-002 đầy đủ: SPK-002 còn phần QGraphicsView (entity/fps) và project lớn hơn nhiều (ngưỡng Plan: mở project ≤10 s, 20.000 entity canvas — Plan §8.1). Ngưỡng chính thức vẫn là PROPOSAL chờ SPK-002 đầy đủ ở M06.
- Số đo chỉ đại diện máy này; máy tham chiếu chính thức là OD-010 (chưa xác nhận).

## Tái lập

```powershell
.venv\Scripts\python.exe tools\benchmark_db.py
```
