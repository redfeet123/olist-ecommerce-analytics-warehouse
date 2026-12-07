"""Run mart-only analysis SQL queries and export interactive Plotly charts."""

import logging
import sys
from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


class AnalysisSettings(BaseSettings):
    """Configuration for analysis scripts."""

    duckdb_path: Path = Path("warehouse/olist.duckdb")
    analysis_dir: Path = Path("analysis")
    charts_dir: Path = Path("analysis/charts")

    model_config = SettingsConfigDict(
        env_prefix="OLIST_",
        env_file=".env",
        extra="ignore",
    )

    def resolve(self, path: Path) -> Path:
        """Resolve relative paths against the project root."""
        return path if path.is_absolute() else PROJECT_ROOT / path


def run_sql_file(conn: duckdb.DuckDBPyConnection, sql_path: Path) -> pd.DataFrame:
    """Execute a SQL file against DuckDB and return a DataFrame."""
    query = sql_path.read_text(encoding="utf-8")
    return conn.execute(query).df()


def build_monthly_growth_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create dual-axis monthly revenue and orders chart."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=df["purchase_month"],
            y=df["revenue"],
            name="Revenue (BRL)",
            opacity=0.75,
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=df["purchase_month"],
            y=df["orders"],
            name="Orders",
            mode="lines+markers",
        ),
        secondary_y=True,
    )
    fig.update_layout(
        title="Monthly Orders and Gross Revenue (BRL) — Excludes Canceled/Unavailable",
        xaxis_title="Purchase Month",
        template="plotly_white",
    )
    fig.update_yaxes(title_text="Revenue (BRL)", secondary_y=False)
    fig.update_yaxes(title_text="Orders", secondary_y=True)
    fig.write_html(str(out_path))


def build_top_categories_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create horizontal bar chart for top 10 categories by revenue."""
    ordered = df.sort_values("revenue", ascending=True)
    fig = px.bar(
        ordered,
        x="revenue",
        y="product_category_name_english",
        orientation="h",
        text="revenue_share_pct",
        title="Top 10 Product Categories by Gross Revenue (BRL)",
        labels={
            "revenue": "Revenue (BRL)",
            "product_category_name_english": "Category",
            "revenue_share_pct": "Share (%)",
        },
        template="plotly_white",
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig.write_html(str(out_path))


def build_cohort_retention_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create cohort retention heatmap for months 1, 2, 3, and 6."""
    plot_df = df.copy()
    plot_df["cohort_label"] = pd.to_datetime(plot_df["cohort_month"]).dt.strftime("%Y-%m")
    rate_cols = ["month_1_retention_pct", "month_3_retention_pct", "month_6_retention_pct"]
    z_df = plot_df.set_index("cohort_label")[rate_cols]
    fig = px.imshow(
        z_df,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale="Blues",
        title="Customer Cohort Retention (%) at Months 1, 3, and 6",
        labels={"x": "Retention Horizon", "y": "Cohort Month", "color": "Retention (%)"},
    )
    fig.write_html(str(out_path))


def build_lateness_reviews_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create bar chart of average review score by delivery lateness bucket."""
    fig = px.bar(
        df,
        x="lateness_bucket",
        y="avg_review_score",
        text="avg_review_score",
        title="Average Review Score by Delivery Lateness Bucket (Delivered Orders)",
        labels={
            "lateness_bucket": "Delivery Timeliness",
            "avg_review_score": "Average Review Score (1–5)",
        },
        template="plotly_white",
    )
    fig.update_yaxes(range=[0, 5.2])
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    fig.write_html(str(out_path))


def build_state_late_rates_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create bar chart of late delivery rate by customer state."""
    ordered = df.sort_values("late_delivery_rate_pct", ascending=False)
    fig = px.bar(
        ordered,
        x="customer_state",
        y="late_delivery_rate_pct",
        hover_data=["delivered_orders", "late_orders", "weighted_avg_delivery_days"],
        title="Late Delivery Rate (%) by Customer State",
        labels={
            "customer_state": "Customer State",
            "late_delivery_rate_pct": "Late Delivery Rate (%)",
        },
        template="plotly_white",
    )
    fig.write_html(str(out_path))


def build_seller_concentration_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create bar chart comparing top 10% vs bottom 90% sellers by revenue share."""
    fig = px.bar(
        df,
        x="seller_tier",
        y="revenue_share_pct",
        text="revenue_share_pct",
        hover_data=["seller_count", "total_orders", "mean_seller_review_score", "mean_seller_late_rate_pct"],
        title="Seller Revenue Concentration: Top 10% vs Bottom 90% of Active Sellers",
        labels={"seller_tier": "Seller Tier", "revenue_share_pct": "Share of Total Revenue (%)"},
        template="plotly_white",
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig.write_html(str(out_path))


def build_rfm_segments_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create grouped bar chart of RFM segment customer share vs revenue share."""
    melted = df.melt(
        id_vars=["segment"],
        value_vars=["customer_share_pct", "revenue_share_pct"],
        var_name="metric",
        value_name="share_pct",
    )
    fig = px.bar(
        melted,
        x="segment",
        y="share_pct",
        color="metric",
        barmode="group",
        text="share_pct",
        title="RFM Customer Segments: Customer Share (%) vs. Revenue Share (%)",
        labels={"segment": "RFM Segment", "share_pct": "Share (%)", "metric": "Metric"},
        template="plotly_white",
    )
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.write_html(str(out_path))


def build_freight_cancellation_chart(df: pd.DataFrame, out_path: Path) -> None:
    """Create bar chart of cancellation rate by freight-to-item-price bucket."""
    fig = px.bar(
        df,
        x="freight_share_bucket",
        y="cancellation_rate_pct",
        text="cancellation_rate_pct",
        hover_data=["total_orders", "canceled_orders"],
        title="Order Cancellation Rate (%) by Freight Share of Item Price",
        labels={
            "freight_share_bucket": "Freight as % of Item Price",
            "cancellation_rate_pct": "Cancellation Rate (%)",
        },
        template="plotly_white",
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig.write_html(str(out_path))


def main(settings: AnalysisSettings | None = None) -> None:
    """Execute all analysis queries, log results, and generate Plotly HTML charts."""
    cfg = settings or AnalysisSettings()
    db_path = cfg.resolve(cfg.duckdb_path)
    analysis_dir = cfg.resolve(cfg.analysis_dir)
    charts_dir = cfg.resolve(cfg.charts_dir)
    charts_dir.mkdir(parents=True, exist_ok=True)

    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_rows", 100)
    pd.set_option("display.width", 180)

    with duckdb.connect(str(db_path), read_only=True) as conn:
        df_monthly = run_sql_file(conn, analysis_dir / "q1_monthly_growth.sql")
        df_cats = run_sql_file(conn, analysis_dir / "q1_top_categories.sql")
        df_repeat = run_sql_file(conn, analysis_dir / "q2_repeat_rate.sql")
        df_cohorts = run_sql_file(conn, analysis_dir / "q2_cohort_retention.sql")
        df_lateness = run_sql_file(conn, analysis_dir / "q3_lateness_vs_reviews.sql")
        df_states = run_sql_file(conn, analysis_dir / "q3_state_late_rates.sql")
        df_sellers_conc = run_sql_file(conn, analysis_dir / "q4_seller_concentration.sql")
        df_sellers_qual = run_sql_file(conn, analysis_dir / "q4_seller_top_bottom_quality.sql")
        df_rfm = run_sql_file(conn, analysis_dir / "q5_rfm_segmentation.sql")
        df_freight_cat = run_sql_file(conn, analysis_dir / "q6_freight_by_category.sql")
        df_freight_state = run_sql_file(conn, analysis_dir / "q6_freight_by_state.sql")
        df_freight_cancel = run_sql_file(conn, analysis_dir / "q6_freight_vs_cancellation.sql")

    for label, frame in [
        ("q1_monthly_growth", df_monthly),
        ("q1_top_categories", df_cats),
        ("q2_repeat_rate", df_repeat),
        ("q2_cohort_retention", df_cohorts),
        ("q3_lateness_vs_reviews", df_lateness),
        ("q3_state_late_rates", df_states),
        ("q4_seller_concentration", df_sellers_conc),
        ("q4_seller_top_bottom_quality", df_sellers_qual),
        ("q5_rfm_segmentation", df_rfm),
        ("q6_freight_by_category_top10", df_freight_cat.head(10)),
        ("q6_freight_by_category_bottom5", df_freight_cat.tail(5)),
        ("q6_freight_by_state_top10", df_freight_state.head(10)),
        ("q6_freight_by_state_bottom5", df_freight_state.tail(5)),
        ("q6_freight_vs_cancellation", df_freight_cancel),
    ]:
        logger.info("=== %s ===\n%s", label, frame.to_string(index=False))

    build_monthly_growth_chart(df_monthly, charts_dir / "q1_monthly_growth.html")
    build_top_categories_chart(df_cats, charts_dir / "q1_top_categories.html")
    build_cohort_retention_chart(df_cohorts, charts_dir / "q2_cohort_retention.html")
    build_lateness_reviews_chart(df_lateness, charts_dir / "q3_lateness_vs_reviews.html")
    build_state_late_rates_chart(df_states, charts_dir / "q3_state_late_rates.html")
    build_seller_concentration_chart(df_sellers_conc, charts_dir / "q4_seller_concentration.html")
    build_rfm_segments_chart(df_rfm, charts_dir / "q5_rfm_segments.html")
    build_freight_cancellation_chart(df_freight_cancel, charts_dir / "q6_freight_cancellation.html")
    logger.info("Exported 8 Plotly HTML charts to %s", charts_dir)


if __name__ == "__main__":
    main()

