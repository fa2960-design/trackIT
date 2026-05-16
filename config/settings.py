"""Central configuration values for the trackIT MVP."""

from pathlib import Path


APP_NAME = "trackIT"
APP_TAGLINE = "AI-powered digital carbon tracking for students"

ROOT_DIR = Path(__file__).resolve().parents[1]
DATABASE_PATH = ROOT_DIR / "database" / "trackit.db"
STYLE_PATH = ROOT_DIR / "styles" / "theme.css"
SAMPLE_DATA_PATH = ROOT_DIR / "data" / "sample_entries.csv"

DEVICE_LABELS = {
    "phone": "Mobile phone",
    "laptop": "Laptop/PC",
    "tablet": "Tablet",
}

CARBON_COEFFICIENTS = {
    "phone_hour": 0.005,
    "tablet_hour": 0.008,
    "laptop_hour": 0.02,
    "streaming_hour": 0.01,
    "gaming_hour": 0.03,
}

DAILY_CHECKIN_POINTS = 10
LOW_CARBON_DAY_THRESHOLD_KG = 0.12
TARGET_DAILY_EMISSIONS_KG = 0.18

NEWS_FEEDS = [
    {
        "name": "Google News",
        "url": "https://news.google.com/rss/search?q=carbon+emissions+climate+change&hl=en-US&gl=US&ceid=US:en",
    },
    {
        "name": "NASA",
        "url": "https://www.nasa.gov/feed/",
    },
    {
        "name": "Carbon Brief",
        "url": "https://cb.2x2.graphics/feed/rss",
    },
]

CLIMATE_NEWS_KEYWORDS = [
    "carbon",
    "emission",
    "climate",
    "warming",
    "greenhouse",
    "fossil",
    "temperature",
    "planet",
    "sustainability",
]

ACHIEVEMENTS = {
    "first_checkin": {
        "name": "First Check-in",
        "description": "Logged your first digital footprint entry.",
    },
    "three_day_streak": {
        "name": "Consistency Starter",
        "description": "Completed a 3-day tracking streak.",
    },
    "eco_warrior": {
        "name": "Eco Warrior",
        "description": "Completed a 7-day tracking streak.",
    },
    "low_carbon_day": {
        "name": "Low Carbon Day",
        "description": "Kept one day under the low-carbon target.",
    },
    "balanced_usage": {
        "name": "Balanced User",
        "description": "Kept every device under 4 hours in one check-in.",
    },
}

WEEKLY_GRADE_THRESHOLDS = [
    (90, "A", "Outstanding"),
    (75, "B", "Strong"),
    (60, "C", "Steady"),
    (45, "D", "Needs attention"),
    (0, "E", "High-impact week"),
]
