"""Eco points, scores, streaks, badges, and weekly grading."""

from datetime import date, timedelta
from typing import Dict, List

import pandas as pd

from config.settings import (
    ACHIEVEMENTS,
    DAILY_CHECKIN_POINTS,
    LOW_CARBON_DAY_THRESHOLD_KG,
    TARGET_DAILY_EMISSIONS_KG,
    WEEKLY_GRADE_THRESHOLDS,
)


def calculate_streak(df: pd.DataFrame, today: date = None) -> int:
    if df.empty:
        return 0

    today = today or date.today()
    entry_dates = {value.date() for value in pd.to_datetime(df["entry_date"])}
    cursor = today
    streak = 0

    while cursor in entry_dates:
        streak += 1
        cursor -= timedelta(days=1)

    return streak


def calculate_eco_points(df: pd.DataFrame) -> int:
    return int(len(df) * DAILY_CHECKIN_POINTS) if not df.empty else 0


def calculate_sustainability_score(df: pd.DataFrame, window_days: int = 7) -> int:
    if df.empty:
        return 0

    recent = df.sort_values("entry_date").tail(window_days)
    average_daily = float(recent["total_emissions"].mean())
    score = 100 - (average_daily / TARGET_DAILY_EMISSIONS_KG) * 55
    consistency_bonus = min(len(recent), window_days) * 2
    return max(0, min(100, round(score + consistency_bonus)))


def detect_new_badges(df: pd.DataFrame, existing_badge_keys: set[str]) -> List[Dict]:
    if df.empty:
        return []

    latest = df.sort_values("entry_date").tail(1).iloc[0]
    streak = calculate_streak(df)
    candidates = []

    if "first_checkin" not in existing_badge_keys:
        candidates.append("first_checkin")
    if streak >= 3 and "three_day_streak" not in existing_badge_keys:
        candidates.append("three_day_streak")
    if streak >= 7 and "eco_warrior" not in existing_badge_keys:
        candidates.append("eco_warrior")
    if (
        latest["total_emissions"] <= LOW_CARBON_DAY_THRESHOLD_KG
        and "low_carbon_day" not in existing_badge_keys
    ):
        candidates.append("low_carbon_day")
    if (
        latest["phone_hours"] <= 4
        and latest["laptop_hours"] <= 4
        and latest["tablet_hours"] <= 4
        and "balanced_usage" not in existing_badge_keys
    ):
        candidates.append("balanced_usage")

    return [
        {"key": key, "name": ACHIEVEMENTS[key]["name"]}
        for key in candidates
    ]


def weekly_grade(score: int) -> Dict[str, str]:
    for minimum, grade, label in WEEKLY_GRADE_THRESHOLDS:
        if score >= minimum:
            return {"grade": grade, "label": label}
    return {"grade": "E", "label": "High-impact week"}

