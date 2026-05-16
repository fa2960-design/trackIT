"""Profile and account overview page."""

import streamlit as st

from components.layout import metric_card
from database import queries
from services.analytics_service import overview_metrics


def render_profile_page(user: dict) -> None:
    df = queries.get_entries_for_user(user["id"])
    metrics = overview_metrics(df)

    st.subheader("Student profile")
    profile_col, stats_col = st.columns((1, 1.2))

    with profile_col:
        st.markdown(
            f"""
            <div class="profile-card">
                <h3>{user['name']}</h3>
                <p>{user['email']}</p>
                <p>{user.get('university') or 'University not set'}</p>
                <small>Joined {user['created_at'][:10]}</small>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with stats_col:
        col1, col2 = st.columns(2)
        with col1:
            metric_card("Eco points", str(metrics["eco_points"]), "10 per check-in")
        with col2:
            metric_card("Cumulative", f"{metrics['cumulative_emissions']:.3f} kg", "All-time CO2")

    st.subheader("Raw entry history")
    if df.empty:
        st.caption("Your saved check-ins will appear here.")
    else:
        st.dataframe(
            df[
                [
                    "entry_date",
                    "phone_hours",
                    "laptop_hours",
                    "tablet_hours",
                    "streaming_hours",
                    "gaming_hours",
                    "total_emissions",
                ]
            ].sort_values("entry_date", ascending=False),
            use_container_width=True,
            hide_index=True,
        )

