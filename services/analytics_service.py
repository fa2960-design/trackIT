"""Pandas summaries used by dashboards and reports."""

from datetime import date, timedelta
from typing import Dict

import pandas as pd

from services.carbon_engine import calculate_device_totals
from services.gamification_service import (
    calculate_eco_points,
    calculate_streak,
    calculate_sustainability_score,
    weekly_grade,
)


def overview_metrics(df: pd.DataFrame) -> Dict:
    if df.empty:
        return {
            "today_emissions": 0.0,
            "week_emissions": 0.0,
            "month_emissions": 0.0,
            "cumulative_emissions": 0.0,
            "eco_points": 0,
            "score": 0,
            "streak": 0,
        }

    today = date.today()
    week_start = today - timedelta(days=6)
    month_start = today.replace(day=1)
    entry_dates = pd.to_datetime(df["entry_date"]).dt.date

    today_total = df.loc[entry_dates == today, "total_emissions"].sum()
    week_total = df.loc[entry_dates >= week_start, "total_emissions"].sum()
    month_total = df.loc[entry_dates >= month_start, "total_emissions"].sum()

    return {
        "today_emissions": float(today_total),
        "week_emissions": float(week_total),
        "month_emissions": float(month_total),
        "cumulative_emissions": float(df["total_emissions"].sum()),
        "eco_points": calculate_eco_points(df),
        "score": calculate_sustainability_score(df),
        "streak": calculate_streak(df),
    }


def weekly_report(df: pd.DataFrame) -> Dict:
    today = date.today()
    week_start = today - timedelta(days=6)
    if df.empty:
        return {
            "total_emissions": 0.0,
            "highest_device": "No entries yet",
            "score": 0,
            "grade": {"grade": "N/A", "label": "No data"},
            "entries_logged": 0,
        }

    entry_dates = pd.to_datetime(df["entry_date"]).dt.date
    week_df = df.loc[entry_dates >= week_start].copy()
    if week_df.empty:
        week_df = df.sort_values("entry_date").tail(7).copy()

    device_totals = calculate_device_totals(week_df)
    highest_device = max(device_totals, key=device_totals.get)
    score = calculate_sustainability_score(week_df)

    return {
        "total_emissions": float(week_df["total_emissions"].sum()),
        "highest_device": highest_device.title(),
        "score": score,
        "grade": weekly_grade(score),
        "entries_logged": int(len(week_df)),
    }

