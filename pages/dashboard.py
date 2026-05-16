"""Analytics dashboard page."""

import streamlit as st

from components.charts import (
    activity_breakdown_chart,
    device_comparison_chart,
    weekly_trend_chart,
)
from components.layout import insight_card, metric_card, news_card, weather_card
from components.week_tracker import render_week_checkin_tracker
from config.settings import LOW_CARBON_DAY_THRESHOLD_KG, TARGET_DAILY_EMISSIONS_KG
from database import queries
from services.analytics_service import overview_metrics
from services.news_service import get_live_climate_news, news_last_updated_label
from services.recommendation_engine import RuleBasedRecommendationEngine
from services.weather_service import get_current_weather


def render_dashboard_page(user: dict) -> None:
    df = queries.get_entries_for_user(user["id"])
    metrics = overview_metrics(df)

    st.subheader(f"Welcome back, {user['name'].split()[0]}")
    st.caption("Your personal digital sustainability command center.")

    st.markdown("### Your location and weather")
    saved_location = queries.get_user_location(user["id"])
    form_col, weather_col = st.columns((1, 1.25))
    with form_col:
        with st.form("location_form"):
            country = st.text_input(
                "Country",
                value=saved_location["country"] if saved_location else "",
                placeholder="Ghana",
            )
            city = st.text_input(
                "City",
                value=saved_location["city"] if saved_location else "",
                placeholder="Accra",
            )
            location_submitted = st.form_submit_button("Save location", use_container_width=True)
        if location_submitted:
            if country.strip() and city.strip():
                queries.upsert_user_location(user["id"], country, city)
                st.success("Location saved.")
                st.rerun()
            else:
                st.error("Please enter both country and city.")

    with weather_col:
        if saved_location:
            weather = get_current_weather(saved_location["country"], saved_location["city"])
            weather_card(weather)
        else:
            weather_card({"ok": False, "message": "Enter your country and city to show local weather."})

    st.markdown("### Carbon and climate news")
    st.caption(f"Live feed with resilient fallback. Last checked {news_last_updated_label()}.")
    news_columns = st.columns(2)
    for index, article in enumerate(get_live_climate_news()):
        with news_columns[index % 2]:
            news_card(
                article["title"],
                article["source"],
                article["published"],
                article["summary"],
                article["link"],
            )

    st.markdown("### This week's check-in progress")
    render_week_checkin_tracker(df)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Today", f"{metrics['today_emissions']:.3f} kg", "Daily CO2 estimate")
    with col2:
        metric_card("This week", f"{metrics['week_emissions']:.3f} kg", "Last 7 days")
    with col3:
        metric_card("Eco score", f"{metrics['score']}/100", "Behavior-weighted")
    with col4:
        metric_card("Streak", f"{metrics['streak']} days", "Current check-in streak")

    if df.empty:
        st.info("No entries yet. Complete your first daily check-in to unlock charts and insights.")
        return

    latest = df.sort_values("entry_date").tail(1).iloc[0]
    if latest["total_emissions"] <= TARGET_DAILY_EMISSIONS_KG:
        saved = max(0, TARGET_DAILY_EMISSIONS_KG - latest["total_emissions"])
        badge = "Low-carbon hero" if latest["total_emissions"] <= LOW_CARBON_DAY_THRESHOLD_KG else "Solid low-impact day"
        st.markdown(
            f"""
            <div class="congrats-card">
                <small>{badge}</small>
                <strong>Great work, {user['name'].split()[0]}.</strong>
                <p>Your latest check-in is below the daily target. You kept about
                <b>{saved:.3f} kg CO2</b> under the target today. Small student habits like
                shorter streaming sessions, energy saver mode, and balanced device use add up across campus.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    chart_col1, chart_col2 = st.columns((1.4, 1))
    with chart_col1:
        st.plotly_chart(weekly_trend_chart(df), use_container_width=True)
    with chart_col2:
        st.plotly_chart(device_comparison_chart(df), use_container_width=True)

    st.plotly_chart(activity_breakdown_chart(df), use_container_width=True)

    st.subheader("AI-style sustainability insights")
    engine = RuleBasedRecommendationEngine()
    for recommendation in engine.generate(df):
        insight_card(recommendation)

    badges = queries.get_badges_for_user(user["id"])
    st.subheader("Achievements")
    if badges.empty:
        st.caption("Badges appear here as you build consistency.")
    else:
        badge_cols = st.columns(min(3, len(badges)))
        for index, badge in badges.iterrows():
            with badge_cols[index % len(badge_cols)]:
                st.markdown(
                    f"<div class='badge-card'><strong>{badge['badge_name']}</strong><span>{badge['awarded_at'][:10]}</span></div>",
                    unsafe_allow_html=True,
                )
