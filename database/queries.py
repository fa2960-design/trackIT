"""Database read and write helpers."""

from datetime import datetime
from typing import Dict, Iterable, Optional

import pandas as pd

from database.connection import get_connection


def create_user(name: str, email: str, password_hash: str, university: str = "") -> int:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO users (name, email, password_hash, university)
            VALUES (?, ?, ?, ?)
            """,
            (name.strip(), email.strip().lower(), password_hash, university.strip()),
        )
        return int(cursor.lastrowid)


def get_user_by_email(email: str) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
        return dict(row) if row else None


def get_user_by_id(user_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_last_login(user_id: int) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE users SET last_login_at = ? WHERE id = ?",
            (datetime.utcnow().isoformat(timespec="seconds"), user_id),
        )


def upsert_daily_entry(entry: Dict) -> None:
    """Insert or replace a user's daily check-in for a date."""
    columns = [
        "user_id",
        "entry_date",
        "phone_hours",
        "laptop_hours",
        "tablet_hours",
        "streaming_hours",
        "gaming_hours",
        "phone_charges",
        "laptop_charges",
        "tablet_charges",
        "phone_emissions",
        "laptop_emissions",
        "tablet_emissions",
        "streaming_emissions",
        "gaming_emissions",
        "total_emissions",
        "notes",
    ]
    values = [entry.get(column) for column in columns]
    updates = ", ".join(
        f"{column} = excluded.{column}" for column in columns[2:]
    )
    placeholders = ", ".join("?" for _ in columns)

    with get_connection() as conn:
        conn.execute(
            f"""
            INSERT INTO daily_entries ({", ".join(columns)})
            VALUES ({placeholders})
            ON CONFLICT(user_id, entry_date) DO UPDATE SET
                {updates},
                updated_at = CURRENT_TIMESTAMP
            """,
            values,
        )


def get_entries_for_user(user_id: int) -> pd.DataFrame:
    with get_connection() as conn:
        df = pd.read_sql_query(
            """
            SELECT *
            FROM daily_entries
            WHERE user_id = ?
            ORDER BY entry_date ASC
            """,
            conn,
            params=(user_id,),
        )
    if not df.empty:
        df["entry_date"] = pd.to_datetime(df["entry_date"])
    return df


def get_entries_between(user_id: int, start_date: str, end_date: str) -> pd.DataFrame:
    with get_connection() as conn:
        df = pd.read_sql_query(
            """
            SELECT *
            FROM daily_entries
            WHERE user_id = ?
              AND entry_date BETWEEN ? AND ?
            ORDER BY entry_date ASC
            """,
            conn,
            params=(user_id, start_date, end_date),
        )
    if not df.empty:
        df["entry_date"] = pd.to_datetime(df["entry_date"])
    return df


def get_entry_by_date(user_id: int, entry_date: str) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM daily_entries
            WHERE user_id = ? AND entry_date = ?
            """,
            (user_id, entry_date),
        ).fetchone()
        return dict(row) if row else None


def add_badges(user_id: int, badges: Iterable[Dict]) -> None:
    with get_connection() as conn:
        conn.executemany(
            """
            INSERT OR IGNORE INTO user_badges (user_id, badge_key, badge_name)
            VALUES (?, ?, ?)
            """,
            [(user_id, badge["key"], badge["name"]) for badge in badges],
        )


def get_badges_for_user(user_id: int) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(
            """
            SELECT badge_key, badge_name, awarded_at
            FROM user_badges
            WHERE user_id = ?
            ORDER BY awarded_at ASC
            """,
            conn,
            params=(user_id,),
        )


def upsert_user_location(user_id: int, country: str, city: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO user_locations (user_id, country, city)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                country = excluded.country,
                city = excluded.city,
                updated_at = CURRENT_TIMESTAMP
            """,
            (user_id, country.strip(), city.strip()),
        )


def get_user_location(user_id: int) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT country, city, updated_at
            FROM user_locations
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()
        return dict(row) if row else None


def create_user_session(user_id: int, token_hash: str, expires_at: str) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO user_sessions (user_id, token_hash, expires_at)
            VALUES (?, ?, ?)
            """,
            (user_id, token_hash, expires_at),
        )


def get_user_by_session_token(token_hash: str) -> Optional[Dict]:
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT users.*
            FROM user_sessions
            JOIN users ON users.id = user_sessions.user_id
            WHERE user_sessions.token_hash = ?
              AND user_sessions.expires_at > CURRENT_TIMESTAMP
            """,
            (token_hash,),
        ).fetchone()
        return dict(row) if row else None


def delete_user_session(token_hash: str) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM user_sessions WHERE token_hash = ?", (token_hash,))


def delete_expired_sessions() -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM user_sessions WHERE expires_at <= CURRENT_TIMESTAMP")
