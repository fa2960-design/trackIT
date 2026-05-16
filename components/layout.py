"""Shared Streamlit layout helpers."""

from pathlib import Path

import streamlit as st

from config.settings import APP_NAME, APP_TAGLINE, STYLE_PATH


def load_css(path: Path = STYLE_PATH) -> None:
    if path.exists():
        st.markdown(f"<style>{path.read_text()}</style>", unsafe_allow_html=True)


def render_header(title: str, subtitle: str = "") -> None:
    st.markdown(
        f"""
        <div class="app-hero">
            <div>
                <p class="eyebrow">{APP_NAME}</p>
                <h1>{title}</h1>
                <p>{subtitle or APP_TAGLINE}</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, help_text: str = "") -> None:
    st.markdown(
        f"""
        <div class="metric-card">
            <span>{label}</span>
            <strong>{value}</strong>
            <small>{help_text}</small>
        </div>
        """,
        unsafe_allow_html=True,
    )


def insight_card(message: str) -> None:
    st.markdown(f"<div class='insight-card'>{message}</div>", unsafe_allow_html=True)


def news_card(title: str, source: str, published: str, summary: str, link: str) -> None:
    st.markdown(
        f"""
        <a class="news-card" href="{link}" target="_blank">
            <small>{source} - {published}</small>
            <strong>{title}</strong>
            <span>{summary}</span>
        </a>
        """,
        unsafe_allow_html=True,
    )


def weather_card(weather: dict) -> None:
    if not weather.get("ok"):
        st.markdown(
            f"<div class='weather-card empty'>{weather.get('message', 'Weather unavailable.')}</div>",
            unsafe_allow_html=True,
        )
        return

    st.markdown(
        f"""
        <div class="weather-card">
            <small>Current weather in {weather['location']}</small>
            <strong>{weather['temperature']}°C · {weather['condition']}</strong>
            <div class="weather-grid">
                <span>Feels like <b>{weather['feels_like']}°C</b></span>
                <span>Humidity <b>{weather['humidity']}%</b></span>
                <span>Wind <b>{weather['wind_speed']} km/h</b></span>
                <span>Rain <b>{weather['precipitation']} mm</b></span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
