
import pandas as pd
import plotly.express as px
import streamlit as st

from stocks import stocks
from benchmarks import benchmarks


def show_market_overview():

    st.header("Market Overview")

    st.caption(
        "Global Equity Research & Market Intelligence"
    )

    # Key Metrics

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Companies", len(stocks))

    col2.metric(
        "Sectors",
        len({s["sector"] for s in stocks.values()})
    )

    col3.metric(
        "Countries",
        len({s["country"] for s in stocks.values()})
    )

    col4.metric("Benchmarks", len(benchmarks))

    st.divider()

    # Stock Universe

    st.subheader("Stock Universe")

    overview = pd.DataFrame.from_dict(
        stocks,
        orient="index"
    )

    overview.index.name = "Company"

    st.dataframe(overview)

    # Sector Distribution

    sector_distribution = (
        overview["sector"]
        .value_counts()
        .reset_index()
    )

    sector_distribution.columns = [
        "Sector", "Companies"
    ]

    fig_sector = px.pie(
        sector_distribution,
        names="Sector",
        values="Companies",
        hole=0.5,
        title="Sector Distribution"
    )

    st.plotly_chart(
        fig_sector,
        key="overview_sector_chart"
    )

    # Country Distribution

    country_distribution = (
        overview["country"]
        .value_counts()
        .reset_index()
    )

    country_distribution.columns = [
        "Country", "Companies"
    ]

    fig_country = px.bar(
        country_distribution,
        x="Country",
        y="Companies",
        color="Country",
        title="Geographical Distribution"
    )

    st.plotly_chart(
        fig_country,
        key="overview_country_chart"
    )
