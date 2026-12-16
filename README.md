
# Rumeli Capital
### Equity Research & Portfolio Intelligence

An interactive financial analytics platform for global
equity research, risk assessment, portfolio optimization
and investment strategy backtesting.

## Features

| Module | Description |
|---|---|
| Market Overview | Global equity universe, sector and geographical coverage |
| Performance Analysis | Historical returns, normalized performance and benchmark comparison |
| Risk Analytics | Volatility, Sharpe ratio, beta, drawdown and correlation analysis |
| Fundamental Analysis | Company valuation and financial metrics |
| Technical Analysis | Moving averages, RSI, MACD and Bollinger Bands |
| Portfolio Simulator | Custom asset allocation and portfolio performance |
| Portfolio Optimization | Markowitz optimization and Efficient Frontier |
| Portfolio Backtesting | Out-of-sample evaluation, rebalancing and transaction costs |

## Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- SciPy
- Yahoo Finance (yfinance)

## Architecture

The platform uses a modular architecture separating
data ingestion, financial analytics and presentation.

    equity-research-analytics/
    ├── app.py
    ├── data_loader.py
    ├── analytics.py
    ├── stocks.py
    ├── benchmarks.py
    ├── fundamentals.py
    ├── technical.py
    ├── portfolio.py
    ├── optimization.py
    ├── backtesting.py
    ├── theme.py
    ├── views/
    ├── .streamlit/
    │   └── config.toml
    ├── requirements.txt
    └── README.md

## Key Technical Features

- Modular dashboard architecture
- Cached historical market data
- Multi-currency equity comparison
- Benchmark-relative performance analysis
- Annualized portfolio risk metrics
- Mean-variance portfolio optimization
- Efficient Frontier visualization
- Out-of-sample strategy backtesting
- Centralized dashboard design system

## Installation

Clone the repository:

```bash
git clone https://github.com/Rumeli-capital/equity-research-analytics.git
cd equity-research-analytics
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run app.py
```

## Data Source

Financial market data is provided through Yahoo Finance.

Data availability, accuracy and update frequency depend
on the external data provider.

## Disclaimer

This project is intended for educational, analytical
and research purposes only. It does not constitute
investment advice.

Past performance does not guarantee future results.

---

**Rumeli Capital | Equity Research & Portfolio Intelligence**
