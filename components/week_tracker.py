"""Reusable weekly check-in tracker."""

from datetime import date, timedelta

import pandas as pd
import streamlit as st


def render_week_checkin_tracker(df: pd.DataFrame) -> None:
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    completed_dates = set()
    if not df.empty:
        completed_dates = {value.date() for value in pd.to_datetime(df["entry_date"])}

    st.markdown("<div class='week-strip'>", unsafe_allow_html=True)
    columns = st.columns(7)
    for offset, column in enumerate(columns):
        day = monday + timedelta(days=offset)
        is_done = day in completed_dates
        is_today = day == today
        state_class = "done" if is_done else "pending"
        today_class = "today" if is_today else ""
        symbol = "&check;" if is_done else "o"
        with column:
            st.markdown(
                f"""
                <div class="day-pill {state_class} {today_class}">
                    <strong>{day.strftime('%a')}</strong>
                    <span>{day.strftime('%d %b')}</span>
                    <b>{symbol}</b>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.markdown("</div>", unsafe_allow_html=True)
