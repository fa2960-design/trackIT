"""Weekly report page."""

import streamlit as st

from components.layout import insight_card, metric_card
from database import queries
from services.analytics_service import weekly_report
from services.recommendation_engine import RuleBasedRecommendationEngine


def render_report_page(user: dict) -> None:
    df = queries.get_entries_for_user(user["id"])
    report = weekly_report(df)

    st.subheader("Weekly sustainability report")
    st.caption("A concise summary of your recent digital carbon behavior.")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Total emissions", f"{report['total_emissions']:.3f} kg", "Recent week")
    with col2:
        metric_card("Top device", report["highest_device"], "Largest contributor")
    with col3:
        metric_card("Score", f"{report['score']}/100", "Weekly performance")
    with col4:
        grade = report["grade"]
        metric_card("Grade", grade["grade"], grade["label"])

    st.markdown("### Behavior insights")
    if df.empty:
        st.info("Log a daily check-in to generate a weekly report.")
        return

    engine = RuleBasedRecommendationEngine()
    for recommendation in engine.generate(df):
        insight_card(recommendation)

    st.markdown("### Export-ready summary")
    summary = (
        f"This week you logged {report['entries_logged']} entries and generated "
        f"an estimated {report['total_emissions']:.3f} kg CO2 from digital device use. "
        f"Your highest-emission device was {report['highest_device']}, and your current "
        f"sustainability score is {report['score']}/100 with a weekly grade of "
        f"{grade['grade']} ({grade['label']})."
    )
    st.text_area("Weekly summary", value=summary, height=130)

