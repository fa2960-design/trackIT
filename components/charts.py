"""Plotly chart builders for the analytics dashboard."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


GREEN = "#1f8f55"
MINT = "#8bd8b0"
TEAL = "#1f7a8c"
YELLOW = "#f4c95d"


def weekly_trend_chart(df: pd.DataFrame) -> go.Figure:
    fig = px.line(
        df.tail(14),
        x="entry_date",
        y="total_emissions",
        markers=True,
        labels={"entry_date": "Date", "total_emissions": "kg CO2"},
        title="Daily digital emissions trend",
    )
    fig.update_traces(line_color=GREEN, marker_color=GREEN)
    fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=55, b=10))
    return fig


def device_comparison_chart(df: pd.DataFrame) -> go.Figure:
    values = [
        df["phone_emissions"].sum(),
        df["laptop_emissions"].sum(),
        df["tablet_emissions"].sum(),
    ]
    fig = px.bar(
        x=["Phone", "Laptop/PC", "Tablet"],
        y=values,
        color=["Phone", "Laptop/PC", "Tablet"],
        color_discrete_sequence=[MINT, GREEN, TEAL],
        labels={"x": "Device", "y": "kg CO2"},
        title="Device-specific emissions",
    )
    fig.update_layout(template="plotly_white", showlegend=False, margin=dict(l=10, r=10, t=55, b=10))
    return fig


def activity_breakdown_chart(df: pd.DataFrame) -> go.Figure:
    labels = ["Device use", "Streaming", "Gaming/high performance"]
    values = [
        df[["phone_emissions", "laptop_emissions", "tablet_emissions"]].sum().sum(),
        df["streaming_emissions"].sum(),
        df["gaming_emissions"].sum(),
    ]
    fig = px.pie(
        names=labels,
        values=values,
        hole=0.52,
        color_discrete_sequence=[GREEN, TEAL, YELLOW],
        title="Emission source mix",
    )
    fig.update_layout(template="plotly_white", margin=dict(l=10, r=10, t=55, b=10))
    return fig

