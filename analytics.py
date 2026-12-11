
import pandas as pd
import yfinance as yf
import streamlit as st
import numpy as np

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

# Risk Analytics

def calculate_risk_metrics(
    prices,
    benchmark_ticker=None,
    risk_free_rate=0.02
):

    prices = prices.sort_index()

    # Weekly returns
    weekly_prices = prices.resample("W-FRI").last().dropna()
    returns = weekly_prices.pct_change().dropna()

    # Annualized volatility
    volatility = returns.std() * np.sqrt(52)

    # Annualized arithmetic return
    annual_return = returns.mean() * 52

    # Sharpe Ratio
    sharpe_ratio = (
        annual_return - risk_free_rate
    ) / volatility.replace(0, np.nan)

    # Maximum Drawdown
    running_max = prices.cummax()
    drawdown = prices / running_max - 1
    max_drawdown = drawdown.min()

    # Risk Metrics Table
    risk_metrics = pd.DataFrame({
    "Annualized Return (%)": annual_return * 100,
    "Annualized Volatility (%)": volatility * 100,
    "Sharpe Ratio": sharpe_ratio,
    "Maximum Drawdown (%)": max_drawdown * 100
})

    # Beta Calculation
    if benchmark_ticker in returns.columns:

        benchmark_returns = returns[benchmark_ticker]
        benchmark_variance = benchmark_returns.var()

        if benchmark_variance > 0:

            beta = returns.apply(
                lambda col: col.cov(benchmark_returns)
                / benchmark_variance
            )

            risk_metrics["Beta"] = beta

    return risk_metrics
    
# Correlation Analysis
def calculate_correlation(prices):

    weekly_prices = (
        prices.sort_index()
        .resample("W-FRI")
        .last()
        .dropna()
    )

    returns = weekly_prices.pct_change().dropna()

    return returns.corr()