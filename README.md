# trackIT

trackIT is a production-style MVP web app for university students who want to understand and reduce the carbon impact of everyday digital device usage.

The MVP focuses only on:

- Mobile phones
- Laptops/PCs
- Tablets

It includes authentication, daily check-ins, SQLite storage, carbon estimation, rule-based AI-style recommendations, gamification, analytics dashboards, and weekly reports.

## Tech Stack

- Frontend: Streamlit
- Backend: Python
- Data processing: Pandas
- Visualization: Plotly
- Storage: SQLite

## Project Structure

```text
trackIT/
├── app.py
├── requirements.txt
├── README.md
├── assets/
├── components/
├── config/
├── data/
├── database/
├── pages/
├── services/
├── styles/
└── utils/
```

## Setup

```bash
cd trackIT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python database/seed_data.py
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Demo Account

After running the seed script:

- Email: `demo@student.edu`
- Password: `trackit123`

## Carbon Estimation Coefficients

- Phone: `0.005 kg CO2/hour`
- Tablet: `0.008 kg CO2/hour`
- Laptop/PC: `0.02 kg CO2/hour`
- Streaming/video: `+0.01 kg CO2/hour`
- Gaming/high-performance usage: `+0.03 kg CO2/hour`

Charging frequency is stored as behavioral context for insights and future model upgrades.

## MVP Features

- Registration and login with password hashing
- Optional remembered login sessions backed by hashed SQLite tokens
- Session-managed authenticated Streamlit app
- Daily usage and charging check-ins
- Device-specific and activity-specific carbon estimates
- Eco points, sustainability score, streaks, badges, and weekly grades
- Plotly analytics for trends, device comparison, and activity breakdown
- Weekly report with export-ready summary text
- Rule-based recommendation engine structured for future OpenAI integration
- Student-entered country/city location with current weather conditions

## Future Scalability

The app is organized around service modules so future integrations can be added without rewriting the UI:

- Replace or extend `services/recommendation_engine.py` with OpenAI-powered insights
- Add cloud database adapters behind `database/queries.py`
- Build leaderboard services from the gamification module
- Add API integrations and smart device sync using new service modules
- Reuse the carbon engine in a mobile app backend

## Weather Data

The MVP uses Open-Meteo's no-key geocoding and forecast APIs to convert a student's country/city into coordinates and display current weather on the Home page.
