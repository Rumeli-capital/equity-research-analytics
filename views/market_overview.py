
import pandas as pd
import streamlit as st
import plotly.express as px

from stocks import stocks
from benchmarks import benchmarks
from theme import style_chart, CHART_COLORS


def show_market_overview():

    st.header("Market Overview")

    st.caption(
        "Global equity coverage, sector exposure "
        "and geographical diversification."
    )

    overview = pd.DataFrame.from_dict(
        stocks,
        orient="index"
    )

    overview.index.name = "Company"

    # Key Performance Indicators

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Equity Universe",
        len(overview)
    )

    col2.metric(
        "Countries",
        overview["country"].nunique()
    )

    col3.metric(
        "Sectors",
        overview["sector"].nunique()
    )

    col4.metric(
        "Benchmarks",
        len(benchmarks)
    )

    st.divider()

    # Sector and Country Distribution

    col1, col2 = st.columns(2)

    with col1:

        sector_distribution = (
            overview["sector"]
            .value_counts()
            .reset_index()
        )

        sector_distribution.columns = [
            "Sector",
            "Companies"
        ]

        fig_sector = px.pie(
            sector_distribution,
            names="Sector",
            values="Companies",
            hole=0.65,
            title="Sector Coverage",
            color_discrete_sequence=CHART_COLORS
        )

        fig_sector = style_chart(fig_sector)

        fig_sector.update_layout(
            height=420
        )

        st.plotly_chart(
            fig_sector,
            use_container_width=True
        )

    with col2:

        country_distribution = (
            overview["country"]
            .value_counts()
            .reset_index()
        )

        country_distribution.columns = [
            "Country",
            "Companies"
        ]

        fig_country = px.bar(
            country_distribution,
            x="Companies",
            y="Country",
            orientation="h",
            title="Geographical Coverage",
            text="Companies",
            color_discrete_sequence=["#60A5FA"]
        )

        fig_country = style_chart(fig_country)

        fig_country.update_layout(
            height=420,
            showlegend=False,
            yaxis=dict(
                autorange="reversed"
            )
        )

        st.plotly_chart(
            fig_country,
            use_container_width=True
        )

    st.divider()

    # Equity Coverage

    st.subheader("Equity Coverage Universe")

    st.caption(
        "Companies currently available "
        "for research and portfolio analysis."
    )

    display_overview = overview.rename(
        columns={
            "ticker": "Ticker",
            "sector": "Sector",
            "country": "Country",
            "currency": "Currency"
        }
    )

    st.dataframe(
        display_overview,
        use_container_width=True
    )

    st.divider()

    # Benchmark Coverage

    st.subheader("Benchmark Universe")

    benchmark_overview = pd.DataFrame.from_dict(
        benchmarks,
        orient="index"
    )

    benchmark_overview.index.name = "Benchmark"

    st.dataframe(
        benchmark_overview,
        use_container_width=True
    )

    st.caption(
        "Source: Yahoo Finance | "
        "Rumeli Capital Research Platform"
    )
