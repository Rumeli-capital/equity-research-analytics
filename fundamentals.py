
import pandas as pd
import yfinance as yf
import streamlit as st


# Download Fundamental Data
@st.cache_data(ttl=3600)
def get_fundamental_data(ticker):

    info = yf.Ticker(ticker).info

    return {
        "Market Cap": info.get("marketCap"),
        "Enterprise Value": info.get("enterpriseValue"),
        "P/E Ratio": info.get("trailingPE"),
        "Forward P/E": info.get("forwardPE"),
        "P/B Ratio": info.get("priceToBook"),
        "EV/EBITDA": info.get("enterpriseToEbitda"),
        "ROE": info.get("returnOnEquity"),
        "ROA": info.get("returnOnAssets"),
        "Operating Margin": info.get("operatingMargins"),
        "Revenue Growth": info.get("revenueGrowth"),
        "Earnings Growth": info.get("earningsGrowth"),
        "Debt-to-Equity (%)": info.get("debtToEquity"),
        "Free Cash Flow": info.get("freeCashflow"),
        "Dividend Yield (%)": info.get("dividendYield"),
        "Payout Ratio": info.get("payoutRatio"),
        "Currency": info.get("currency"),
        "Financial Currency": info.get("financialCurrency")
    }


# Create Fundamental Comparison Table
def calculate_fundamentals(selected_companies, stocks):

    results = []
    failed_companies = []

    for company in selected_companies:

        ticker = stocks[company]["ticker"]

        try:
            data = get_fundamental_data(ticker)

            data["Company"] = company
            data["Sector"] = stocks[company]["sector"]

            results.append(data)

        except Exception:
            failed_companies.append(company)

    if not results:
        return pd.DataFrame(), failed_companies

    fundamentals = pd.DataFrame(results)

    fundamentals = fundamentals.set_index("Company")

    return fundamentals, failed_companies
