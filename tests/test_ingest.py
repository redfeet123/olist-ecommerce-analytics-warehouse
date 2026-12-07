"""Tests for raw CSV loading and profiling using local fixtures."""

from pathlib import Path

from ingest.config import IngestSettings
from ingest.load_raw import load_raw_csvs
from ingest.profile import profile_raw_tables


def test_load_and_profile_idempotent(tmp_path: Path) -> None:
    """Verify CSV loading is idempotent and profiling captures oddities."""
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    db_path = tmp_path / "olist.duckdb"
    profile_path = tmp_path / "data_profile.md"

    (raw_dir / "orders.csv").write_text(
        "order_id,order_status,order_purchase_timestamp\n"
        "o1,delivered,2018-01-01 10:00:00\n"
        "o2,canceled,2018-01-02 12:00:00\n",
        encoding="utf-8",
    )
    (raw_dir / "order_items.csv").write_text(
        "order_id,order_item_id,price\n"
        "o1,1,50.0\n"
        "o1,2,25.0\n",
        encoding="utf-8",
    )
    (raw_dir / "order_reviews.csv").write_text(
        "review_id,order_id,review_score\n"
        "r1,o1,5\n"
        "r1,o2,5\n"
        "r2,o1,4\n",
        encoding="utf-8",
    )

    settings = IngestSettings(
        raw_data_dir=raw_dir,
        duckdb_path=db_path,
        raw_schema="raw",
        profile_output_path=profile_path,
    )

    first_counts = load_raw_csvs(settings)
    second_counts = load_raw_csvs(settings)
    assert first_counts == {"order_items": 2, "order_reviews": 3, "orders": 2}
    assert second_counts == first_counts

    report_path = profile_raw_tables(settings)
    assert report_path == profile_path
    content = profile_path.read_text(encoding="utf-8")

    assert "raw.orders" in content
    assert "raw.order_items" in content
    assert "raw.order_reviews" in content
    assert "1 orders in `orders` have no rows in `order_items`" in content
    assert "1 `review_id` values are linked to more than one `order_id`" in content

