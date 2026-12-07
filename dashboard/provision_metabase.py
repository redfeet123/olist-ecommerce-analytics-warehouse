"""Provision the three Olist portfolio dashboards in Metabase via its REST API."""

import json
import logging
import sys
import urllib.error
import urllib.request
from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


class MetabaseSettings(BaseSettings):
    """Metabase connection and auth settings from environment or .env."""

    metabase_url: str = "http://localhost:3000"
    metabase_user: str
    metabase_password: str
    metabase_db_name: str = "Olist Warehouse"

    model_config = SettingsConfigDict(
        env_prefix="OLIST_",
        env_file=".env",
        extra="ignore",
    )


class MetabaseClient:
    """Minimal Metabase REST API client using standard-library urllib."""

    def __init__(self, base_url: str, username: str, password: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.session_token = self._authenticate(username, password)

    def _request(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> Any:
        url = f"{self.base_url}{path}"
        headers = {"Content-Type": "application/json"}
        if hasattr(self, "session_token") and self.session_token:
            headers["X-Metabase-Session"] = self.session_token
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                body = resp.read().decode("utf-8")
                return json.loads(body) if body else {}
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Metabase API {method} {path} failed ({exc.code}): {err_body}") from exc

    def _authenticate(self, username: str, password: str) -> str:
        res = self._request(
            "POST", "/api/session", {"username": username, "password": password}
        )
        return str(res["id"])

    def get_database_id(self, db_name: str) -> int:
        """Find the Metabase database ID matching db_name."""
        res = self._request("GET", "/api/database")
        for db in res.get("data", []):
            if db.get("name") == db_name:
                return int(db["id"])
        raise ValueError(f"Database '{db_name}' not found in Metabase.")

    def create_native_card(
        self,
        name: str,
        db_id: int,
        sql: str,
        display: str,
        viz_settings: dict[str, Any] | None = None,
    ) -> int:
        """Create a native SQL question (card) and return its ID."""
        payload = {
            "name": name,
            "dataset_query": {
                "type": "native",
                "native": {"query": sql},
                "database": db_id,
            },
            "display": display,
            "visualization_settings": viz_settings or {},
        }
        res = self._request("POST", "/api/card", payload)
        card_id = int(res["id"])
        logger.info("Created card '%s' (id=%d)", name, card_id)
        return card_id

    def create_dashboard_with_cards(
        self,
        name: str,
        description: str,
        cards: list[dict[str, Any]],
    ) -> int:
        """Create a dashboard (or update an existing one) and place cards."""
        existing = self._request("GET", "/api/dashboard")
        dash_id: int | None = None
        for dash in existing:
            if dash.get("name") == name:
                dash_id = int(dash["id"])
                logger.info("Updating existing dashboard '%s' (id=%d).", name, dash_id)
                break

        if dash_id is None:
            dash = self._request(
                "POST", "/api/dashboard", {"name": name, "description": description}
            )
            dash_id = int(dash["id"])

        dashcards = [
            {
                "id": -(idx + 1),
                "card_id": c["card_id"],
                "row": c["row"],
                "col": c["col"],
                "size_x": c["size_x"],
                "size_y": c["size_y"],
                "parameter_mappings": [],
                "visualization_settings": {},
            }
            for idx, c in enumerate(cards)
        ]
        self._request("PUT", f"/api/dashboard/{dash_id}", {"dashcards": dashcards})
        logger.info("Populated dashboard '%s' (id=%d) with %d cards", name, dash_id, len(cards))
        return dash_id


def provision_dashboards(settings: MetabaseSettings | None = None) -> None:
    """Create all cards and the three Olist dashboards in Metabase."""
    cfg = settings or MetabaseSettings()
    client = MetabaseClient(cfg.metabase_url, cfg.metabase_user, cfg.metabase_password)
    db_id = client.get_database_id(cfg.metabase_db_name)

    # Dashboard 1: Executive KPIs
    exec_cards = [
        {
            "card_id": client.create_native_card(
                "Total Revenue (BRL)",
                db_id,
                "SELECT ROUND(SUM(revenue)::numeric, 2) AS total_revenue FROM marts.mart_monthly_kpis;",
                "scalar",
            ),
            "row": 0, "col": 0, "size_x": 6, "size_y": 3,
        },
        {
            "card_id": client.create_native_card(
                "Total Valid Orders",
                db_id,
                "SELECT SUM(orders) AS total_orders FROM marts.mart_monthly_kpis;",
                "scalar",
            ),
            "row": 0, "col": 6, "size_x": 6, "size_y": 3,
        },
        {
            "card_id": client.create_native_card(
                "Overall Average Order Value (BRL)",
                db_id,
                "SELECT ROUND((SUM(revenue) / NULLIF(SUM(orders), 0))::numeric, 2) AS aov FROM marts.mart_monthly_kpis;",
                "scalar",
            ),
            "row": 0, "col": 12, "size_x": 6, "size_y": 3,
        },
        {
            "card_id": client.create_native_card(
                "Monthly Revenue & Orders Trend",
                db_id,
                "SELECT purchase_month, revenue, orders FROM marts.mart_monthly_kpis ORDER BY purchase_month;",
                "combo",
                {
                    "graph.dimensions": ["purchase_month"],
                    "graph.metrics": ["revenue", "orders"],
                },
            ),
            "row": 3, "col": 0, "size_x": 18, "size_y": 6,
        },
        {
            "card_id": client.create_native_card(
                "Top 10 Categories by Revenue",
                db_id,
                "SELECT product_category_name_english, revenue FROM marts.mart_category_performance ORDER BY revenue DESC LIMIT 10;",
                "row",
                {
                    "graph.dimensions": ["product_category_name_english"],
                    "graph.metrics": ["revenue"],
                },
            ),
            "row": 9, "col": 0, "size_x": 9, "size_y": 6,
        },
        {
            "card_id": client.create_native_card(
                "Monthly Freight Share of Revenue",
                db_id,
                "SELECT purchase_month, ROUND((freight_share_of_revenue * 100.0)::numeric, 2) AS freight_share_pct FROM marts.mart_monthly_kpis ORDER BY purchase_month;",
                "line",
                {
                    "graph.dimensions": ["purchase_month"],
                    "graph.metrics": ["freight_share_pct"],
                },
            ),
            "row": 9, "col": 9, "size_x": 9, "size_y": 6,
        },
    ]
    client.create_dashboard_with_cards(
        "Executive KPIs",
        "Monthly revenue, orders, AOV, freight share, and top product categories.",
        exec_cards,
    )

    # Dashboard 2: Delivery & Satisfaction
    delivery_cards = [
        {
            "card_id": client.create_native_card(
                "Overall Late Delivery Rate (%)",
                db_id,
                "SELECT ROUND((SUM(late_orders) * 100.0 / NULLIF(SUM(delivered_orders), 0))::numeric, 2) AS late_rate_pct FROM marts.mart_delivery_performance;",
                "scalar",
            ),
            "row": 0, "col": 0, "size_x": 9, "size_y": 3,
        },
        {
            "card_id": client.create_native_card(
                "Weighted Average Delivery Days",
                db_id,
                "SELECT ROUND((SUM(avg_delivery_days * delivered_orders) / NULLIF(SUM(delivered_orders), 0))::numeric, 2) AS avg_delivery_days FROM marts.mart_delivery_performance;",
                "scalar",
            ),
            "row": 0, "col": 9, "size_x": 9, "size_y": 3,
        },
        {
            "card_id": client.create_native_card(
                "Late Delivery Rate (%) by Customer State",
                db_id,
                "SELECT customer_state, ROUND((SUM(late_orders) * 100.0 / NULLIF(SUM(delivered_orders), 0))::numeric, 2) AS late_delivery_rate_pct FROM marts.mart_delivery_performance GROUP BY customer_state ORDER BY late_delivery_rate_pct DESC;",
                "bar",
                {
                    "graph.dimensions": ["customer_state"],
                    "graph.metrics": ["late_delivery_rate_pct"],
                },
            ),
            "row": 3, "col": 0, "size_x": 18, "size_y": 6,
        },
        {
            "card_id": client.create_native_card(
                "Average Review Score by Delivery Lateness Band",
                db_id,
                """
                WITH delivered_reviews AS (
                    SELECT
                        review_score,
                        EXTRACT(EPOCH FROM (order_delivered_customer_at - order_estimated_delivery_at)) / 86400.0 AS days_late
                    FROM marts.fct_orders
                    WHERE order_status = 'delivered'
                      AND order_delivered_customer_at IS NOT NULL
                      AND review_score IS NOT NULL
                ),
                bucketed AS (
                    SELECT
                        CASE
                            WHEN days_late <= 0 THEN 'On time / early'
                            WHEN days_late <= 3 THEN '1 to 3 days late'
                            WHEN days_late <= 7 THEN '4 to 7 days late'
                            ELSE 'Over 7 days late'
                        END AS lateness_bucket,
                        CASE
                            WHEN days_late <= 0 THEN 1
                            WHEN days_late <= 3 THEN 2
                            WHEN days_late <= 7 THEN 3
                            ELSE 4
                        END AS sort_order,
                        review_score
                    FROM delivered_reviews
                )
                SELECT
                    lateness_bucket,
                    COUNT(*) AS reviewed_orders,
                    ROUND(AVG(review_score)::numeric, 2) AS avg_review_score
                FROM bucketed
                GROUP BY lateness_bucket, sort_order
                ORDER BY sort_order;
                """,
                "bar",
                {
                    "graph.dimensions": ["lateness_bucket"],
                    "graph.metrics": ["avg_review_score"],
                },
            ),
            "row": 9, "col": 0, "size_x": 18, "size_y": 6,
        },
    ]
    client.create_dashboard_with_cards(
        "Delivery & Satisfaction",
        "Late delivery rates by state and customer review scores by delivery lateness.",
        delivery_cards,
    )

    # Dashboard 3: Customer Retention & Segmentation
    retention_cards = [
        {
            "card_id": client.create_native_card(
                "Repeat Purchase Rate (%)",
                db_id,
                """
                WITH customer_orders AS (
                    SELECT customer_unique_id, COUNT(DISTINCT order_id) AS order_count
                    FROM marts.fct_orders
                    WHERE order_status NOT IN ('canceled', 'unavailable')
                    GROUP BY customer_unique_id
                )
                SELECT ROUND((COUNT(*) FILTER (WHERE order_count > 1) * 100.0 / COUNT(*))::numeric, 2) AS repeat_purchase_rate_pct
                FROM customer_orders;
                """,
                "scalar",
            ),
            "row": 0, "col": 0, "size_x": 6, "size_y": 3,
        },
        {
            "card_id": client.create_native_card(
                "RFM Segment Sizes & Revenue Share",
                db_id,
                """
                WITH ref_date AS (
                    SELECT MAX(order_purchase_date) + INTERVAL '1 day' AS as_of_date
                    FROM marts.fct_orders
                    WHERE order_status NOT IN ('canceled', 'unavailable')
                ),
                customer_rfm AS (
                    SELECT
                        o.customer_unique_id,
                        (r.as_of_date::date - MAX(o.order_purchase_date)::date) AS recency_days,
                        COUNT(DISTINCT o.order_id) AS frequency,
                        SUM(o.item_total + o.freight_total) AS monetary
                    FROM marts.fct_orders o
                    CROSS JOIN ref_date r
                    WHERE o.order_status NOT IN ('canceled', 'unavailable')
                    GROUP BY o.customer_unique_id, r.as_of_date
                ),
                scored AS (
                    SELECT
                        customer_unique_id,
                        monetary,
                        6 - NTILE(5) OVER (ORDER BY recency_days ASC) AS r_score,
                        CASE
                            WHEN frequency >= 4 THEN 5
                            WHEN frequency = 3 THEN 4
                            WHEN frequency = 2 THEN 3
                            ELSE 1
                        END AS f_score,
                        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
                    FROM customer_rfm
                ),
                segmented AS (
                    SELECT
                        CASE
                            WHEN f_score >= 3 AND r_score >= 4 AND m_score >= 4 THEN 'Champions (Repeat, Recent, High-Spend)'
                            WHEN f_score >= 3 THEN 'Loyal Repeat Buyers'
                            WHEN f_score = 1 AND r_score >= 4 AND m_score >= 4 THEN 'High-Value Recent One-Timers'
                            WHEN f_score = 1 AND r_score >= 3 THEN 'Recent Standard One-Timers'
                            ELSE 'At-Risk / Dormant One-Timers'
                        END AS segment,
                        monetary
                    FROM scored
                )
                SELECT
                    segment,
                    COUNT(*) AS customers,
                    ROUND((COUNT(*) * 100.0 / SUM(COUNT(*)) OVER ())::numeric, 2) AS customer_share_pct,
                    ROUND((SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER ())::numeric, 2) AS revenue_share_pct
                FROM segmented
                GROUP BY segment
                ORDER BY customers DESC;
                """,
                "bar",
                {
                    "graph.dimensions": ["segment"],
                    "graph.metrics": ["customer_share_pct", "revenue_share_pct"],
                },
            ),
            "row": 0, "col": 6, "size_x": 12, "size_y": 6,
        },
        {
            "card_id": client.create_native_card(
                "Monthly Cohort Retention Table",
                db_id,
                """
                SELECT
                    cohort_month,
                    cohort_size,
                    month_1_customers,
                    month_2_customers,
                    month_3_customers,
                    month_6_customers,
                    ROUND((month_1_retention_rate * 100.0)::numeric, 2) AS month_1_pct,
                    ROUND((month_3_retention_rate * 100.0)::numeric, 2) AS month_3_pct,
                    ROUND((month_6_retention_rate * 100.0)::numeric, 2) AS month_6_pct
                FROM marts.mart_customer_retention
                ORDER BY cohort_month;
                """,
                "table",
            ),
            "row": 6, "col": 0, "size_x": 18, "size_y": 7,
        },
    ]
    client.create_dashboard_with_cards(
        "Customer Retention & Segmentation",
        "Repeat purchase rate, monthly cohort retention table, and RFM segment breakdown.",
        retention_cards,
    )


if __name__ == "__main__":
    provision_dashboards()

