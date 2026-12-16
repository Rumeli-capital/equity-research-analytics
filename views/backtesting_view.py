import pandas as pd
import numpy as np
import yfinance as yf
import streamlit as st
import plotly.express as px
from theme import style_chart
from stocks import stocks
from benchmarks import benchmarks
from analytics import convert_currency
from portfolio import calculate_portfolio_metrics
from data_loader import get_historical_prices
from optimization import (
    prepare_portfolio_data,
    optimize_portfolios
)

from backtesting import (
    split_backtest_data,
    run_backtest
)


def show_portfolio_backtesting():
    st.header("Portfolio Backtesting")

    st.caption(
        "Out-of-sample portfolio evaluation "
        "with historical training and test periods."
    )

    backtest_companies = st.sidebar.multiselect(
        "Backtest Companies",
        options=list(stocks.keys()),
        default=["Apple", "Microsoft", "Nvidia"]
    )

    if len(backtest_companies) < 2:
        st.warning("Select at least two companies.")
        st.stop()

    backtest_period = st.sidebar.selectbox(
        "Backtest Time Period",
        ["2y", "5y", "10y"],
        index=1
    )

    backtest_currency = st.sidebar.selectbox(
        "Backtest Currency",
        ["EUR", "USD", "KRW"]
    )

    backtest_capital = st.sidebar.number_input(
        "Backtest Initial Investment",
        min_value=100.0,
        value=10000.0,
        step=1000.0
    )

    training_ratio = st.sidebar.slider(
        "Training Period (%)",
        min_value=40,
        max_value=80,
        value=60,
        step=5
    ) / 100

    rebalancing = st.sidebar.selectbox(
        "Rebalancing Frequency",
        ["Buy & Hold", "Monthly", "Quarterly", "Yearly"]
    )

    transaction_cost = st.sidebar.number_input(
        "Transaction Cost (%)",
        min_value=0.0,
        max_value=2.0,
        value=0.10,
        step=0.05
    ) / 100

    backtest_risk_free_rate = st.sidebar.number_input(
        "Backtest Risk-Free Rate (%)",
        min_value=0.0,
        max_value=20.0,
        value=2.0,
        step=0.25
    ) / 100

    backtest_benchmark = st.sidebar.selectbox(
        "Backtest Benchmark",
        list(benchmarks.keys())
    )

    # Download Backtest Data

    backtest_assets = {
        name: stocks[name]
        for name in backtest_companies
    }

    backtest_assets[backtest_benchmark] = (
        benchmarks[backtest_benchmark]
    )

    backtest_tickers = [
        asset["ticker"]
        for asset in backtest_assets.values()
    ]

    with st.spinner("Loading historical backtest data..."):

        backtest_prices = get_historical_prices(
            tuple(sorted(backtest_tickers)),
            backtest_period
        )

    if backtest_prices.empty:
        st.error("No historical backtest data available.")
        st.stop()

    try:

        backtest_prices = convert_currency(
            backtest_prices,
            backtest_assets,
            backtest_currency,
            backtest_period
        )

    except ValueError as error:

        st.error(str(error))
        st.stop()

    missing_tickers = [
        ticker
        for ticker in backtest_tickers
        if ticker not in backtest_prices.columns
        or backtest_prices[ticker].dropna().empty
    ]

    if missing_tickers:

        st.error(
            "Missing backtest data: "
            + ", ".join(missing_tickers)
        )

        st.stop()

    backtest_prices = backtest_prices.dropna()

    try:

        training_prices, testing_prices = (
            split_backtest_data(
                backtest_prices,
                training_ratio
            )
        )

    except ValueError as error:

        st.error(str(error))
        st.stop()

    # Display Training and Testing Periods

    col1, col2 = st.columns(2)

    col1.metric(
        "Training Observations",
        len(training_prices)
    )

    col2.metric(
        "Testing Observations",
        len(testing_prices)
    )

    st.write(
        f"Training Period: "
        f"{training_prices.index[0]:%d.%m.%Y} - "
        f"{training_prices.index[-1]:%d.%m.%Y}"
    )

    st.write(
        f"Test Period: "
        f"{testing_prices.index[0]:%d.%m.%Y} - "
        f"{testing_prices.index[-1]:%d.%m.%Y}"
    )

    # Train Portfolio Optimization

    backtest_benchmark_ticker = benchmarks[
        backtest_benchmark
    ]["ticker"]

    training_stocks = training_prices.drop(
        columns=[backtest_benchmark_ticker]
    )

    testing_stocks = testing_prices.drop(
        columns=[backtest_benchmark_ticker]
    )

    try:

        mean_returns, covariance = (
            prepare_portfolio_data(training_stocks)
        )

        min_weights, max_weights = optimize_portfolios(
            mean_returns,
            covariance,
            backtest_risk_free_rate
        )

    except ValueError as error:

        st.error(str(error))
        st.stop()

    equal_weights = (
        np.ones(len(mean_returns))
        / len(mean_returns)
    )

    backtest_strategies = {
        "Equal Weight": equal_weights,
        "Minimum Variance": min_weights,
        "Maximum Sharpe": max_weights
    }

    # Show Training-Based Allocation

    st.subheader("Training-Based Portfolio Allocation")

    backtest_allocation = pd.DataFrame(
        backtest_strategies,
        index=mean_returns.index
    ) * 100

    backtest_names = {
        asset["ticker"]: name
        for name, asset in backtest_assets.items()
    }

    backtest_allocation = backtest_allocation.rename(
        index=backtest_names
    )

    st.dataframe(
        backtest_allocation.style.format("{:.2f}%")
    )

    # Out-of-Sample Backtesting

    backtest_results = {}
    backtest_metrics = []

    for strategy, weights in backtest_strategies.items():

        portfolio_series, costs, trades = run_backtest(
            testing_stocks[mean_returns.index],
            weights,
            backtest_capital,
            rebalancing,
            transaction_cost
        )

        backtest_results[strategy] = portfolio_series

        metrics = calculate_portfolio_metrics(
            portfolio_series,
            backtest_risk_free_rate
        )

        metrics["Strategy"] = strategy
        metrics["Transaction Costs"] = costs
        metrics["Rebalancing Events"] = trades

        backtest_metrics.append(metrics)

    # Benchmark Performance

    benchmark_test_prices = testing_prices[
        backtest_benchmark_ticker
    ]

    benchmark_series = (
        benchmark_test_prices
        / benchmark_test_prices.iloc[0]
        * backtest_capital
    )

    backtest_results[backtest_benchmark] = (
        benchmark_series
    )

    benchmark_metrics = calculate_portfolio_metrics(
        benchmark_series,
        backtest_risk_free_rate
    )

    benchmark_metrics["Strategy"] = backtest_benchmark
    benchmark_metrics["Transaction Costs"] = 0.0
    benchmark_metrics["Rebalancing Events"] = 0

    backtest_metrics.append(benchmark_metrics)

    # Performance Chart

    st.subheader("Out-of-Sample Performance")

    backtest_comparison = pd.DataFrame(
        backtest_results
    )

    fig_backtest = px.line(
        backtest_comparison,
        labels={
            "value": f"Portfolio Value ({backtest_currency})",
            "variable": "Strategy",
            "Date": "Date"
        },
        title="Historical Backtest Comparison"
    )

    fig_backtest.update_layout(height=600)

    st.plotly_chart(
        fig_backtest,
        key="backtest_performance_chart"
    )

    # Backtest Results

    st.subheader("Backtest Performance Metrics")

    results_table = pd.DataFrame(
        backtest_metrics
    ).set_index("Strategy")

    benchmark_return = results_table.loc[
        backtest_benchmark,
        "Total Return (%)"
    ]

    results_table["Excess Return (pp)"] = (
        results_table["Total Return (%)"]
        - benchmark_return
    )

    st.dataframe(
        results_table.style.format(
            "{:.2f}",
            na_rep="N/A"
        )
    )

    st.subheader("Backtest Methodology")

    st.info(
        "Portfolio weights are optimized exclusively "
        "using training data. Performance is evaluated "
        "using subsequent out-of-sample test data."
    )

    st.caption(
        "Historical simulation only. Transaction costs "
        "are estimated. Taxes, initial purchase costs "
        "and market impact are not included."
    )