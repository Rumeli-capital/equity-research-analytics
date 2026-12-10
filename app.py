#Import functions
import yfinance as yf
import pandas as pd
import plotly.express as px
import streamlit as st
from stocks import stocks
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

#Reference historical data
prices = yf.download(
    tickers,
    period="1y",
    auto_adjust=True
)["Close"]
st.subheader("Historical Stock Prices")
st.dataframe(prices)
#Create diagram
prices = prices.dropna(axis=1, how="all")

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