
import pandas as pd
import numpy as np
from scipy.optimize import minimize


# Calculate annualized return and covariance
def prepare_portfolio_data(prices):

    weekly_prices = (
        prices.sort_index()
        .resample("W-FRI")
        .last()
        .dropna()
    )

    returns = weekly_prices.pct_change().dropna()

    if len(returns) < 12:
        raise ValueError(
            "At least 12 weekly returns are required."
        )

    mean_returns = returns.mean() * 52
    covariance = returns.cov() * 52

    return mean_returns, covariance


# Portfolio Statistics
def portfolio_statistics(
    weights,
    mean_returns,
    covariance,
    risk_free_rate
):

    portfolio_return = np.dot(
        weights,
        mean_returns
    )

    variance = np.dot(
        weights.T,
        np.dot(covariance, weights)
    )

    volatility = np.sqrt(max(variance, 0))

    sharpe = (
        (portfolio_return - risk_free_rate)
        / volatility
        if volatility > 1e-12
        else np.nan
    )

    return portfolio_return, volatility, sharpe


# Monte Carlo Simulation
def simulate_random_portfolios(
    mean_returns,
    covariance,
    risk_free_rate,
    num_portfolios=5000
):

    rng = np.random.default_rng(42)

    num_assets = len(mean_returns)

    weights = rng.dirichlet(
        np.ones(num_assets),
        size=num_portfolios
    )

    portfolio_returns = weights @ mean_returns.to_numpy()

    variances = np.einsum(
        "ij,jk,ik->i",
        weights,
        covariance.to_numpy(),
        weights
    )

    volatility = np.sqrt(
        np.maximum(variances, 0)
    )

    sharpe_ratios = np.divide(
        portfolio_returns - risk_free_rate,
        volatility,
        out=np.full(num_portfolios, np.nan),
        where=volatility > 1e-12
    )

    return pd.DataFrame({
        "Return": portfolio_returns * 100,
        "Volatility": volatility * 100,
        "Sharpe Ratio": sharpe_ratios
    })


# Portfolio Optimization
def optimize_portfolios(
    mean_returns,
    covariance,
    risk_free_rate
):

    num_assets = len(mean_returns)

    initial_weights = np.ones(num_assets) / num_assets

    bounds = [(0.0, 1.0)] * num_assets

    constraints = [{
        "type": "eq",
        "fun": lambda w: np.sum(w) - 1
    }]

    def portfolio_variance(weights):
        return weights @ covariance.to_numpy() @ weights

    def negative_sharpe(weights):

        _, _, sharpe = portfolio_statistics(
            weights,
            mean_returns,
            covariance,
            risk_free_rate
        )

        return -sharpe if np.isfinite(sharpe) else 1e6

    min_variance = minimize(
        portfolio_variance,
        initial_weights,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-10, "maxiter": 1000}
    )

    max_sharpe = minimize(
        negative_sharpe,
        initial_weights,
        method="SLSQP",
        bounds=bounds,
        constraints=constraints,
        options={"ftol": 1e-10, "maxiter": 1000}
    )

    if not min_variance.success or not max_sharpe.success:
        raise ValueError("Portfolio optimization failed.")

    return min_variance.x, max_sharpe.x


# Efficient Frontier
def calculate_efficient_frontier(
    mean_returns,
    covariance,
    min_variance_weights,
    num_points=60
):

    num_assets = len(mean_returns)

    bounds = [(0.0, 1.0)] * num_assets

    minimum_return = np.dot(
        min_variance_weights,
        mean_returns
    )

    maximum_return = mean_returns.max()

    target_returns = np.linspace(
        minimum_return,
        maximum_return,
        num_points
    )

    frontier = []

    for target in target_returns:

        constraints = [
            {
                "type": "eq",
                "fun": lambda w: np.sum(w) - 1
            },
            {
                "type": "eq",
                "fun": lambda w, t=target:
                    np.dot(w, mean_returns) - t
            }
        ]

        result = minimize(
            lambda w: w @ covariance.to_numpy() @ w,
            min_variance_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={"ftol": 1e-10, "maxiter": 1000}
        )

        if result.success:

            frontier.append({
                "Return": np.dot(
                    result.x,
                    mean_returns
                ) * 100,
                "Volatility": np.sqrt(
                    max(result.fun, 0)
                ) * 100
            })

    return pd.DataFrame(frontier)
