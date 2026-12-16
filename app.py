
# Rumeli Capital - Equity Research Platform

import streamlit as st

# Data and Analytics
from stocks import stocks
from benchmarks import benchmarks
from analytics import convert_currency
from data_loader import get_historical_prices

# Dashboard Views
from views.market_overview import show_market_overview
from views.performance_view import show_performance_analysis
from views.risk_view import show_risk_analysis
from views.fundamental_view import show_fundamental_analysis
from views.technical_view import show_technical_analysis
from views.portfolio_view import show_portfolio_simulator
from views.backtesting_view import show_portfolio_backtesting
from theme import apply_theme

# Dashboard Configuration
st.set_page_config(
    page_title="Rumeli Capital | Equity Research",
    layout="wide"
)
apply_theme()

st.markdown("""
    <div style="padding-bottom: 20px;">
        <h1 style="
            font-size: 34px;
            letter-spacing: 3px;
            margin-bottom: 0px;
        ">
            RUMELI CAPITAL
        </h1>
        <p style="
            color: #94A3B8;
            font-size: 12px;
            letter-spacing: 2px;
        ">
            EQUITY RESEARCH & PORTFOLIO INTELLIGENCE
        </p>
    </div>
""", unsafe_allow_html=True)


# Dashboard Navigation
st.sidebar.title("RUMELI CAPITAL")
st.sidebar.caption("Investment Research Platform")
st.sidebar.divider()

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


# Independent Dashboard Views
independent_views = {
    "Market Overview": show_market_overview,
    "Technical Analysis": show_technical_analysis,
    "Portfolio Simulator": show_portfolio_simulator,
    "Portfolio Backtesting": show_portfolio_backtesting
}

if selected_page in independent_views:
    independent_views[selected_page]()
    st.stop()


# Shared Dashboard Filters
st.sidebar.header("Dashboard Settings")

sectors = sorted({
    stock["sector"]
    for stock in stocks.values()
})

selected_sector = st.sidebar.selectbox(
    "Select Sector",
    ["All Sectors"] + sectors
)

filtered_stocks = {
    name: stock
    for name, stock in stocks.items()
    if selected_sector == "All Sectors"
    or stock["sector"] == selected_sector
}

selected_companies = st.sidebar.multiselect(
    "Select Companies",
    options=list(filtered_stocks.keys()),
    default=list(filtered_stocks.keys()),
    key=f"companies_{selected_sector}"
)

if not selected_companies:
    st.warning("Please select at least one company.")
    st.stop()


# Fundamental Analysis
# Historical prices are not required.
if selected_page == "Fundamental Analysis":
    show_fundamental_analysis(selected_companies)
    st.stop()


# Historical Analysis Settings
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
    index=1
)


# Benchmark Selection
selected_benchmark = st.sidebar.selectbox(
    "Select Benchmark",
    ["None"] + list(benchmarks.keys()),
    index=1
)


# Prepare Comparison Assets
comparison_assets = {
    name: stocks[name]
    for name in selected_companies
}

if selected_benchmark != "None":
    comparison_assets[selected_benchmark] = (
        benchmarks[selected_benchmark]
    )

tickers = [
    asset["ticker"]
    for asset in comparison_assets.values()
]

ticker_to_name = {
    asset["ticker"]: name
    for name, asset in comparison_assets.items()
}


# Download Historical Market Data
with st.spinner("Loading historical market data..."):

    prices = get_historical_prices(
        tuple(sorted(set(tickers))),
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


# Data Validation
prices = prices.dropna(axis=1, how="all")

if prices.empty:
    st.error("No valid price data available.")
    st.stop()

missing_assets = [
    name
    for name, asset in comparison_assets.items()
    if asset["ticker"] not in prices.columns
]

if missing_assets:
    st.warning(
        "Missing data: " + ", ".join(missing_assets)
    )

available_stocks = [
    stocks[name]["ticker"]
    for name in selected_companies
    if stocks[name]["ticker"] in prices.columns
]

if not available_stocks:
    st.error("No valid stock price data available.")
    st.stop()


# Common Comparison Period
prices = prices.sort_index().dropna(how="any")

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


# Performance Analysis
if selected_page == "Performance Analysis":

    show_performance_analysis(
        prices,
        ticker_to_name,
        selected_benchmark,
        selected_currency
    )


# Risk Analytics
elif selected_page == "Risk Analytics":

    show_risk_analysis(
        prices,
        ticker_to_name,
        selected_benchmark,
        selected_currency
    )
