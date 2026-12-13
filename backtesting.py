
import pandas as pd
import numpy as np


# Split historical data into training and test periods
def split_backtest_data(prices, training_ratio=0.60):

    prices = prices.sort_index().dropna()

    split_index = int(len(prices) * training_ratio)

    training = prices.iloc[:split_index]
    testing = prices.iloc[split_index:]

    if len(training) < 70 or len(testing) < 30:
        raise ValueError(
            "Not enough data for training and testing."
        )

    return training, testing


# Historical Portfolio Backtest
def run_backtest(
    prices,
    weights,
    initial_capital,
    rebalancing="Buy & Hold",
    transaction_cost=0.001
):

    prices = prices.sort_index().dropna()

    if len(prices) < 2:
        raise ValueError("Not enough historical data.")

    weights = pd.Series(
        weights,
        index=prices.columns,
        dtype=float
    )

    if not np.isclose(weights.sum(), 1):
        raise ValueError("Weights must sum to 100%.")

    if (weights < 0).any():
        raise ValueError("Negative weights not supported.")

    holdings = initial_capital * weights / prices.iloc[0]

    portfolio_values = [initial_capital]
    total_costs = 0.0
    rebalance_count = 0

    frequencies = {
        "Monthly": "M",
        "Quarterly": "Q",
        "Yearly": "Y"
    }

    for i in range(1, len(prices)):

        current_prices = prices.iloc[i]

        position_values = holdings * current_prices

        current_value = position_values.sum()

        if rebalancing in frequencies:

            frequency = frequencies[rebalancing]

            previous_period = (
                prices.index[i - 1].to_period(frequency)
            )

            current_period = (
                prices.index[i].to_period(frequency)
            )

            if current_period != previous_period:

                target_values = current_value * weights

                traded_value = (
                    target_values - position_values
                ).abs().sum()

                costs = traded_value * transaction_cost

                current_value -= costs

                total_costs += costs
                rebalance_count += 1

                holdings = (
                    current_value * weights
                    / current_prices
                )

        portfolio_values.append(current_value)

    result = pd.Series(
        portfolio_values,
        index=prices.index,
        name="Portfolio"
    )

    return result, total_costs, rebalance_count
