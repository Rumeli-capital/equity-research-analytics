import pandas as pd
import streamlit as st
import plotly.express as px
from theme import style_chart

def show_performance_analysis(
    prices,
    ticker_to_name,
    selected_benchmark,
    selected_currency
):
    st.caption(f"Selected currency: {selected_currency}")
    st.subheader("Historical Stock Prices")
    st.dataframe(prices)
    #Create diagram
    normalized_prices = prices.apply(lambda col: col / col.dropna().iloc[0] * 100)

    st.subheader("Relative Stock Performance")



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

    st.plotly_chart(
        fig_ranking,
        key="performance_ranking_chart"
    )
