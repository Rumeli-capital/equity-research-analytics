#Import functions
import yfinance as yf
import pandas as pd
import plotly.express as px
import streamlit as st
from stocks import stocks
from analytics import (
    convert_currency,
    calculate_risk_metrics,
    calculate_correlation
)
from benchmarks import benchmarks
from fundamentals import calculate_fundamentals
import plotly.graph_objects as go

from technical import (
    get_technical_data,
    calculate_technical_indicators
)
import numpy as np
from portfolio import (
    simulate_portfolio,
    calculate_portfolio_metrics
)
from optimization import (
    prepare_portfolio_data,
    portfolio_statistics,
    simulate_random_portfolios,
    optimize_portfolios,
    calculate_efficient_frontier
)
from backtesting import (
    split_backtest_data,
    run_backtest
)
from views.market_overview import show_market_overview
from views.technical_view import show_technical_analysis
from views.fundamental_view import show_fundamental_analysis
from data_loader import get_historical_prices
from views.performance_view import show_performance_analysis
from views.risk_view import show_risk_analysis
from views.portfolio_view import show_portfolio_simulator
from views.backtesting_view import show_portfolio_backtesting
#Configurate dashboard
st.set_page_config(
    page_title="Rumeli Capital | Equity Research",
    layout="wide")

st.title("Rumeli Capital - Equity Research")
# Dashboard Navigation

st.sidebar.title("Rumeli Capital")

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Market Overview",
        "Performance Analysis",
        "Risk Analytics",
        "Fundamental Analysis",
        "Technical Analysis",
        "Portfolio Simulator",
        "Portfolio Backtesting"
    ]
)
st.sidebar.divider()

# Market Overview

if selected_page == "Market Overview":

    show_market_overview()

    st.stop()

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

    st.plotly_chart(fig_sector)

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

    st.plotly_chart(fig_country)

    st.stop()


# Technical Analysis

if selected_page == "Technical Analysis":

    show_technical_analysis()

    st.stop()

# Portfolio Simulator

# Portfolio Simulator

if selected_page == "Portfolio Simulator":
    show_portfolio_simulator()
    st.stop()
    
# Portfolio Backtesting

if selected_page == "Portfolio Backtesting":
    show_portfolio_backtesting()
    st.stop()

# Dashboard Filters
st.sidebar.header("Dashboard Settings")

# Available sectors
sectors = sorted({
    stock["sector"] for stock in stocks.values()})

# Sector selection
selected_sector = st.sidebar.selectbox(
    "Select Sector",
    ["All Sectors"] + sectors)

# Filter companies by sector
filtered_stocks = {
    name: stock
    for name, stock in stocks.items()
    if selected_sector == "All Sectors"
    or stock["sector"] == selected_sector}

# Company selection
selected_companies = st.sidebar.multiselect(
    "Select Companies",
    options=list(filtered_stocks.keys()),
    default=list(filtered_stocks.keys()))

# Extract selected tickers
tickers = [
    stocks[name]["ticker"]
    for name in selected_companies]

if not tickers:
    st.warning("Please select at least one company.")
    st.stop()
# Time Period Selection

periods = {
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "Year to Date": "ytd",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y",
    "10 Years": "10y",
    "Maximum": "max"
}

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    options=list(periods.keys()),
    index=4
)

period = periods[selected_period]
# Currency Selection

selected_currency = st.sidebar.selectbox(
    "Select Currency",
    ["Local Currency", "EUR", "USD", "KRW"],
    index=1)
    # Benchmark Selection

selected_benchmark = st.sidebar.selectbox(
    "Select Benchmark",
    ["None"] + list(benchmarks.keys()),
    index=1
)

comparison_assets = {
    name: stocks[name]
    for name in selected_companies
}

if selected_benchmark != "None":
    comparison_assets[selected_benchmark] = (
        benchmarks[selected_benchmark]
    )

    tickers.append(
        benchmarks[selected_benchmark]["ticker"]
    )
#Reference historical data
with st.spinner("Loading historical market data..."):

    prices = get_historical_prices(
        tuple(sorted(tickers)),
        period
    )

if prices.empty:
    st.error("No historical market data available.")
    st.stop()
# Currency Conversion

try:
    prices = convert_currency(
        prices,
        comparison_assets,
        selected_currency,
        period
    )
except ValueError as error:
    st.error(str(error))
    st.stop()

prices = prices.dropna(axis=1, how="all")

if prices.empty:
    st.error("No valid price data available.")
    st.stop()

# Common Comparison Period

missing_assets = [
    name
    for name, asset in comparison_assets.items()
    if asset["ticker"] not in prices.columns
]

if missing_assets:
    st.warning(
        "Missing data: " + ", ".join(missing_assets)
    )

prices = prices.dropna(how="any")

if len(prices) < 2:
    st.error("Not enough overlapping trading data.")
    st.stop()

st.caption(
    f"Effective comparison period: "
    f"{prices.index[0]:%d.%m.%Y} - "
    f"{prices.index[-1]:%d.%m.%Y}"
)

st.caption(
    f"Common trading days: {len(prices)}"
)
ticker_to_name = {
    asset["ticker"]: name
    for name, asset in comparison_assets.items()}
if selected_page == "Performance Analysis":
    show_performance_analysis(
        prices,
        ticker_to_name,
        selected_benchmark,
        selected_currency
    )

# Sort Performance Ranking

ranking = ranking.sort_values(
    "Return (%)",
    ascending=False
)

st.subheader("Performance Ranking")

st.dataframe(
    ranking.style.format({
        "Return (%)": "{:.2f}%",
        "Excess Return (pp)": "{:+.2f}"
    })
)

# Performance Ranking Chart

ranking_chart = ranking.reset_index()

ranking_chart["Performance"] = (
    ranking_chart["Return (%)"].apply(
        lambda x: "Positive" if x >= 0
        else "Negative"
    )
)

fig_ranking = px.bar(
    ranking_chart,
    x="Return (%)",
    y="Company",
    orientation="h",
    color="Performance",
    color_discrete_map={
        "Positive": "#16a34a",
        "Negative": "#dc2626"
    },
    title="Stock Performance Ranking"
)

fig_ranking.update_layout(
    yaxis=dict(autorange="reversed"),
    showlegend=False,
    height=max(400, len(ranking_chart) * 35)
)

st.plotly_chart(fig_ranking)

# Risk Analytics

if selected_page == "Risk Analytics":
    show_risk_analysis(
        prices,
        ticker_to_name,
        selected_benchmark,
        selected_currency
    )
# Fundamental Analysis

if selected_page == "Fundamental Analysis":
    show_fundamental_analysis(selected_companies)
