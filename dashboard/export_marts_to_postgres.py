"""Export all dbt mart tables from DuckDB to PostgreSQL for Metabase."""

import logging
import sys
from pathlib import Path

import duckdb
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


class PostgresExportSettings(BaseSettings):
    """Connection and schema settings loaded from environment variables or .env."""

    duckdb_path: Path = Path("warehouse/olist.duckdb")
    duckdb_mart_schema: str = "main_marts"
    pg_host: str = "localhost"
    pg_port: int = 5433
    pg_db: str = "olist_bi"
    pg_user: str = "metabase"
    pg_password: str = "metabase"
    pg_schema: str = "marts"

    model_config = SettingsConfigDict(
        env_prefix="OLIST_",
        env_file=".env",
        extra="ignore",
    )

    def resolve(self, path: Path) -> Path:
        """Resolve relative paths against the project root."""
        return path if path.is_absolute() else PROJECT_ROOT / path

    @property
    def pg_url(self) -> str:
        """Build SQLAlchemy PostgreSQL connection URL."""
        return (
            f"postgresql+psycopg2://{self.pg_user}:{self.pg_password}"
            f"@{self.pg_host}:{self.pg_port}/{self.pg_db}"
        )


def export_marts_to_postgres(settings: PostgresExportSettings | None = None) -> dict[str, int]:
    """Copy every table in DuckDB main_marts to PostgreSQL marts schema idempotently."""
    cfg = settings or PostgresExportSettings()
    db_path = cfg.resolve(cfg.duckdb_path)

    if not db_path.exists():
        raise FileNotFoundError(f"DuckDB file not found: {db_path}")

    row_counts: dict[str, int] = {}
    engine = create_engine(cfg.pg_url)

    with duckdb.connect(str(db_path), read_only=True) as duck_conn:
        tables = [
            row[0]
            for row in duck_conn.execute(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = ? AND table_type = 'BASE TABLE' "
                "ORDER BY table_name",
                [cfg.duckdb_mart_schema],
            ).fetchall()
        ]

        if not tables:
            raise ValueError(f"No mart tables found in schema '{cfg.duckdb_mart_schema}'.")

        with engine.begin() as pg_conn:
            pg_conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{cfg.pg_schema}"'))

        for table in tables:
            df = duck_conn.execute(
                f'SELECT * FROM "{cfg.duckdb_mart_schema}"."{table}"'
            ).df()
            df.to_sql(
                name=table,
                con=engine,
                schema=cfg.pg_schema,
                if_exists="replace",
                index=False,
                method="multi",
                chunksize=5000,
            )
            row_counts[table] = len(df)
            logger.info("Exported %s.%s: %d rows", cfg.pg_schema, table, len(df))

    return row_counts


if __name__ == "__main__":
    export_marts_to_postgres()

