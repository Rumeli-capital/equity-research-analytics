
import pandas as pd
import numpy as np
import yfinance as yf
import streamlit as st


# Download OHLCV Data
@st.cache_data(ttl=3600)
def get_technical_data(ticker):

    data = yf.download(
        ticker,
        period="max",
        interval="1d",
        auto_adjust=True,
        progress=False
    )

    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    return data.dropna(subset=["Close"])


# Calculate Technical Indicators
def calculate_technical_indicators(data):

    data = data.copy()

    # Simple Moving Averages
    data["SMA 50"] = data["Close"].rolling(50).mean()
    data["SMA 200"] = data["Close"].rolling(200).mean()

    # Exponential Moving Average
    data["EMA 20"] = data["Close"].ewm(
        span=20,
        adjust=False
    ).mean()

    # Relative Strength Index
    delta = data["Close"].diff()

    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)

    avg_gain = gains.ewm(
        alpha=1/14,
        min_periods=14,
        adjust=False
    ).mean()

    avg_loss = losses.ewm(
        alpha=1/14,
        min_periods=14,
        adjust=False
    ).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)

    data["RSI"] = 100 - (100 / (1 + rs))

    data.loc[
        (avg_loss == 0) & (avg_gain > 0),
        "RSI"
    ] = 100

    data.loc[
        (avg_loss == 0) & (avg_gain == 0),
        "RSI"
    ] = 50

    # MACD
    ema_12 = data["Close"].ewm(
        span=12,
        adjust=False
    ).mean()

    ema_26 = data["Close"].ewm(
        span=26,
        adjust=False
    ).mean()

    data["MACD"] = ema_12 - ema_26

    data["MACD Signal"] = data["MACD"].ewm(
        span=9,
        adjust=False
    ).mean()

    data["MACD Histogram"] = (
        data["MACD"] - data["MACD Signal"]
    )

    # Bollinger Bands
    sma_20 = data["Close"].rolling(20).mean()

    std_20 = data["Close"].rolling(20).std(ddof=0)

    data["Upper Band"] = sma_20 + 2 * std_20
    data["Lower Band"] = sma_20 - 2 * std_20

    return data
