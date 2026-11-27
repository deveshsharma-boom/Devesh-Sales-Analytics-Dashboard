
"""
app.py
Devesh Sharma - Business Intelligence Dashboard
"""

from __future__ import annotations

import logging

import pandas as pd
import streamlit as st

from src.analytics import (
    category_breakdown,
    compute_kpis,
    monthly_revenue_trend,
    regional_performance,
    top_products,
)

from src.charts import (
    build_category_pie_chart,
    build_regional_bar_chart,
    build_revenue_trend_chart,
    build_top_products_chart,
)

from src.data_loader import load_sales_data
from src.exceptions import DashboardError

logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s: %(message)s"
)

DEFAULT_DATA_PATH = "data/sales_data.csv"

st.set_page_config(
    page_title="Devesh Sharma | Business Intelligence",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def _load_default_dataset(path: str) -> pd.DataFrame:
    return load_sales_data(path)


def _load_uploaded_dataset(uploaded_file) -> pd.DataFrame:
    import tempfile
    from pathlib import Path

    suffix = Path(uploaded_file.name).suffix or ".csv"

    with tempfile.NamedTemporaryFile(
        suffix=suffix, delete=False
    ) as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    return load_sales_data(tmp_path)


def render_kpi_cards(dataframe: pd.DataFrame) -> None:
    kpis = compute_kpis(dataframe)

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total Revenue", f"${kpis.total_revenue:,.0f}")
    col2.metric("Total Profit", f"${kpis.total_profit:,.0f}")
    col3.metric("Total Orders", f"{kpis.total_orders:,}")
    col4.metric("Profit Margin", f"{kpis.profit_margin_percent:.1f}%")
    col5.metric("Avg Order Value", f"${kpis.average_order_value:,.2f}")


def render_sidebar_filters(dataframe: pd.DataFrame) -> pd.DataFrame:

    st.sidebar.header("🔍 Filters")

    min_date = dataframe["order_date"].min().date()
    max_date = dataframe["order_date"].max().date()

    date_range = st.sidebar.date_input(
        "Order date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    all_regions = sorted(dataframe["region"].unique())

    selected_regions = st.sidebar.multiselect(
        "Region",
        options=all_regions,
        default=all_regions
    )

    all_categories = sorted(dataframe["category"].unique())

    selected_categories = st.sidebar.multiselect(
        "Category",
        options=all_categories,
        default=all_categories
    )

    filtered = dataframe[
        dataframe["region"].isin(selected_regions)
        & dataframe["category"].isin(selected_categories)
    ]

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range

        filtered = filtered[
            (filtered["order_date"].dt.date >= start_date)
            & (filtered["order_date"].dt.date <= end_date)
        ]

    return filtered


def main() -> None:

    # Dashboard Branding
    st.title("📊 Devesh Sharma")
    st.subheader("Business Intelligence & Sales Analytics Dashboard")

    st.caption(
        "Developed by Devesh Sharma | "
        "Python • Streamlit • Pandas • Plotly"
    )

    st.sidebar.markdown("## 👨‍💻 Devesh Sharma")
    st.sidebar.caption("Business Intelligence Dashboard")

    uploaded_file = st.sidebar.file_uploader(
        "Upload your own sales CSV/Excel",
        type=["csv", "xlsx", "xls"]
    )

    try:

        if uploaded_file is not None:

            dataframe = _load_uploaded_dataset(uploaded_file)

            st.sidebar.success(
                f"Loaded {len(dataframe):,} rows from {uploaded_file.name}"
            )

        else:

            dataframe = _load_default_dataset(DEFAULT_DATA_PATH)

            st.sidebar.info(
                f"Using bundled sample dataset ({len(dataframe):,} rows)"
            )

    except DashboardError as exc:

        st.error(f"❌ Could not load sales data: {exc}")
        st.stop()

    except FileNotFoundError:

        st.error(
            f"❌ Sample dataset not found at '{DEFAULT_DATA_PATH}'. "
            "Upload a CSV/Excel file to continue."
        )

        st.stop()

    filtered_dataframe = render_sidebar_filters(dataframe)

    if filtered_dataframe.empty:

        st.warning("⚠️ No orders match the current filters.")
        st.stop()

    render_kpi_cards(filtered_dataframe)

    st.divider()

    trend_data = monthly_revenue_trend(filtered_dataframe)

    st.plotly_chart(
        build_revenue_trend_chart(trend_data),
        width="stretch"
    )

    left_col, right_col = st.columns(2)

    with left_col:

        regional_data = regional_performance(filtered_dataframe)

        st.plotly_chart(
            build_regional_bar_chart(regional_data),
            width="stretch"
        )

    with right_col:

        category_data = category_breakdown(filtered_dataframe)

        st.plotly_chart(
            build_category_pie_chart(category_data),
            width="stretch"
        )

    products_data = top_products(
        filtered_dataframe,
        top_n=10
    )

    st.plotly_chart(
        build_top_products_chart(products_data),
        width="stretch"
    )

    with st.expander("📋 View raw filtered data"):

        st.dataframe(
            filtered_dataframe,
            width="stretch"
        )

    # Footer
    st.divider()

    st.markdown(
        """
        <div style="text-align:center; padding:15px;">
            <h4>Developed by Devesh Sharma</h4>
            <p>Python | Data Analytics | Business Intelligence</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
