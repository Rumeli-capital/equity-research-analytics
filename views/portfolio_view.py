import pandas as pd
import numpy as np
import yfinance as yf
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from theme import style_chart
from stocks import stocks
from benchmarks import benchmarks
from analytics import convert_currency
from data_loader import get_historical_prices
from portfolio import (
    simulate_portfolio,
    calculate_portfolio_metrics
)

from optimization import (
    prepare_portfolio_data,
    portfolio_statistics,
    simulate_random_portfolios,
    optimize_portfolios,
    calculate_efficient_frontier
)


def show_portfolio_simulator():
    st.header("Portfolio Simulator")

    st.caption(
        "Historical buy-and-hold portfolio simulation"
    )

    portfolio_companies = st.sidebar.multiselect(
        "Select Portfolio Companies",
        options=list(stocks.keys()),
        default=["Apple", "Microsoft", "Nvidia"]
    )

    if not portfolio_companies:
        st.warning("Select at least one company.")
        st.stop()

    initial_capital = st.sidebar.number_input(
        "Initial Investment",
        min_value=100.0,
        value=10000.0,
        step=1000.0
    )

    portfolio_currency = st.sidebar.selectbox(
        "Portfolio Currency",
        ["EUR", "USD", "KRW"]
    )

    portfolio_periods = {
        "6 Months": "6mo",
        "1 Year": "1y",
        "2 Years": "2y",
        "5 Years": "5y",
        "10 Years": "10y"
    }

    portfolio_period_label = st.sidebar.selectbox(
        "Portfolio Time Period",
        list(portfolio_periods.keys()),
        index=1
    )

    portfolio_period = portfolio_periods[
        portfolio_period_label
    ]

    portfolio_benchmark = st.sidebar.selectbox(
        "Portfolio Benchmark",
        list(benchmarks.keys())
    )

    portfolio_risk_free_rate = st.sidebar.number_input(
        "Portfolio Risk-Free Rate (%)",
        min_value=0.0,
        max_value=20.0,
        value=2.0,
        step=0.25
    ) / 100

    # Portfolio Weight Selection

    st.subheader("Portfolio Allocation")

    equal_weight = st.checkbox(
        "Equal Weight Portfolio",
        value=True
    )

    portfolio_weights = {}

    for company in portfolio_companies:

        if equal_weight:

            weight = 100 / len(portfolio_companies)

        else:

            weight = st.number_input(
                f"{company} Weight (%)",
                min_value=0.0,
                max_value=100.0,
                value=round(
                    100 / len(portfolio_companies), 2
                ),
                step=1.0,
                key=f"weight_{company}"
            )

        portfolio_weights[company] = weight

    total_weight = sum(portfolio_weights.values())

    st.metric(
        "Total Portfolio Weight",
        f"{total_weight:.2f}%"
    )

    if abs(total_weight - 100) > 0.02:

        st.warning(
            "Portfolio weights must sum to 100%."
        )

        st.stop()

    allocation = pd.DataFrame({
        "Company": list(portfolio_weights.keys()),
        "Weight (%)": list(portfolio_weights.values())
    })

    allocation["Initial Investment"] = (
        allocation["Weight (%)"]
        / total_weight
        * initial_capital
    )

    st.dataframe(
        allocation.style.format({
            "Weight (%)": "{:.2f}%",
            "Initial Investment": "{:,.2f}"
        }),
        hide_index=True
    )

    fig_allocation = px.pie(
        allocation,
        names="Company",
        values="Weight (%)",
        hole=0.5,
        title="Initial Portfolio Allocation"
    )

    st.plotly_chart(fig_allocation)

    # Portfolio Historical Data

    portfolio_assets = {
        name: stocks[name]
        for name in portfolio_companies
        if portfolio_weights[name] > 0
    }

    portfolio_assets[portfolio_benchmark] = (
        benchmarks[portfolio_benchmark]
    )

    portfolio_tickers = [
        asset["ticker"]
        for asset in portfolio_assets.values()
    ]

    with st.spinner("Simulating portfolio..."):

        portfolio_prices = get_historical_prices(
            tuple(sorted(portfolio_tickers)),
            portfolio_period
        )

    if portfolio_prices.empty:
        st.error("No historical portfolio data available.")
        st.stop()

    try:

        portfolio_prices = convert_currency(
            portfolio_prices,
            portfolio_assets,
            portfolio_currency,
            portfolio_period
        )

    except ValueError as error:

        st.error(str(error))
        st.stop()

    # Validate available price data

    missing_tickers = [
        ticker
        for ticker in portfolio_tickers
        if ticker not in portfolio_prices.columns
        or portfolio_prices[ticker].dropna().empty
    ]

    if missing_tickers:

        st.error(
            "Missing portfolio data: "
            + ", ".join(missing_tickers)
        )

        st.stop()

    portfolio_prices = portfolio_prices.dropna()

    if len(portfolio_prices) < 2:

        st.error("Not enough overlapping price data.")
        st.stop()

    benchmark_ticker = benchmarks[
        portfolio_benchmark
    ]["ticker"]

    benchmark_prices = portfolio_prices[
        benchmark_ticker
    ]

    stock_prices = portfolio_prices.drop(
        columns=[benchmark_ticker]
    )

    ticker_weights = {
        stocks[name]["ticker"]: weight / total_weight
        for name, weight in portfolio_weights.items()
        if weight > 0
    }

    portfolio_value, position_values = simulate_portfolio(
        stock_prices,
        ticker_weights,
        initial_capital
    )

    benchmark_value = (
        benchmark_prices
        / benchmark_prices.iloc[0]
        * initial_capital
    )

    comparison = pd.DataFrame({
        "Portfolio": portfolio_value,
        portfolio_benchmark: benchmark_value
    })

    st.caption(
        f"Effective simulation period: "
        f"{comparison.index[0]:%d.%m.%Y} - "
        f"{comparison.index[-1]:%d.%m.%Y}"
    )

    st.subheader("Historical Portfolio Performance")

    fig_portfolio = px.line(
        comparison,
        labels={
            "value": f"Portfolio Value ({portfolio_currency})",
            "variable": "Investment",
            "Date": "Date"
        }
    )

    fig_portfolio.update_layout(height=550)

    st.plotly_chart(fig_portfolio)

    # Portfolio Performance Metrics

    final_value = portfolio_value.iloc[-1]

    portfolio_profit = final_value - initial_capital

    portfolio_return = (
        final_value / initial_capital - 1
    ) * 100

    benchmark_return = (
        benchmark_value.iloc[-1]
        / initial_capital - 1
    ) * 100

    excess_return = portfolio_return - benchmark_return

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Final Portfolio Value",
        f"{final_value:,.2f} {portfolio_currency}"
    )

    col2.metric(
        "Portfolio Profit",
        f"{portfolio_profit:,.2f} {portfolio_currency}"
    )

    col3.metric(
        "Portfolio Return",
        f"{portfolio_return:.2f}%"
    )

    col4.metric(
        "Excess Return",
        f"{excess_return:+.2f} pp"
    )

    # Portfolio Risk Analysis

    st.divider()
    st.subheader("Portfolio Risk Analytics")

    portfolio_metrics = calculate_portfolio_metrics(
        portfolio_value,
        portfolio_risk_free_rate
    )

    benchmark_metrics = calculate_portfolio_metrics(
        benchmark_value,
        portfolio_risk_free_rate
    )

    metrics_comparison = pd.DataFrame({
        "Portfolio": portfolio_metrics,
        portfolio_benchmark: benchmark_metrics
    })

    st.dataframe(
        metrics_comparison.style.format(
            "{:.2f}",
            na_rep="N/A"
        )
    )

    # Portfolio Weight Development

    st.subheader("Portfolio Weight Development")

    historical_weights = position_values.div(
        portfolio_value,
        axis=0
    ) * 100

    portfolio_ticker_names = {
        stocks[name]["ticker"]: name
        for name in portfolio_companies
    }

    historical_weights = historical_weights.rename(
        columns=portfolio_ticker_names
    )

    fig_weights = px.area(
        historical_weights,
        labels={
            "value": "Portfolio Weight (%)",
            "variable": "Company",
            "Date": "Date"
        }
    )

    fig_weights.update_layout(height=450)

    st.plotly_chart(fig_weights)

    st.caption(
        "Historical simulation only. "
        "No transaction costs, taxes or rebalancing."
    )
    # Portfolio Optimization

    st.divider()
    st.header("Portfolio Optimization")

    st.caption(
        "Modern Portfolio Theory - Markowitz Optimization"
    )

    if st.checkbox("Show Portfolio Optimization"):

        if stock_prices.shape[1] < 2:

            st.warning(
                "Select at least two positively weighted "
                "companies for portfolio optimization."
            )

            st.stop()

        num_simulations = st.selectbox(
            "Number of Simulated Portfolios",
            [1000, 5000, 10000, 20000],
            index=1
        )

        try:

            with st.spinner("Optimizing portfolios..."):

                mean_returns, covariance = (
                    prepare_portfolio_data(stock_prices)
                )

                random_portfolios = simulate_random_portfolios(
                    mean_returns,
                    covariance,
                    portfolio_risk_free_rate,
                    num_simulations
                )

                min_weights, max_weights = optimize_portfolios(
                    mean_returns,
                    covariance,
                    portfolio_risk_free_rate
                )

                frontier = calculate_efficient_frontier(
                    mean_returns,
                    covariance,
                    min_weights
                )

        except ValueError as error:

            st.warning(str(error))
            st.stop()

        if mean_returns.max() <= portfolio_risk_free_rate:

            st.warning(
                "All estimated asset returns are below or "
                "equal to the risk-free rate. Maximum Sharpe "
                "results should be interpreted with caution."
            )


    

        # Efficient Frontier Visualization

        fig_frontier = px.scatter(
            random_portfolios,
            x="Volatility",
            y="Return",
            color="Sharpe Ratio",
            color_continuous_scale="Viridis",
            opacity=0.5,
            title="Efficient Frontier"
        )

        if not frontier.empty:

            fig_frontier.add_trace(
                go.Scatter(
                    x=frontier["Volatility"],
                    y=frontier["Return"],
                    mode="lines",
                    name="Efficient Frontier",
                    line=dict(color="green", width=4)
                )
            )

        current_weights = np.array([
            ticker_weights[ticker]
            for ticker in mean_returns.index
        ])

        optimized_portfolios = {
            "Your Initial Allocation": current_weights,
            "Minimum Variance": min_weights,
            "Maximum Sharpe": max_weights
        }

        marker_colors = {
            "Your Initial Allocation": "#9333ea",
            "Minimum Variance": "#2563eb",
            "Maximum Sharpe": "#d97706"
        }

        optimization_results = []

        for name, weights in optimized_portfolios.items():

            ret, vol, sharpe = portfolio_statistics(
                weights,
                mean_returns,
                covariance,
                portfolio_risk_free_rate
            )

            optimization_results.append({
                "Portfolio": name,
                "Annualized Return (%)": ret * 100,
                "Annualized Volatility (%)": vol * 100,
                "Sharpe Ratio": sharpe
            })

            fig_frontier.add_trace(
                go.Scatter(
                    x=[vol * 100],
                    y=[ret * 100],
                    mode="markers",
                    name=name,
                    marker=dict(
                        size=15,
                        color=marker_colors[name],
                        symbol="diamond"
                    )
                )
            )

        fig_frontier.update_layout(
            height=650,
            xaxis_title="Annualized Volatility (%)",
            yaxis_title="Estimated Annualized Return (%)"
        )

            
        st.plotly_chart(fig_frontier, key="efficient_frontier_chart")

        # Optimization Results

        st.subheader("Optimized Portfolio Comparison")

        optimization_table = pd.DataFrame(
            optimization_results
        ).set_index("Portfolio")

        st.dataframe(
            optimization_table.style.format(
                "{:.2f}",
                na_rep="N/A"
            )
        )

        # Optimized Asset Allocation

        st.subheader("Optimal Asset Allocation")

        allocation_comparison = pd.DataFrame({
            "Your Initial Allocation": current_weights,
            "Minimum Variance": min_weights,
            "Maximum Sharpe": max_weights
        }, index=mean_returns.index) * 100

        allocation_comparison = (
            allocation_comparison.rename(
                index=portfolio_ticker_names
            )
        )

        allocation_comparison.index.name = "Company"

        st.dataframe(
            allocation_comparison.style.format("{:.2f}%")
        )

        fig_optimized_allocation = px.bar(
            allocation_comparison.T,
            barmode="stack",
            title="Portfolio Allocation Comparison",
            labels={
                "value": "Weight (%)",
                "index": "Portfolio",
                "variable": "Company"
            }
        )

        fig_optimized_allocation.update_layout(
            height=450,
            yaxis_range=[0, 100]
        )

        st.plotly_chart(fig_optimized_allocation)

        st.caption(
            "Optimization uses historical estimates and "
            "constant portfolio weights. Results are not "
            "forecasts of future performance."
        )
