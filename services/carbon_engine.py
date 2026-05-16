"""Reusable digital carbon footprint calculation engine."""

from typing import Dict

from config.settings import CARBON_COEFFICIENTS


def calculate_entry_emissions(entry: Dict) -> Dict:
    """Calculate device, activity, and total emissions for one daily entry."""
    phone_emissions = entry["phone_hours"] * CARBON_COEFFICIENTS["phone_hour"]
    laptop_emissions = entry["laptop_hours"] * CARBON_COEFFICIENTS["laptop_hour"]
    tablet_emissions = entry["tablet_hours"] * CARBON_COEFFICIENTS["tablet_hour"]
    streaming_emissions = entry["streaming_hours"] * CARBON_COEFFICIENTS["streaming_hour"]
    gaming_emissions = entry["gaming_hours"] * CARBON_COEFFICIENTS["gaming_hour"]

    total_emissions = sum(
        [
            phone_emissions,
            laptop_emissions,
            tablet_emissions,
            streaming_emissions,
            gaming_emissions,
        ]
    )

    return {
        "phone_emissions": round(phone_emissions, 4),
        "laptop_emissions": round(laptop_emissions, 4),
        "tablet_emissions": round(tablet_emissions, 4),
        "streaming_emissions": round(streaming_emissions, 4),
        "gaming_emissions": round(gaming_emissions, 4),
        "total_emissions": round(total_emissions, 4),
    }


def calculate_device_totals(df) -> Dict[str, float]:
    if df.empty:
        return {"phone": 0.0, "laptop": 0.0, "tablet": 0.0}
    return {
        "phone": float(df["phone_emissions"].sum()),
        "laptop": float(df["laptop_emissions"].sum()),
        "tablet": float(df["tablet_emissions"].sum()),
    }

