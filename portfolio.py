
import pandas as pd
import numpy as np


# Portfolio Simulation
def simulate_portfolio(prices, weights, initial_capital):

    prices = prices.sort_index().dropna()

    if len(prices) < 2:
        raise ValueError("Not enough historical data.")

    weights = pd.Series(weights, dtype=float)

    weights = weights.reindex(prices.columns)

    if weights.isna().any():
        raise ValueError("Missing portfolio weights.")

    if (weights < 0).any():
        raise ValueError("Negative weights are not supported.")

    if not np.isclose(weights.sum(), 1.0):
        raise ValueError("Portfolio weights must sum to 100%.")

    # Initial allocation
    initial_allocation = initial_capital * weights

    # Calculate initial holdings
    holdings = initial_allocation / prices.iloc[0]

    # Historical value of individual positions
    position_values = prices.multiply(
        holdings,
        axis=1
    )

    # Total portfolio value
    portfolio_value = position_values.sum(axis=1)

    portfolio_value.name = "Portfolio"

    return portfolio_value, position_values


# Portfolio Risk Metrics
def calculate_portfolio_metrics(
    portfolio_value,
    risk_free_rate=0.02
):

    total_return = (
        portfolio_value.iloc[-1]
        / portfolio_value.iloc[0] - 1
    )

    elapsed_years = (
        portfolio_value.index[-1]
        - portfolio_value.index[0]
    ).days / 365.25

    annualized_return = (
        (1 + total_return) ** (1 / elapsed_years) - 1
        if elapsed_years > 0 else np.nan
    )

    weekly_prices = (
        portfolio_value.resample("W-FRI")
        .last()
        .dropna()
    )

    weekly_returns = weekly_prices.pct_change().dropna()

    volatility = weekly_returns.std() * np.sqrt(52)

    arithmetic_return = weekly_returns.mean() * 52

    sharpe_ratio = (
        (arithmetic_return - risk_free_rate) / volatility
        if pd.notna(volatility) and volatility > 0
        else np.nan
    )

    drawdown = (
        portfolio_value / portfolio_value.cummax() - 1
    )

    return {
        "Total Return (%)": total_return * 100,
        "Annualized Return (%)": annualized_return * 100,
        "Annualized Volatility (%)": volatility * 100,
        "Sharpe Ratio": sharpe_ratio,
        "Maximum Drawdown (%)": drawdown.min() * 100
    }
