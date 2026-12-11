#Import functions
import yfinance as yf
import pandas as pd
import plotly.express as px
import streamlit as st
from stocks import stocks
from analytics import convert_currency
#Configurate dashboard
st.set_page_config(
    page_title="Rumeli Capital | Equity Research",
    layout="wide")

st.title("Rumeli Capital - Equity Research")
st.markdown("Stock Performance and Financial Analysis")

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
#Reference historical data
prices = yf.download(
    tickers,
    period=period,
    auto_adjust=True
)["Close"]
# Currency Conversion

try:
    prices = convert_currency(
        prices,
        stocks,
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

st.caption(f"Selected currency: {selected_currency}")
st.subheader("Historical Stock Prices")
st.dataframe(prices)
#Create diagram
normalized_prices = prices.apply(lambda col: col / col.dropna().iloc[0] * 100)

st.subheader("Relative Stock Performance")

ticker_to_name = {
    stock["ticker"]: name
    for name, stock in stocks.items()}

normalized_prices = normalized_prices.rename(
    columns=ticker_to_name)

fig = px.line(
    normalized_prices,
    labels={
        "value": "Indexed Performance",
        "Date": "Date",
        "variable": "Company" })

fig.update_traces(connectgaps=True)

st.plotly_chart(fig)
# Performance Ranking

performance = prices.apply(
    lambda col: (
        col.dropna().iloc[-1] /
        col.dropna().iloc[0] - 1) * 100)

ranking = performance.rename(ticker_to_name)

ranking = ranking.sort_values(ascending=False)

ranking = ranking.to_frame(name="Return (%)")

ranking.index.name = "Company"

st.subheader("Performance Ranking")

st.dataframe(
    ranking.style.format({"Return (%)": "{:.2f}%"}))