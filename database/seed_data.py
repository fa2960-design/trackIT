"""Seed the local SQLite database with demo data."""

from pathlib import Path
import sys

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR))

from config.settings import SAMPLE_DATA_PATH
from database.connection import initialize_database
from database import queries
from services.carbon_engine import calculate_entry_emissions
from services.gamification_service import detect_new_badges
from utils.security import hash_password


DEMO_PASSWORD = "trackit123"


def seed() -> None:
    initialize_database()
    sample_df = pd.read_csv(SAMPLE_DATA_PATH)
    first = sample_df.iloc[0]

    user = queries.get_user_by_email(first["email"])
    if not user:
        user_id = queries.create_user(
            first["name"],
            first["email"],
            hash_password(DEMO_PASSWORD),
            first["university"],
        )
        user = queries.get_user_by_id(user_id)

    queries.upsert_user_location(user["id"], "Ghana", "Accra")

    for _, row in sample_df.iterrows():
        entry = {
            "user_id": user["id"],
            "entry_date": row["entry_date"],
            "phone_hours": float(row["phone_hours"]),
            "laptop_hours": float(row["laptop_hours"]),
            "tablet_hours": float(row["tablet_hours"]),
            "streaming_hours": float(row["streaming_hours"]),
            "gaming_hours": float(row["gaming_hours"]),
            "phone_charges": int(row["phone_charges"]),
            "laptop_charges": int(row["laptop_charges"]),
            "tablet_charges": int(row["tablet_charges"]),
            "notes": row["notes"],
        }
        entry.update(calculate_entry_emissions(entry))
        queries.upsert_daily_entry(entry)

    df = queries.get_entries_for_user(user["id"])
    existing_badges = set(queries.get_badges_for_user(user["id"])["badge_key"])
    queries.add_badges(user["id"], detect_new_badges(df, existing_badges))
    print(f"Seeded demo account: {first['email']} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed()
