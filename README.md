# Pitch Insight — Football Analytics Dashboard

> **Synthetic Data Notice:** All player names, clubs, competitions, matches, and statistics in this project are **100% synthetic** and generated deterministically using `numpy.random.seed(42)` for demonstration and portfolio purposes only. They do **not** represent real-world footballers, clubs, or historical match results.

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.9-3178C6?logo=typescript&logoColor=white)
![Apache ECharts](https://img.shields.io/badge/Apache%20ECharts-5-AA344D?logo=apacheecharts&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-v4-06B6D4?logo=tailwindcss&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-white)

---

## Project Overview

**Pitch Insight** is an interactive, multi-page football intelligence and performance analytics platform built with a **FastAPI + Pandas/NumPy** analytics backend and a **React + TypeScript + Apache ECharts** frontend.

Designed with a sleek **Black & White football-inspired UI shell** (`#050505` canvas, `#0f0f11` surface cards, crisp white borders & emblem) paired with **distinct, high-contrast data visualization colors** (`FWD` `#f43f5e`, `MID` `#38bdf8`, `DEF` `#34d399`, `GK` `#facc15`), it delivers real-time cascading filters, per-90 rate metrics, expected goals (`xG`/`xA`) efficiency, positional percentiles, OLS regression, correlation heatmaps, dynamic insight generation, and one-click CSV export.

---

## Features

| Page | Capabilities & Visualizations |
|---|---|
| **Overview** | 6 headline KPI cards (Players, Total Goals, Total Assists, Total xG, Avg Rating, Goals/Match), Top 10 Scorers & Assist Providers horizontal bar charts, Season Trend line chart (Goals, Assists, xG), and Goals by Position donut chart |
| **Player Analysis** | Searchable player directory, player profile header with position badge & composite rating, 5 per-90/efficiency KPI cards, 6-axis within-position percentile radar chart & breakdown bars, and season-by-season table |
| **Player Comparison** | Side-by-side Player A vs. Player B selectors, profile summary cards, grouped bar comparison across 10 metrics, 6-axis radar overlay, and delta (`Δ`) table |
| **Team Analysis** | Clickable 18-club league standings table (`P`, `W`, `D`, `L`, `GF`, `GA`, `GD`, `Pts`, `Poss%`, `xG+`, `xGA`, `Rat`), Goals Scored vs. Conceded bar chart, xG vs. Goals Scored scatter plot, and interactive squad roster drilldown |
| **Position Analysis** | Per-90 grouped bar averages (`GK`, `DEF`, `MID`, `FWD`), Rating distribution boxplot, position summary cards, and position-specific Top Performers leaderboards |
| **Performance Analytics** | Interactive X/Y metric scatter plot with OLS linear regression trendline (`n`, Pearson `r`, `R²`), 14×14 outfield Pearson correlation heatmap, and Z-score statistical outlier detection table |
| **Analytical Insights** | Dynamic, evidence-based insight cards across 9 analytical categories (Attacking Leaders, Creativity, Rate Efficiency, Finishing, xG Variance, Defensive Impact, Team Profile, Squad Concentration, Statistical Association) with configurable minimum-minutes eligibility slider |
| **Data Explorer** | Searchable, sortable, paginated (25 rows/page) player statistics table with one-click CSV export |

- **Cascading Sidebar Filters** — `Season → Competition → Team → Position`, plus a `Min Minutes` slider and live text search (`player / team`); every chart and table updates dynamically.
- **Custom Black & White Emblem + Favicon** — Scalable SVG crest rendered in the sidebar brand header and browser tab.

---

## Screenshots

### 1. Overview
![Overview](screenshots/01_overview.png)

### 2. Player Analysis
![Player Analysis](screenshots/02_player_analysis.png)

### 3. Player Comparison
![Player Comparison](screenshots/03_player_comparison.png)

### 4. Team Analysis
![Team Analysis](screenshots/04_team_analysis.png)

### 5. Position Analysis
![Position Analysis](screenshots/05_position_analysis.png)

### 6. Performance Analytics
![Performance Analytics](screenshots/06_performance_analytics.png)

### 7. Analytical Insights
![Analytical Insights](screenshots/07_analytical_insights.png)

### 8. Data Explorer
![Data Explorer](screenshots/08_data_explorer.png)

---

## Project Structure

```
football-analytics-platform/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point, CORS, lifespan pre-warming
│   │   ├── config.py                # Paths, required schemas, thresholds, position colors
│   │   ├── models/schemas.py        # Pydantic FilterParams model
│   │   ├── data/
│   │   │   ├── loader.py            # CSV loading, validation, preprocessing, lru_cache
│   │   │   ├── validator.py         # Schema, bounds, duplicate & position sanitization
│   │   │   └── preprocessor.py      # Per-90 rates, shooting/passing efficiency, team metrics
│   │   ├── analytics/
│   │   │   ├── filters.py           # Cascading multi-dimensional filter engine
│   │   │   ├── metrics.py           # KPI aggregation & safe division helpers
│   │   │   ├── rankings.py          # Within-position percentiles & 4-3-3 Best XI
│   │   │   ├── statistics.py        # OLS regression, correlation matrix, boxplots, outliers
│   │   │   └── insights.py          # Dynamic insight generation engine
│   │   └── api/                     # 8 FastAPI route modules (overview, players, teams, etc.)
│   ├── data_generator.py            # Deterministic synthetic data generator (seed=42)
│   └── requirements.txt             # Python dependencies
├── data/
│   ├── raw/                         # players.csv, teams.csv, matches.csv
│   └── processed/                   # Enriched CSVs & metadata.json
├── frontend/
│   ├── index.html                   # Page title, Inter font, custom SVG favicon
│   ├── package.json                 # Node dependencies & scripts
│   ├── vite.config.ts               # Vite + Tailwind v4 + /api proxy to :8000
│   └── src/
│       ├── index.css                # Black & White shell tokens + data badge/insight styles
│       ├── lib/theme.ts             # ECharts base options, position colors, formatters
│       ├── context/FilterContext.tsx# Cascading global filter state
│       ├── services/api.ts          # Typed REST API client
│       ├── components/              # Layout, Sidebar, EChart wrapper, KpiCard, Logo, States
│       └── pages/                   # 8 interactive dashboard pages
├── screenshots/                     # Rendered screenshots of all 8 pages
└── README.md                        # This file
```

---

## Dataset Schema & Metrics

Generated deterministically with `seed=42`:
- **972** player-season rows (**324** unique players) across **3** seasons (`2022/23`, `2023/24`, `2024/25`)
- **54** team-season rows (**18** unique clubs) across **2** competitions (*Apex Premier League*, *Continental Division*)
- **438** match rows

### Key Player Columns (`data/raw/players.csv`)
`player_id, player_name, team, competition, season, position, age, nationality, matches_played, starts, minutes_played, goals, assists, shots, shots_on_target, xg, xa, passes_completed, passes_attempted, key_passes, progressive_passes, progressive_passes_completed, long_passes, crosses, tackles, tackles_won, interceptions, recoveries, blocks, clearances, aerial_duels, aerial_duels_won, saves, shots_faced, clean_sheets, goals_conceded, yellow_cards, red_cards, rating`

### Derived Analytics & KPIs
- **Per-90 Rates**: `metric_p90 = (metric / minutes_played) * 90` (zero-minutes guarded to `0.0`)
- **Finishing Efficiency**: `goals_minus_xg = goals - xg`, `shot_conversion = (goals / shots) * 100`, `shooting_accuracy = (shots_on_target / shots) * 100`
- **Defensive Activity**: `defensive_actions = tackles + interceptions + blocks + clearances`
- **Team Efficiency**: `xg_diff = xg_for - xg_against`, `attack_efficiency = goals_scored / xg_for`

---

## Local Setup & Run

### Prerequisites
- Python **3.10+**
- Node.js **18+** and `npm`

### 1. Start the Backend (FastAPI on `:8000`)

```bash
cd backend
python -m venv ../.venv
source ../.venv/bin/activate        # Windows: ..\.venv\Scripts\activate
pip install -r requirements.txt
../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Verify health:
```bash
curl http://127.0.0.1:8000/api/health
```

### 2. Start the Frontend (Vite)

```bash
cd frontend
npm install
npm run dev
```

Open the local URL printed by Vite (e.g., `http://localhost:5173/` or `http://localhost:5174/`).

---

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Backend API | FastAPI + Pydantic | REST endpoints, query filtering, CSV streaming export |
| Data & Analytics | Pandas + NumPy | Validation, per-90 rates, percentiles, OLS regression, correlations, insights |
| Frontend UI | React 19 + TypeScript + Tailwind CSS v4 | Component architecture, cascading filter context, Black & White football theme |
| Visualizations | Apache ECharts | Bar, line, donut, radar, scatter, boxplot, and correlation heatmap charts |
| Build Tool | Vite 6 | Fast HMR dev server and `/api` proxy to FastAPI |

---

## License

This project is released under the [MIT License](LICENSE).

