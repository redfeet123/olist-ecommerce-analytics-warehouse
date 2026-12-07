"""Load all CSV files from data/raw into DuckDB under the raw schema."""

import logging
import re
import sys
from pathlib import Path

import duckdb

from ingest.config import IngestSettings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


def _quote_ident(identifier: str) -> str:
    """Safely quote a DuckDB SQL identifier."""
    escaped = identifier.replace('"', '""')
    return f'"{escaped}"'


def _sanitize_table_name(stem: str) -> str:
    """Convert a CSV filename stem into a clean SQL table name."""
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", stem.strip())
    if cleaned and cleaned[0].isdigit():
        cleaned = f"t_{cleaned}"
    return cleaned


def load_raw_csvs(settings: IngestSettings | None = None) -> dict[str, int]:
    """Load every CSV in raw_data_dir into DuckDB under raw_schema.

    Each CSV becomes one table named after the file stem. Existing tables
    with the same name are replaced so reruns are idempotent.

    Args:
        settings: Optional IngestSettings override.

    Returns:
        Mapping of table name to loaded row count.
    """
    cfg = settings or IngestSettings()
    raw_dir = cfg.resolve(cfg.raw_data_dir)
    db_path = cfg.resolve(cfg.duckdb_path)

    if not raw_dir.exists():
        raise FileNotFoundError(f"Raw data directory does not exist: {raw_dir}")

    csv_files = sorted(raw_dir.glob("*.csv"))
    if not csv_files:
        logger.warning("No CSV files found in %s", raw_dir)
        return {}

    db_path.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = _quote_ident(cfg.raw_schema)
    row_counts: dict[str, int] = {}

    with duckdb.connect(str(db_path)) as conn:
        conn.execute(f"CREATE SCHEMA IF NOT EXISTS {schema_sql}")

        for csv_path in csv_files:
            table_name = _sanitize_table_name(csv_path.stem)
            table_sql = f"{schema_sql}.{_quote_ident(table_name)}"
            conn.execute(
                f"CREATE OR REPLACE TABLE {table_sql} AS "
                "SELECT * FROM read_csv_auto(?, header=true)",
                [str(csv_path)],
            )
            count_row = conn.execute(f"SELECT COUNT(*) FROM {table_sql}").fetchone()
            row_count = int(count_row[0]) if count_row else 0
            row_counts[table_name] = row_count
            logger.info("%s.%s: %d rows", cfg.raw_schema, table_name, row_count)

    return row_counts


if __name__ == "__main__":
    load_raw_csvs()

