"""trackIT Streamlit application entry point."""

import streamlit as st

from components.layout import load_css, render_header
from database.connection import initialize_database
from pages.auth import render_auth_page
from pages.checkin import render_checkin_page
from pages.dashboard import render_dashboard_page
from pages.profile import render_profile_page
from pages.report import render_report_page
from services.auth_service import logout_remember_session, restore_user_from_token


st.set_page_config(
    page_title="trackIT",
    page_icon="leaf",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_database()
load_css()

if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    remember_token = st.query_params.get("remember", "")
    remembered_user = restore_user_from_token(remember_token)
    if remembered_user:
        st.session_state.user = remembered_user


def logout() -> None:
    remember_token = st.query_params.get("remember", "")
    logout_remember_session(remember_token)
    if "remember" in st.query_params:
        del st.query_params["remember"]
    st.session_state.user = None
    st.rerun()


if st.session_state.user is None:
    render_auth_page()
else:
    user = st.session_state.user
    with st.sidebar:
        st.markdown("<div class='sidebar-brand'>trackIT</div>", unsafe_allow_html=True)
        st.caption("Digital carbon tracking")
        page = st.radio(
            "Navigation",
            ["Home", "Daily Check-in", "Weekly Report", "Profile"],
            label_visibility="collapsed",
        )
        st.divider()
        st.write(user["email"])
        st.button("Logout", on_click=logout, use_container_width=True)

    if page == "Home":
        render_header("Home", "Live climate news, weekly check-in progress, and your personal impact.")
        render_dashboard_page(user)
    elif page == "Daily Check-in":
        render_header("Log today's device usage", "Small daily entries create useful sustainability feedback.")
        render_checkin_page(user)
    elif page == "Weekly Report":
        render_header("Weekly progress report", "Summarize emissions, behavior, score, and recommendations.")
        render_report_page(user)
    elif page == "Profile":
        render_header("Your trackIT profile", "Account, achievements, points, and saved history.")
        render_profile_page(user)
