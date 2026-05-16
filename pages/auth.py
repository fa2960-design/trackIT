"""Authentication screens."""

import streamlit as st

from services.auth_service import authenticate_user, create_remember_session, register_user


def _persist_login_if_requested(user: dict, remember_me: bool) -> None:
    if remember_me:
        token = create_remember_session(user["id"])
        st.query_params["remember"] = token


def render_auth_page() -> None:
    st.markdown(
        """
        <div class="auth-heading">
            <p class="eyebrow">Student sustainability platform</p>
            <h1>trackIT</h1>
            <p>Track your digital carbon footprint and build greener study habits.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mode = st.radio(
        "Account action",
        ["Login", "Sign up"],
        horizontal=True,
        label_visibility="collapsed",
    )

    if mode == "Login":
        st.subheader("Login")
        with st.form("login_form"):
            email = st.text_input("Student email")
            password = st.text_input("Password", type="password")
            remember_me = st.checkbox("Remember me on this browser", value=True)
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            success, message, user = authenticate_user(email, password)
            if success:
                st.session_state.user = user
                _persist_login_if_requested(user, remember_me)
                st.success(message)
                st.rerun()
            st.error(message)

    if mode == "Sign up":
        st.subheader("Create your account")
        with st.form("registration_form"):
            name = st.text_input("Full name")
            university = st.text_input("University")
            email = st.text_input("Student email", key="register_email")
            password = st.text_input("Password", type="password", key="register_password")
            remember_me = st.checkbox("Remember me on this browser", value=True, key="register_remember")
            submitted = st.form_submit_button("Create account", use_container_width=True)
        if submitted:
            success, message, user = register_user(name, email, password, university)
            if success:
                st.session_state.user = user
                _persist_login_if_requested(user, remember_me)
                st.success(message)
                st.rerun()
            st.error(message)
