import pandas as pd
import numpy as np
import streamlit as st
import plotly.graph_objects as go
from theme import style_chart
from stocks import stocks

from technical import (
    get_technical_data,
    calculate_technical_indicators
)


def show_technical_analysis():
    st.header("Technical Analysis")

    technical_company = st.sidebar.selectbox(
        "Select Company",
        list(stocks.keys())
    )

    technical_ticker = stocks[technical_company]["ticker"]

    technical_periods = {
        "3 Months": 3,
        "6 Months": 6,
        "1 Year": 12,
        "2 Years": 24,
        "5 Years": 60
    }

    technical_period = st.sidebar.selectbox(
        "Select Technical Period",
        list(technical_periods.keys()),
        index=2
    )

    selected_indicators = st.sidebar.multiselect(
        "Technical Indicators",
        [
            "SMA 50",
            "SMA 200",
            "EMA 20",
            "Bollinger Bands"
        ],
        default=["SMA 50", "SMA 200"]
    )

    with st.spinner("Loading technical data..."):

        technical_data = get_technical_data(
            technical_ticker
        )

    if technical_data.empty:
        st.error("No technical data available.")
        st.stop()

    technical_data = calculate_technical_indicators(
        technical_data
    )

    # Filter displayed time period
    start_date = (
        technical_data.index[-1]
        - pd.DateOffset(
            months=technical_periods[technical_period]
        )
    )

    chart_data = technical_data.loc[start_date:].copy()

    st.subheader(
        f"{technical_company} ({technical_ticker})"
    )

    st.caption(
        f"Currency: {stocks[technical_company]['currency']}"
        " | Adjusted historical prices"
    )

    # Key Metrics
    latest = chart_data.iloc[-1]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Last Adjusted Price",
        f"{latest['Close']:.2f}"
    )

    col2.metric(
        "RSI",
        f"{latest['RSI']:.2f}"
    )

    col3.metric(
        "MACD",
        f"{latest['MACD']:.2f}"
    )

    col4.metric(
        "SMA 200",
        f"{latest['SMA 200']:.2f}"
        if pd.notna(latest["SMA 200"])
        else "N/A"
    )

    # Candlestick Chart

    fig_technical = go.Figure()

    fig_technical.add_trace(
        go.Candlestick(
            x=chart_data.index,
            open=chart_data["Open"],
            high=chart_data["High"],
            low=chart_data["Low"],
            close=chart_data["Close"],
            name="Price"
        )
    )

    for indicator in selected_indicators:

        if indicator == "Bollinger Bands":

            for band in ["Upper Band", "Lower Band"]:

                fig_technical.add_trace(
                    go.Scatter(
                        x=chart_data.index,
                        y=chart_data[band],
                        name=band,
                        line=dict(dash="dot")
                    )
                )

        else:

            fig_technical.add_trace(
                go.Scatter(
                    x=chart_data.index,
                    y=chart_data[indicator],
                    name=indicator
                )
            )

    fig_technical.update_layout(
        title="Price Chart & Technical Indicators",
        height=650,
        xaxis_rangeslider_visible=False
    )

    st.plotly_chart(fig_technical)

    # Trading Volume

    st.subheader("Trading Volume")

    volume_colors = np.where(
        chart_data["Close"] >= chart_data["Open"],
        "#16a34a",
        "#dc2626"
    )

    fig_volume = go.Figure(
        go.Bar(
            x=chart_data.index,
            y=chart_data["Volume"],
            marker_color=volume_colors,
            name="Volume"
        )
    )

    fig_volume.update_layout(
        height=300,
        yaxis_title="Trading Volume"
    )

    st.plotly_chart(fig_volume)

    # Relative Strength Index

    st.subheader("Relative Strength Index (RSI)")

    fig_rsi = go.Figure()

    fig_rsi.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data["RSI"],
            name="RSI",
            line=dict(color="#8b5cf6")
        )
    )

    fig_rsi.add_hline(
        y=70,
        line_dash="dash",
        line_color="red",
        annotation_text="Overbought"
    )

    fig_rsi.add_hline(
        y=30,
        line_dash="dash",
        line_color="green",
        annotation_text="Oversold"
    )

    fig_rsi.update_layout(
        height=300,
        yaxis_range=[0, 100]
    )

    st.plotly_chart(fig_rsi)

    # MACD Analysis

    st.subheader("MACD Analysis")

    fig_macd = go.Figure()

    fig_macd.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data["MACD"],
            name="MACD",
            line=dict(color="#3979bc")
        )
    )

    fig_macd.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data["MACD Signal"],
            name="Signal Line",
            line=dict(color="#d97706")
        )
    )

    histogram_colors = np.where(
        chart_data["MACD Histogram"] >= 0,
        "#16a34a",
        "#dc2626"
    )

    fig_macd.add_trace(
        go.Bar(
            x=chart_data.index,
            y=chart_data["MACD Histogram"],
            name="Histogram",
            marker_color=histogram_colors
        )
    )

    fig_macd.update_layout(height=350)

    st.plotly_chart(fig_macd)

    st.caption(
        "Technical indicators are based on historical "
        "prices and do not predict future returns."
    )
    