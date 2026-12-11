
import pandas as pd
import yfinance as yf
import streamlit as st


# Download historical exchange rates
@st.cache_data(ttl=3600)
def get_exchange_rates(period):

    fx = yf.download(
        ["EURUSD=X", "EURKRW=X"],
        period=period,
        auto_adjust=True,
        progress=False
    )["Close"]

    return fx


# Convert stock prices into selected currency
def convert_currency(prices, stocks, target_currency, period):

    if target_currency == "Local Currency":
        return prices.copy()

    fx = get_exchange_rates(period)

    required = ["EURUSD=X", "EURKRW=X"]

    if any(
        ticker not in fx.columns or fx[ticker].dropna().empty
        for ticker in required
    ):
        raise ValueError("Exchange rate data unavailable.")

    fx = fx.reindex(
        fx.index.union(prices.index)
    ).sort_index().ffill().reindex(prices.index)

    rates = {
        "EUR": pd.Series(1.0, index=prices.index),
        "USD": fx["EURUSD=X"],
        "KRW": fx["EURKRW=X"]
    }

    converted_prices = prices.copy()

    for name, stock in stocks.items():

        ticker = stock["ticker"]
        source_currency = stock["currency"]

        if ticker not in prices.columns:
            continue

        if source_currency == target_currency:
            continue

        converted_prices[ticker] = (
            prices[ticker]
            / rates[source_currency]
            * rates[target_currency]
        )

    return converted_prices
