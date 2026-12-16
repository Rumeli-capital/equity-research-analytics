
import pandas as pd
import yfinance as yf
import streamlit as st


# Download and cache historical stock prices
@st.cache_data(ttl=900, show_spinner=False)
def get_historical_prices(tickers, period):

    data = yf.download(
        list(tickers),
        period=period,
        auto_adjust=True,
        progress=False
    )

    if data.empty:
        return pd.DataFrame()

    prices = data["Close"]

    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    return prices.sort_index()
