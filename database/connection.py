"""SQLite connection and schema management."""

import sqlite3
from pathlib import Path

from config.settings import DATABASE_PATH


def get_connection(db_path: Path = DATABASE_PATH) -> sqlite3.Connection:
    """Return a SQLite connection with dictionary-like rows."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    """Create the application tables if they do not already exist."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                university TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                last_login_at TEXT
            );

            CREATE TABLE IF NOT EXISTS daily_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                entry_date TEXT NOT NULL,
                phone_hours REAL NOT NULL DEFAULT 0,
                laptop_hours REAL NOT NULL DEFAULT 0,
                tablet_hours REAL NOT NULL DEFAULT 0,
                streaming_hours REAL NOT NULL DEFAULT 0,
                gaming_hours REAL NOT NULL DEFAULT 0,
                phone_charges INTEGER NOT NULL DEFAULT 0,
                laptop_charges INTEGER NOT NULL DEFAULT 0,
                tablet_charges INTEGER NOT NULL DEFAULT 0,
                phone_emissions REAL NOT NULL DEFAULT 0,
                laptop_emissions REAL NOT NULL DEFAULT 0,
                tablet_emissions REAL NOT NULL DEFAULT 0,
                streaming_emissions REAL NOT NULL DEFAULT 0,
                gaming_emissions REAL NOT NULL DEFAULT 0,
                total_emissions REAL NOT NULL DEFAULT 0,
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                UNIQUE (user_id, entry_date)
            );

            CREATE TABLE IF NOT EXISTS user_badges (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                badge_key TEXT NOT NULL,
                badge_name TEXT NOT NULL,
                awarded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                UNIQUE (user_id, badge_key)
            );

            CREATE TABLE IF NOT EXISTS user_locations (
                user_id INTEGER PRIMARY KEY,
                country TEXT NOT NULL,
                city TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                expires_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            """
        )
