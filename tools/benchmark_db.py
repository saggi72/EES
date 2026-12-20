"""SPK-002 (DB part): SQLite benchmark for MS EES project files (M02 · WP2.6).

Measures create/open/save/integrity/query times and bulk insert throughput on
this machine. Run from the repository root:

    .venv\\Scripts\\python.exe tools\\benchmark_db.py
"""

from __future__ import annotations

import statistics
import tempfile
import time
from pathlib import Path

from sqlalchemy import func, insert, select, text

from msees.persistence.dump import dump_checksum
from msees.persistence.models import Setting
from msees.shared.project.service import ProjectService

ROWS = 10_000
BATCH = 1_000
REPEAT = 3


def _ms(start: float) -> float:
    return (time.perf_counter() - start) * 1000.0


def _summarize(samples: list[float]) -> str:
    return f"min {min(samples):8.1f} ms | median {statistics.median(samples):8.1f} ms"


def main() -> None:
    """Run the benchmark and print a result table."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)

        create_samples: list[float] = []
        open_samples: list[float] = []
        integrity_samples: list[float] = []
        query_samples: list[float] = []
        checksum_samples: list[float] = []
        insert_samples: list[float] = []
        save_samples: list[float] = []

        for run in range(REPEAT):
            service = ProjectService()
            path = tmp_path / f"bench-{run}.msees"

            start = time.perf_counter()
            handle = service.create(path, "Benchmark")
            create_samples.append(_ms(start))

            rows = [
                {"project_id": handle.project_id, "key": f"k{i}", "value": f"v{i}"}
                for i in range(ROWS)
            ]
            start = time.perf_counter()
            for offset in range(0, ROWS, BATCH):
                handle.session.execute(insert(Setting), rows[offset : offset + BATCH])
            insert_samples.append(_ms(start))

            start = time.perf_counter()
            service.save()
            save_samples.append(_ms(start))

            start = time.perf_counter()
            dump_checksum(handle.engine)
            checksum_samples.append(_ms(start))

            start = time.perf_counter()
            with handle.engine.connect() as connection:
                connection.execute(text("PRAGMA integrity_check")).scalar()
            integrity_samples.append(_ms(start))

            start = time.perf_counter()
            with handle.engine.connect() as connection:
                connection.execute(select(func.count()).select_from(Setting)).scalar()
            query_samples.append(_ms(start))

            service.close()

            start = time.perf_counter()
            reopened = ProjectService()
            reopened.open(path)
            open_samples.append(_ms(start))
            reopened.close()

        print(f"MS EES DB benchmark — {ROWS} rows, {REPEAT} runs, SQLite via SQLAlchemy")
        print(f"create project          : {_summarize(create_samples)}")
        print(f"bulk insert {ROWS} rows  : {_summarize(insert_samples)}")
        print(f"save (commit)           : {_summarize(save_samples)}")
        print(f"canonical dump checksum : {_summarize(checksum_samples)}")
        print(f"integrity_check         : {_summarize(integrity_samples)}")
        print(f"count query             : {_summarize(query_samples)}")
        print(f"reopen project          : {_summarize(open_samples)}")


if __name__ == "__main__":
    main()
