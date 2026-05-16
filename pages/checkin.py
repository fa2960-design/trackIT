"""Daily digital check-in page."""

from datetime import date

import streamlit as st

from components.week_tracker import render_week_checkin_tracker
from database import queries
from services.carbon_engine import calculate_entry_emissions
from services.gamification_service import detect_new_badges


def render_checkin_page(user: dict) -> None:
    st.subheader("Daily digital check-in")
    st.caption("Log the three supported device categories: phone, laptop/PC, and tablet.")
    df = queries.get_entries_for_user(user["id"])

    st.markdown("### Monday to Sunday progress")
    render_week_checkin_tracker(df)

    existing = queries.get_entry_by_date(user["id"], date.today().isoformat())
    with st.form("daily_checkin_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            phone_hours = st.number_input("Phone usage hours", 0.0, 24.0, float(existing["phone_hours"]) if existing else 3.0, 0.25)
            phone_charges = st.number_input("Phone charges", 0, 10, int(existing["phone_charges"]) if existing else 1)
        with col2:
            laptop_hours = st.number_input("Laptop/PC usage hours", 0.0, 24.0, float(existing["laptop_hours"]) if existing else 4.0, 0.25)
            laptop_charges = st.number_input("Laptop/PC charges", 0, 10, int(existing["laptop_charges"]) if existing else 1)
        with col3:
            tablet_hours = st.number_input("Tablet usage hours", 0.0, 24.0, float(existing["tablet_hours"]) if existing else 1.0, 0.25)
            tablet_charges = st.number_input("Tablet charges", 0, 10, int(existing["tablet_charges"]) if existing else 0)

        st.divider()
        activity_col1, activity_col2 = st.columns(2)
        with activity_col1:
            streaming_hours = st.number_input("Streaming/video hours", 0.0, 24.0, float(existing["streaming_hours"]) if existing else 1.5, 0.25)
        with activity_col2:
            gaming_hours = st.number_input("Gaming/high-performance usage hours", 0.0, 24.0, float(existing["gaming_hours"]) if existing else 0.5, 0.25)

        notes = st.text_area("Notes", value=existing["notes"] if existing else "", placeholder="Optional: study day, streaming-heavy evening, low-power mode, etc.")
        submitted = st.form_submit_button("Save today's check-in", use_container_width=True)

    if submitted:
        entry = {
            "user_id": user["id"],
            "entry_date": date.today().isoformat(),
            "phone_hours": phone_hours,
            "laptop_hours": laptop_hours,
            "tablet_hours": tablet_hours,
            "streaming_hours": streaming_hours,
            "gaming_hours": gaming_hours,
            "phone_charges": phone_charges,
            "laptop_charges": laptop_charges,
            "tablet_charges": tablet_charges,
            "notes": notes,
        }
        entry.update(calculate_entry_emissions(entry))
        queries.upsert_daily_entry(entry)

        df = queries.get_entries_for_user(user["id"])
        existing_badges = set(queries.get_badges_for_user(user["id"])["badge_key"])
        new_badges = detect_new_badges(df, existing_badges)
        queries.add_badges(user["id"], new_badges)

        st.success(f"Saved. Today's estimated emissions: {entry['total_emissions']:.3f} kg CO2.")
        if new_badges:
            st.balloons()
            st.info("New badge unlocked: " + ", ".join(badge["name"] for badge in new_badges))
