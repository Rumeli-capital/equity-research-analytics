#Import functions
import yfinance as yf
import pandas as pd
import plotly.express as px
import streamlit as st
#Configurate dashboard
st.set_page_config(
    page_title="Rumeli Capital | Equity Research",
    layout="wide"
)

st.title("Rumeli Capital - Equity Research")
st.markdown("Stock Performance and Financial Analysis")
#Define stocks
stocks = {"Apple": "AAPL",
    "Microsoft": "MSFT",
    "Nvidia": "NVDA",
    "Samsung SDI": "006400.KS",
    "TotalEnergies": "TTE.PA",
    "Broadcom": "AVGO",
    "CoreWeave": "CRWV",
    "Air Liquide": "AI.PA",
    "Ackermans & Van Haaren": "ACKB.BR",
    "Lumentum": "LITE",
    "SanDisk": "SNDK",
    "AMD": "AMD",
    "SAP": "SAP.DE",
    "Rheinmetall": "RHM.DE",
    "Munich Re": "MUV2.DE",
    "Brenntag": "BNR.DE",
    "Siemens Healthineers": "SHL.DE"}

tickers = list(stocks.values())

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

fig = px.line(normalized_prices)

st.plotly_chart(fig)