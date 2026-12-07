"""Profile all raw DuckDB tables and write a Markdown report to docs/data_profile.md."""

import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb

from ingest.config import IngestSettings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

DATE_TYPES = {"DATE", "TIMESTAMP", "TIMESTAMPTZ", "TIMESTAMP WITH TIME ZONE"}
STATUS_NAME_HINTS = ("status", "state", "type", "method", "category")
DATE_NAME_HINTS = ("date", "timestamp", "_at")
MAX_DISTINCT_FOR_VALUES = 25


def _quote_ident(identifier: str) -> str:
    """Safely quote a DuckDB SQL identifier."""
    escaped = identifier.replace('"', '""')
    return f'"{escaped}"'


def _is_date_column(col_name: str, col_type: str) -> bool:
    """Return True if a column is a date/timestamp type or has a date-like name."""
    upper_type = col_type.upper()
    if any(dt in upper_type for dt in DATE_TYPES):
        return True
    lower_name = col_name.lower()
    return any(hint in lower_name for hint in DATE_NAME_HINTS)


def _is_status_like(col_name: str, col_type: str, distinct_count: int) -> bool:
    """Return True if a column is status-like by name or low-cardinality text."""
    lower_name = col_name.lower()
    if any(hint in lower_name for hint in STATUS_NAME_HINTS):
        return distinct_count <= MAX_DISTINCT_FOR_VALUES
    return "VARCHAR" in col_type.upper() and 0 < distinct_count <= 15


def _apparent_key_candidates(columns: list[tuple[str, str]]) -> list[list[str]]:
    """Identify apparent single or composite key columns from column names."""
    col_names = [name for name, _ in columns]
    candidates: list[list[str]] = []

    for name in col_names:
        lower = name.lower()
        if lower == "id" or lower.endswith("_id"):
            candidates.append([name])

    if "order_id" in col_names and "order_item_id" in col_names:
        candidates.append(["order_id", "order_item_id"])
    if "order_id" in col_names and "payment_sequential" in col_names:
        candidates.append(["order_id", "payment_sequential"])
    if "review_id" in col_names and "order_id" in col_names:
        candidates.append(["review_id", "order_id"])

    if not candidates and col_names:
        candidates.append([col_names[0]])

    return candidates


def _profile_table(
    conn: duckdb.DuckDBPyConnection, schema: str, table: str
) -> dict[str, Any]:
    """Collect schema, null, key-duplicate, date-range, and status stats for one table."""
    fq_table = f"{_quote_ident(schema)}.{_quote_ident(table)}"
    row_count_res = conn.execute(f"SELECT COUNT(*) FROM {fq_table}").fetchone()
    row_count = int(row_count_res[0]) if row_count_res else 0

    describe_rows = conn.execute(f"DESCRIBE {fq_table}").fetchall()
    columns: list[tuple[str, str]] = [(r[0], r[1]) for r in describe_rows]

    col_stats: list[dict[str, Any]] = []
    date_ranges: list[dict[str, Any]] = []
    status_distributions: list[dict[str, Any]] = []

    for col_name, col_type in columns:
        q_col = _quote_ident(col_name)
        stats_row = conn.execute(
            f"SELECT COUNT(*) - COUNT({q_col}) AS null_count, "
            f"COUNT(DISTINCT {q_col}) AS distinct_count "
            f"FROM {fq_table}"
        ).fetchone()
        null_count = int(stats_row[0]) if stats_row else 0
        distinct_count = int(stats_row[1]) if stats_row else 0
        null_pct = (null_count / row_count * 100.0) if row_count > 0 else 0.0

        col_stats.append(
            {
                "name": col_name,
                "type": col_type,
                "null_count": null_count,
                "null_pct": null_pct,
                "distinct_count": distinct_count,
            }
        )

        if _is_date_column(col_name, col_type):
            minmax = conn.execute(
                f"SELECT CAST(MIN({q_col}) AS VARCHAR), "
                f"CAST(MAX({q_col}) AS VARCHAR) "
                f"FROM {fq_table} WHERE {q_col} IS NOT NULL"
            ).fetchone()
            date_ranges.append(
                {
                    "column": col_name,
                    "min": minmax[0] if minmax else None,
                    "max": minmax[1] if minmax else None,
                }
            )

        if _is_status_like(col_name, col_type, distinct_count):
            dist_rows = conn.execute(
                f"SELECT COALESCE(CAST({q_col} AS VARCHAR), '<NULL>') AS val, "
                f"COUNT(*) AS cnt "
                f"FROM {fq_table} "
                f"GROUP BY 1 ORDER BY cnt DESC, val ASC"
            ).fetchall()
            status_distributions.append(
                {
                    "column": col_name,
                    "values": [(r[0], int(r[1])) for r in dist_rows],
                }
            )

    key_checks: list[dict[str, Any]] = []
    for key_cols in _apparent_key_candidates(columns):
        quoted_cols = ", ".join(_quote_ident(c) for c in key_cols)
        not_null_cond = " AND ".join(f"{_quote_ident(c)} IS NOT NULL" for c in key_cols)
        dup_query = f"""
            WITH grouped AS (
                SELECT {quoted_cols}, COUNT(*) AS cnt
                FROM {fq_table}
                WHERE {not_null_cond}
                GROUP BY {quoted_cols}
            )
            SELECT
                (SELECT COUNT(*) FROM {fq_table} WHERE {not_null_cond}) AS non_null_rows,
                COUNT(*) AS distinct_keys,
                COALESCE(SUM(CASE WHEN cnt > 1 THEN cnt - 1 ELSE 0 END), 0) AS extra_duplicate_rows,
                COALESCE(SUM(CASE WHEN cnt > 1 THEN 1 ELSE 0 END), 0) AS keys_with_duplicates
            FROM grouped
        """
        res = conn.execute(dup_query).fetchone()
        key_checks.append(
            {
                "key": ", ".join(key_cols),
                "non_null_rows": int(res[0]) if res else 0,
                "distinct_keys": int(res[1]) if res else 0,
                "extra_duplicate_rows": int(res[2]) if res else 0,
                "keys_with_duplicates": int(res[3]) if res else 0,
            }
        )

    return {
        "table": table,
        "row_count": row_count,
        "columns": col_stats,
        "key_checks": key_checks,
        "date_ranges": date_ranges,
        "status_distributions": status_distributions,
    }


def _cross_table_checks(
    conn: duckdb.DuckDBPyConnection,
    schema: str,
    table_profiles: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Run dynamic cross-table integrity checks on order_id and repeating keys."""
    findings: list[dict[str, str]] = []
    q_schema = _quote_ident(schema)

    tables_with_order_id = [
        p["table"]
        for p in table_profiles
        if any(c["name"] == "order_id" for c in p["columns"])
    ]
    orders_tables = [
        t
        for t in tables_with_order_id
        if "order" in t.lower()
        and not any(x in t.lower() for x in ("item", "payment", "review"))
    ]

    if orders_tables:
        base_table = orders_tables[0]
        fq_base = f"{q_schema}.{_quote_ident(base_table)}"

        for other in tables_with_order_id:
            if other == base_table:
                continue
            fq_other = f"{q_schema}.{_quote_ident(other)}"

            missing_sql = (
                f"SELECT COUNT(*) FROM {fq_base} b "
                f"LEFT JOIN (SELECT DISTINCT order_id FROM {fq_other}) o "
                f"ON b.order_id = o.order_id "
                f"WHERE o.order_id IS NULL"
            )
            missing_cnt = int(conn.execute(missing_sql).fetchone()[0])

            orphan_sql = (
                f"SELECT COUNT(DISTINCT o.order_id) FROM {fq_other} o "
                f"LEFT JOIN {fq_base} b ON o.order_id = b.order_id "
                f"WHERE b.order_id IS NULL"
            )
            orphan_cnt = int(conn.execute(orphan_sql).fetchone()[0])

            multi_sql = (
                f"SELECT COUNT(*) FROM ("
                f"SELECT order_id FROM {fq_other} GROUP BY order_id HAVING COUNT(*) > 1"
                f")"
            )
            multi_cnt = int(conn.execute(multi_sql).fetchone()[0])

            findings.append(
                {
                    "check": f"`{base_table}` vs `{other}` (`order_id`)",
                    "result": (
                        f"{missing_cnt:,} orders in `{base_table}` have no rows in `{other}`; "
                        f"{orphan_cnt:,} `order_id`s in `{other}` are missing from `{base_table}`; "
                        f"{multi_cnt:,} `order_id`s appear multiple times in `{other}`."
                    ),
                    "sql": missing_sql,
                }
            )

    for p in table_profiles:
        tbl = p["table"]
        fq_tbl = f"{q_schema}.{_quote_ident(tbl)}"
        col_names = {c["name"] for c in p["columns"]}
        if "review_id" in col_names and "order_id" in col_names:
            sql = (
                f"SELECT COUNT(*) FROM ("
                f"SELECT review_id FROM {fq_tbl} "
                f"GROUP BY review_id HAVING COUNT(DISTINCT order_id) > 1"
                f")"
            )
            shared_reviews = int(conn.execute(sql).fetchone()[0])
            findings.append(
                {
                    "check": f"`{tbl}` shared `review_id` across multiple `order_id`s",
                    "result": f"{shared_reviews:,} `review_id` values are linked to more than one `order_id`.",
                    "sql": sql,
                }
            )

    return findings


def _render_markdown(
    schema: str,
    db_path: Path,
    profiles: list[dict[str, Any]],
    cross_checks: list[dict[str, str]],
) -> str:
    """Render the profiling results as a Markdown document."""
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines: list[str] = [
        "# Raw Data Profile",
        "",
        f"- **Generated:** {generated_at}",
        f"- **Database:** `{db_path.name}` (schema `{schema}`)",
        f"- **Tables profiled:** {len(profiles)}",
        "",
        "## Table Summary",
        "",
        "| Table | Rows | Columns |",
        "| --- | ---: | ---: |",
    ]
    for p in profiles:
        lines.append(f"| `{p['table']}` | {p['row_count']:,} | {len(p['columns'])} |")

    if cross_checks:
        lines.extend(["", "## Cross-Table & Structural Observations", ""])
        for item in cross_checks:
            lines.append(f"- **{item['check']}:** {item['result']}")
            lines.append(f"  - Query: `{item['sql']}`")

    for p in profiles:
        lines.extend(
            [
                "",
                f"## `{schema}.{p['table']}` ({p['row_count']:,} rows)",
                "",
                "### Columns & Nulls",
                "",
                "| Column | Type | Nulls | Null % | Distinct |",
                "| --- | --- | ---: | ---: | ---: |",
            ]
        )
        for col in p["columns"]:
            lines.append(
                f"| `{col['name']}` | `{col['type']}` | "
                f"{col['null_count']:,} | {col['null_pct']:.2f}% | {col['distinct_count']:,} |"
            )

        lines.extend(
            [
                "",
                "### Apparent Key Duplicate Checks",
                "",
                "| Key Candidate | Non-Null Rows | Distinct Keys | Extra Duplicate Rows | Keys Appearing >1x |",
                "| --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for kc in p["key_checks"]:
            lines.append(
                f"| `{kc['key']}` | {kc['non_null_rows']:,} | "
                f"{kc['distinct_keys']:,} | {kc['extra_duplicate_rows']:,} | "
                f"{kc['keys_with_duplicates']:,} |"
            )

        if p["date_ranges"]:
            lines.extend(
                [
                    "",
                    "### Date / Timestamp Ranges",
                    "",
                    "| Column | Min | Max |",
                    "| --- | --- | --- |",
                ]
            )
            for dr in p["date_ranges"]:
                lines.append(
                    f"| `{dr['column']}` | `{dr['min']}` | `{dr['max']}` |"
                )

        if p["status_distributions"]:
            lines.extend(["", "### Distinct Values (Status / Low-Cardinality Columns)"])
            for sd in p["status_distributions"]:
                lines.extend(["", f"**`{sd['column']}`**", ""])
                lines.append("| Value | Count |")
                lines.append("| --- | ---: |")
                for val, cnt in sd["values"]:
                    lines.append(f"| `{val}` | {cnt:,} |")

    lines.append("")
    return "\n".join(lines)


def profile_raw_tables(settings: IngestSettings | None = None) -> Path:
    """Profile all tables in raw_schema and save the report to profile_output_path."""
    cfg = settings or IngestSettings()
    db_path = cfg.resolve(cfg.duckdb_path)
    out_path = cfg.resolve(cfg.profile_output_path)

    if not db_path.exists():
        raise FileNotFoundError(
            f"DuckDB file not found at {db_path}. Run ingest/load_raw.py first."
        )

    with duckdb.connect(str(db_path), read_only=True) as conn:
        table_rows = conn.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = ? ORDER BY table_name",
            [cfg.raw_schema],
        ).fetchall()
        tables = [r[0] for r in table_rows]

        if not tables:
            raise ValueError(
                f"No tables found in schema '{cfg.raw_schema}' of {db_path}."
            )

        profiles = [_profile_table(conn, cfg.raw_schema, t) for t in tables]
        cross_checks = _cross_table_checks(conn, cfg.raw_schema, profiles)

    markdown = _render_markdown(cfg.raw_schema, db_path, profiles, cross_checks)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(markdown, encoding="utf-8")
    logger.info("Wrote data profile report to %s", out_path)
    return out_path


if __name__ == "__main__":
    profile_raw_tables()

