import pandas as pd
import streamlit as st
import plotly.express as px
from theme import style_chart
from stocks import stocks
from fundamentals import calculate_fundamentals


def show_fundamental_analysis(selected_companies):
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