"""Rule-based sustainability recommendations.

The class shape mirrors how a future OpenAI-backed recommender could be
introduced without changing the Streamlit pages.
"""

from typing import List

import pandas as pd


class RuleBasedRecommendationEngine:
    """Analyze behavior and return human-friendly sustainability feedback."""

    def generate(self, df: pd.DataFrame) -> List[str]:
        if df.empty:
            return [
                "Start with a daily check-in to unlock personalized digital sustainability insights."
            ]

        recent = df.sort_values("entry_date").tail(7)
        device_totals = {
            "mobile phone": recent["phone_emissions"].sum(),
            "laptop/PC": recent["laptop_emissions"].sum(),
            "tablet": recent["tablet_emissions"].sum(),
        }
        top_device = max(device_totals, key=device_totals.get)
        recommendations = [
            f"Your {top_device} usage contributes most to your recent digital emissions."
        ]

        if recent["streaming_hours"].mean() >= 2:
            recommendations.append(
                "Reducing prolonged streaming sessions may lower your weekly emissions."
            )
        if recent["gaming_hours"].mean() >= 1:
            recommendations.append(
                "Try batching high-performance gaming or creative workloads into shorter sessions."
            )
        if recent["laptop_hours"].mean() >= 5:
            recommendations.append(
                "Your laptop/PC time is high this week. Lower screen brightness and use energy saver mode during study blocks."
            )
        if recent["phone_charges"].mean() >= 2:
            recommendations.append(
                "Frequent phone charging suggests heavy use. Disable background refresh for non-essential apps."
            )
        if recent["total_emissions"].tail(1).iloc[0] < recent["total_emissions"].mean():
            recommendations.append(
                "Nice progress: your latest entry is below your recent daily average."
            )

        return recommendations[:5]

