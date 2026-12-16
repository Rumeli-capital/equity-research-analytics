import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from theme import style_chart
from stocks import stocks
from benchmarks import benchmarks

from analytics import (
    calculate_risk_metrics,
    calculate_correlation
)

def show_risk_analysis(
    prices,
    ticker_to_name,
    selected_benchmark,
    selected_currency
):
    st.divider()
    st.header("Risk Analytics")

    risk_free_rate = st.sidebar.number_input(
        "Risk-Free Rate (%)",
        min_value=0.0,
        max_value=20.0,
        value=2.0,
        step=0.25
    ) / 100

    benchmark_ticker = None

    if selected_benchmark != "None":
        benchmark_ticker = benchmarks[selected_benchmark]["ticker"]

    if len(prices.resample("W-FRI").last().dropna()) < 4:

        st.warning(
            "Not enough weekly observations for risk analysis."
        )

    else:
    
        risk_metrics = calculate_risk_metrics(
            prices,
            benchmark_ticker=benchmark_ticker,
            risk_free_rate=risk_free_rate
        )

    risk_metrics = risk_metrics.rename(
        index=ticker_to_name
    )

    risk_metrics.index.name = "Company"

    st.subheader("Risk Metrics")

    st.dataframe(
        risk_metrics.style.format("{:.2f}", na_rep="N/A")
    )

    st.caption(
        "Risk metrics are estimated using historical data."
    )

    # Risk-Return Scatter Plot

    st.subheader("Risk-Return Analysis")

    risk_plot = risk_metrics.reset_index()

    risk_plot["Sector"] = risk_plot["Company"].map(
        lambda name: stocks.get(name, {}).get(
            "sector", "Benchmark"
        )
    )

    fig_risk = px.scatter(
        risk_plot,
        x="Annualized Volatility (%)",
        y="Annualized Return (%)",
        color="Sector",
        text="Company",
        hover_data=["Sharpe Ratio", "Maximum Drawdown (%)"],
        title="Annualized Risk vs. Return"
    )

    fig_risk.update_traces(
        textposition="top center",
        marker=dict(size=12)
    )

    fig_risk.update_layout(
        height=600
    )

    st.plotly_chart(fig_risk)

    # Correlation Heatmap

    st.subheader("Correlation Matrix")

    if selected_currency == "Local Currency":
        st.warning(
            "Select a common currency for a consistent "
            "international correlation analysis."
        )

    correlation = calculate_correlation(prices)

    correlation = correlation.rename(
        index=ticker_to_name,
        columns=ticker_to_name
    )

    fig_correlation = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        aspect="equal",
        title="Weekly Return Correlation Matrix"
    )

    fig_correlation.update_layout(
        height=max(450, len(correlation) * 40 + 180)
    )

    st.plotly_chart(fig_correlation)

    st.caption(
        "Correlation is based on historical weekly returns "
        "and may change over time."
    )
