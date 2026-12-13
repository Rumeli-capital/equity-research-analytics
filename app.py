#Import functions
import yfinance as yf
import pandas as pd
import plotly.express as px
import streamlit as st
from stocks import stocks
from analytics import (
    convert_currency,
    calculate_risk_metrics,
    calculate_correlation
)
from benchmarks import benchmarks
from fundamentals import calculate_fundamentals
import plotly.graph_objects as go

from technical import (
    get_technical_data,
    calculate_technical_indicators
)
import numpy as np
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
from backtesting import (
    split_backtest_data,
    run_backtest
)
#Configurate dashboard
st.set_page_config(
    page_title="Rumeli Capital | Equity Research",
    layout="wide")

st.title("Rumeli Capital - Equity Research")
# Dashboard Navigation

st.sidebar.title("Rumeli Capital")

selected_page = st.sidebar.radio(
    "Navigation",
    [
        "Market Overview",
        "Performance Analysis",
        "Risk Analytics",
        "Fundamental Analysis",
        "Technical Analysis",
        "Portfolio Simulator",
        "Portfolio Backtesting"
    ]
)
st.sidebar.divider()

# Market Overview

if selected_page == "Market Overview":

    st.header("Market Overview")

    st.caption(
        "Global Equity Research & Market Intelligence"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Companies", len(stocks))

    col2.metric(
        "Sectors",
        len({s["sector"] for s in stocks.values()})
    )

    col3.metric(
        "Countries",
        len({s["country"] for s in stocks.values()})
    )

    col4.metric("Benchmarks", len(benchmarks))

    st.divider()

    # Stock Universe

    st.subheader("Stock Universe")

    overview = pd.DataFrame.from_dict(
        stocks,
        orient="index"
    )

    overview.index.name = "Company"

    st.dataframe(overview)

    # Sector Distribution

    sector_distribution = (
        overview["sector"]
        .value_counts()
        .reset_index()
    )

    sector_distribution.columns = [
        "Sector", "Companies"
    ]

    fig_sector = px.pie(
        sector_distribution,
        names="Sector",
        values="Companies",
        hole=0.5,
        title="Sector Distribution"
    )

    st.plotly_chart(fig_sector)

    # Country Distribution

    country_distribution = (
        overview["country"]
        .value_counts()
        .reset_index()
    )

    country_distribution.columns = [
        "Country", "Companies"
    ]

    fig_country = px.bar(
        country_distribution,
        x="Country",
        y="Companies",
        color="Country",
        title="Geographical Distribution"
    )

    st.plotly_chart(fig_country)

    st.stop()


# Technical Analysis

if selected_page == "Technical Analysis":

    st.header("Technical Analysis")

    technical_company = st.sidebar.selectbox(
        "Select Company",
        list(stocks.keys())
    )

    technical_ticker = stocks[technical_company]["ticker"]

    technical_periods = {
        "3 Months": 3,
        "6 Months": 6,
        "1 Year": 12,
        "2 Years": 24,
        "5 Years": 60
    }

    technical_period = st.sidebar.selectbox(
        "Select Technical Period",
        list(technical_periods.keys()),
        index=2
    )

    selected_indicators = st.sidebar.multiselect(
        "Technical Indicators",
        [
            "SMA 50",
            "SMA 200",
            "EMA 20",
            "Bollinger Bands"
        ],
        default=["SMA 50", "SMA 200"]
    )

    with st.spinner("Loading technical data..."):

        technical_data = get_technical_data(
            technical_ticker
        )

    if technical_data.empty:
        st.error("No technical data available.")
        st.stop()

    technical_data = calculate_technical_indicators(
        technical_data
    )

    # Filter displayed time period
    start_date = (
        technical_data.index[-1]
        - pd.DateOffset(
            months=technical_periods[technical_period]
        )
    )

    chart_data = technical_data.loc[start_date:].copy()

    st.subheader(
        f"{technical_company} ({technical_ticker})"
    )

    st.caption(
        f"Currency: {stocks[technical_company]['currency']}"
        " | Adjusted historical prices"
    )

    # Key Metrics
    latest = chart_data.iloc[-1]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Last Adjusted Price",
        f"{latest['Close']:.2f}"
    )

    col2.metric(
        "RSI",
        f"{latest['RSI']:.2f}"
    )

    col3.metric(
        "MACD",
        f"{latest['MACD']:.2f}"
    )

    col4.metric(
        "SMA 200",
        f"{latest['SMA 200']:.2f}"
        if pd.notna(latest["SMA 200"])
        else "N/A"
    )

    # Candlestick Chart

    fig_technical = go.Figure()

    fig_technical.add_trace(
        go.Candlestick(
            x=chart_data.index,
            open=chart_data["Open"],
            high=chart_data["High"],
            low=chart_data["Low"],
            close=chart_data["Close"],
            name="Price"
        )
    )

    for indicator in selected_indicators:

        if indicator == "Bollinger Bands":

            for band in ["Upper Band", "Lower Band"]:

                fig_technical.add_trace(
                    go.Scatter(
                        x=chart_data.index,
                        y=chart_data[band],
                        name=band,
                        line=dict(dash="dot")
                    )
                )

        else:

            fig_technical.add_trace(
                go.Scatter(
                    x=chart_data.index,
                    y=chart_data[indicator],
                    name=indicator
                )
            )

    fig_technical.update_layout(
        title="Price Chart & Technical Indicators",
        height=650,
        xaxis_rangeslider_visible=False
    )

    st.plotly_chart(fig_technical)

    # Trading Volume

    st.subheader("Trading Volume")

    volume_colors = np.where(
        chart_data["Close"] >= chart_data["Open"],
        "#16a34a",
        "#dc2626"
    )

    fig_volume = go.Figure(
        go.Bar(
            x=chart_data.index,
            y=chart_data["Volume"],
            marker_color=volume_colors,
            name="Volume"
        )
    )

    fig_volume.update_layout(
        height=300,
        yaxis_title="Trading Volume"
    )

    st.plotly_chart(fig_volume)

    # Relative Strength Index

    st.subheader("Relative Strength Index (RSI)")

    fig_rsi = go.Figure()

    fig_rsi.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data["RSI"],
            name="RSI",
            line=dict(color="#8b5cf6")
        )
    )

    fig_rsi.add_hline(
        y=70,
        line_dash="dash",
        line_color="red",
        annotation_text="Overbought"
    )

    fig_rsi.add_hline(
        y=30,
        line_dash="dash",
        line_color="green",
        annotation_text="Oversold"
    )

    fig_rsi.update_layout(
        height=300,
        yaxis_range=[0, 100]
    )

    st.plotly_chart(fig_rsi)

    # MACD Analysis

    st.subheader("MACD Analysis")

    fig_macd = go.Figure()

    fig_macd.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data["MACD"],
            name="MACD",
            line=dict(color="#3979bc")
        )
    )

    fig_macd.add_trace(
        go.Scatter(
            x=chart_data.index,
            y=chart_data["MACD Signal"],
            name="Signal Line",
            line=dict(color="#d97706")
        )
    )

    histogram_colors = np.where(
        chart_data["MACD Histogram"] >= 0,
        "#16a34a",
        "#dc2626"
    )

    fig_macd.add_trace(
        go.Bar(
            x=chart_data.index,
            y=chart_data["MACD Histogram"],
            name="Histogram",
            marker_color=histogram_colors
        )
    )

    fig_macd.update_layout(height=350)

    st.plotly_chart(fig_macd)

    st.caption(
        "Technical indicators are based on historical "
        "prices and do not predict future returns."
    )

    st.stop()

# Portfolio Simulator

if selected_page == "Portfolio Simulator":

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

        portfolio_prices = yf.download(
            portfolio_tickers,
            period=portfolio_period,
            auto_adjust=True,
            progress=False
        )["Close"]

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

    st.stop()

# Portfolio Backtesting

if selected_page == "Portfolio Backtesting":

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

        backtest_prices = yf.download(
            backtest_tickers,
            period=backtest_period,
            auto_adjust=True,
            progress=False
        )["Close"]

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

    st.stop()

# Dashboard Filters
st.sidebar.header("Dashboard Settings")

# Available sectors
sectors = sorted({
    stock["sector"] for stock in stocks.values()})

# Sector selection
selected_sector = st.sidebar.selectbox(
    "Select Sector",
    ["All Sectors"] + sectors)

# Filter companies by sector
filtered_stocks = {
    name: stock
    for name, stock in stocks.items()
    if selected_sector == "All Sectors"
    or stock["sector"] == selected_sector}

# Company selection
selected_companies = st.sidebar.multiselect(
    "Select Companies",
    options=list(filtered_stocks.keys()),
    default=list(filtered_stocks.keys()))

# Extract selected tickers
tickers = [
    stocks[name]["ticker"]
    for name in selected_companies]

if not tickers:
    st.warning("Please select at least one company.")
    st.stop()
# Time Period Selection

periods = {
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "Year to Date": "ytd",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y",
    "10 Years": "10y",
    "Maximum": "max"
}

selected_period = st.sidebar.selectbox(
    "Select Time Period",
    options=list(periods.keys()),
    index=4
)

period = periods[selected_period]
# Currency Selection

selected_currency = st.sidebar.selectbox(
    "Select Currency",
    ["Local Currency", "EUR", "USD", "KRW"],
    index=1)
    # Benchmark Selection

selected_benchmark = st.sidebar.selectbox(
    "Select Benchmark",
    ["None"] + list(benchmarks.keys()),
    index=1
)

comparison_assets = {
    name: stocks[name]
    for name in selected_companies
}

if selected_benchmark != "None":
    comparison_assets[selected_benchmark] = (
        benchmarks[selected_benchmark]
    )

    tickers.append(
        benchmarks[selected_benchmark]["ticker"]
    )
#Reference historical data
prices = yf.download(
    tickers,
    period=period,
    auto_adjust=True
)["Close"]
# Currency Conversion

try:
    prices = convert_currency(
        prices,
        comparison_assets,
        selected_currency,
        period
    )
except ValueError as error:
    st.error(str(error))
    st.stop()

prices = prices.dropna(axis=1, how="all")

if prices.empty:
    st.error("No valid price data available.")
    st.stop()

# Common Comparison Period

missing_assets = [
    name
    for name, asset in comparison_assets.items()
    if asset["ticker"] not in prices.columns
]

if missing_assets:
    st.warning(
        "Missing data: " + ", ".join(missing_assets)
    )

prices = prices.dropna(how="any")

if len(prices) < 2:
    st.error("Not enough overlapping trading data.")
    st.stop()

st.caption(
    f"Effective comparison period: "
    f"{prices.index[0]:%d.%m.%Y} - "
    f"{prices.index[-1]:%d.%m.%Y}"
)

st.caption(
    f"Common trading days: {len(prices)}"
)

st.caption(f"Selected currency: {selected_currency}")
st.subheader("Historical Stock Prices")
st.dataframe(prices)
#Create diagram
normalized_prices = prices.apply(lambda col: col / col.dropna().iloc[0] * 100)

st.subheader("Relative Stock Performance")

ticker_to_name = {
    asset["ticker"]: name
    for name, asset in comparison_assets.items()}

normalized_prices = normalized_prices.rename(
    columns=ticker_to_name)

fig = px.line(
    normalized_prices,
    labels={
        "value": "Indexed Performance",
        "Date": "Date",
        "variable": "Company" })

fig.update_traces(connectgaps=True)
# Highlight Benchmark

if selected_benchmark != "None":
    fig.update_traces(
        line=dict(
            color="gray",
            dash="dash",
            width=3
        ),
        selector=dict(name=selected_benchmark))
st.plotly_chart(fig)

# Performance Ranking

performance = (
    prices.iloc[-1] / prices.iloc[0] - 1
) * 100

performance = performance.rename(ticker_to_name)

ranking = performance.to_frame(name="Return (%)")

ranking.index.name = "Company"

# Benchmark Comparison

if selected_benchmark != "None":

    if selected_benchmark in performance.index:

        benchmark_return = performance[selected_benchmark]

        ranking = ranking.drop(
            index=selected_benchmark
        )

        st.metric(
            f"{selected_benchmark} Return",
            f"{benchmark_return:.2f}%"
        )

        if selected_currency != "Local Currency":

            ranking["Excess Return (pp)"] = (
                ranking["Return (%)"] - benchmark_return
            )

            ranking["Market Performance"] = (
                ranking["Excess Return (pp)"].apply(
                    lambda x: "Outperformance" if x > 0
                    else "Underperformance" if x < 0
                    else "Equal Performance"
                )
            )

        else:
            st.warning(
                "Select a common currency for "
                "excess return analysis."
            )

    else:
        st.warning("Benchmark data unavailable.")

# Sort Performance Ranking

ranking = ranking.sort_values(
    "Return (%)",
    ascending=False
)

st.subheader("Performance Ranking")

st.dataframe(
    ranking.style.format({
        "Return (%)": "{:.2f}%",
        "Excess Return (pp)": "{:+.2f}"
    })
)

# Performance Ranking Chart

ranking_chart = ranking.reset_index()

ranking_chart["Performance"] = (
    ranking_chart["Return (%)"].apply(
        lambda x: "Positive" if x >= 0
        else "Negative"
    )
)

fig_ranking = px.bar(
    ranking_chart,
    x="Return (%)",
    y="Company",
    orientation="h",
    color="Performance",
    color_discrete_map={
        "Positive": "#16a34a",
        "Negative": "#dc2626"
    },
    title="Stock Performance Ranking"
)

fig_ranking.update_layout(
    yaxis=dict(autorange="reversed"),
    showlegend=False,
    height=max(400, len(ranking_chart) * 35)
)

st.plotly_chart(fig_ranking)

# Risk Analytics

st.divider()
st.header("Risk Analytics")

risk_free_rate = st.sidebar.number_input(
    "Risk-Free Rate (%)",
    min_value=0.0,
    max_value=20.0,
    value=2.0,
    step=0.25
) / 100

benchmark_ticker = None

if selected_benchmark != "None":
    benchmark_ticker = benchmarks[selected_benchmark]["ticker"]

if len(prices.resample("W-FRI").last().dropna()) < 4:

    st.warning(
        "Not enough weekly observations for risk analysis."
    )

else:

    risk_metrics = calculate_risk_metrics(
        prices,
        benchmark_ticker=benchmark_ticker,
        risk_free_rate=risk_free_rate
    )

    risk_metrics = risk_metrics.rename(
        index=ticker_to_name
    )

    risk_metrics.index.name = "Company"

    st.subheader("Risk Metrics")

    st.dataframe(
        risk_metrics.style.format("{:.2f}", na_rep="N/A")
    )

    st.caption(
        "Risk metrics are estimated using historical data."
    )

    # Risk-Return Scatter Plot

    st.subheader("Risk-Return Analysis")

    risk_plot = risk_metrics.reset_index()

    risk_plot["Sector"] = risk_plot["Company"].map(
        lambda name: stocks.get(name, {}).get(
            "sector", "Benchmark"
        )
    )

    fig_risk = px.scatter(
        risk_plot,
        x="Annualized Volatility (%)",
        y="Annualized Return (%)",
        color="Sector",
        text="Company",
        hover_data=["Sharpe Ratio", "Maximum Drawdown (%)"],
        title="Annualized Risk vs. Return"
    )

    fig_risk.update_traces(
        textposition="top center",
        marker=dict(size=12)
    )

    fig_risk.update_layout(
        height=600
    )

    st.plotly_chart(fig_risk)

    # Correlation Heatmap

    st.subheader("Correlation Matrix")

    if selected_currency == "Local Currency":
        st.warning(
            "Select a common currency for a consistent "
            "international correlation analysis."
        )

    correlation = calculate_correlation(prices)

    correlation = correlation.rename(
        index=ticker_to_name,
        columns=ticker_to_name
    )

    fig_correlation = px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        aspect="equal",
        title="Weekly Return Correlation Matrix"
    )

    fig_correlation.update_layout(
        height=max(450, len(correlation) * 40 + 180)
    )

    st.plotly_chart(fig_correlation)

    st.caption(
        "Correlation is based on historical weekly returns "
        "and may change over time."
    )

# Fundamental Analysis

st.divider()
st.header("Fundamental Analysis")

st.caption(
    "Latest available financial data from Yahoo Finance."
)

if st.checkbox("Show Fundamental Analysis"):

    with st.spinner("Loading fundamental data..."):

        fundamental_data, failed_companies = (
            calculate_fundamentals(
                selected_companies,
                stocks
            )
        )

    if failed_companies:

        st.warning(
            "Data unavailable for: "
            + ", ".join(failed_companies)
        )

    if fundamental_data.empty:

        st.warning("No fundamental data available.")

    else:

        st.subheader("Fundamental Comparison")

        st.dataframe(
            fundamental_data.style.format({
                "Market Cap": "{:,.0f}",
                "Enterprise Value": "{:,.0f}",
                "P/E Ratio": "{:.2f}",
                "Forward P/E": "{:.2f}",
                "P/B Ratio": "{:.2f}",
                "EV/EBITDA": "{:.2f}",
                "ROE": "{:.2%}",
                "ROA": "{:.2%}",
                "Operating Margin": "{:.2%}",
                "Revenue Growth": "{:.2%}",
                "Earnings Growth": "{:.2%}",
                "Debt-to-Equity (%)": "{:.2f}%",
                "Free Cash Flow": "{:,.0f}",
                "Dividend Yield (%)": "{:.2f}%",
                "Payout Ratio": "{:.2%}"
            }, na_rep="N/A")
        )

        st.caption(
            "Monetary fundamentals are reported in "
            "their original currencies."
        )

        # Fundamental Comparison Chart

        st.subheader("Fundamental Metrics Comparison")

        available_metrics = [
            "P/E Ratio",
            "Forward P/E",
            "P/B Ratio",
            "EV/EBITDA",
            "ROE",
            "ROA",
            "Operating Margin",
            "Revenue Growth",
            "Earnings Growth",
            "Debt-to-Equity (%)",
            "Dividend Yield (%)",
            "Payout Ratio"
        ]

        selected_metric = st.selectbox(
            "Select Fundamental Metric",
            available_metrics
        )

        fundamental_chart = fundamental_data[
            [selected_metric, "Sector"]
        ].copy()

        fundamental_chart[selected_metric] = pd.to_numeric(
            fundamental_chart[selected_metric],
            errors="coerce"
        )

        fundamental_chart = fundamental_chart.dropna(
            subset=[selected_metric]
        )

        percentage_metrics = [
            "ROE",
            "ROA",
            "Operating Margin",
            "Revenue Growth",
            "Earnings Growth",
            "Payout Ratio"
        ]

        if selected_metric in percentage_metrics:
            fundamental_chart[selected_metric] *= 100

        fundamental_chart = fundamental_chart.sort_values(
            selected_metric,
            ascending=False
        ).reset_index()

        fig_fundamental = px.bar(
            fundamental_chart,
            x="Company",
            y=selected_metric,
            color="Sector",
            title=f"{selected_metric} Comparison"
        )

        fig_fundamental.update_layout(
            height=500,
            xaxis_tickangle=-45
        )

        if selected_metric in percentage_metrics:
            fig_fundamental.update_yaxes(ticksuffix="%")

        st.plotly_chart(fig_fundamental)
