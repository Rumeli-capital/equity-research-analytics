
import streamlit as st

# Rumeli Capital Design System

COLORS = {
    "background": "#0B1120",
    "surface": "#151F30",
    "border": "#263449",
    "primary": "#60A5FA",
    "text": "#F1F5F9",
    "muted": "#94A3B8",
    "positive": "#34D399",
    "negative": "#F87171"
}

CHART_COLORS = [
    "#60A5FA",
    "#2DD4BF",
    "#818CF8",
    "#FBBF24",
    "#F472B6",
    "#34D399",
    "#94A3B8",
    "#FB923C"
]


def apply_theme():

    st.markdown("""
        <style>

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1600px;
        }

        h1, h2, h3 {
            font-weight: 600;
            letter-spacing: -0.5px;
        }

        [data-testid="stMetric"] {
            background-color: #151F30;
            border: 1px solid #263449;
            border-radius: 12px;
            padding: 20px;
        }

        [data-testid="stMetricValue"] {
            font-weight: 600;
        }

        [data-testid="stSidebar"] {
            border-right: 1px solid #263449;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid #263449;
            border-radius: 8px;
        }

        </style>
    """, unsafe_allow_html=True)


def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#151F30",
        plot_bgcolor="#151F30",
        font=dict(
            family="Arial",
            color="#CBD5E1",
            size=12
        ),
        colorway=CHART_COLORS,
        title_font=dict(
            size=18,
            color="#F1F5F9"
        ),
        margin=dict(
            l=40,
            r=30,
            t=60,
            b=40
        ),
        hovermode="closest",
        legend=dict(
            orientation="h",
            y=-0.2
        )
    )

    fig.update_xaxes(
        gridcolor="#263449",
        zerolinecolor="#263449"
    )

    fig.update_yaxes(
        gridcolor="#263449",
        zerolinecolor="#263449"
    )

    return fig
