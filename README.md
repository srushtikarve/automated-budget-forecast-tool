<div align="center">

# 📊 Automated Budget and Forecast Tool

**A full-stack ETL pipeline and interactive dashboard for organizational budget forecasting**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Chart.js](https://img.shields.io/badge/Chart.js-4.x-FF6384?style=flat-square&logo=chartdotjs&logoColor=white)](https://www.chartjs.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)](LICENSE)

---

<img src="https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge" />

*Ingests workforce and cloud infrastructure cost data, runs forward projections using statistical methods, and presents results through an interactive browser dashboard with scenario modeling.*

</div>

---

## 🎯 Overview

This tool projects a full-year organizational budget using a **three-month average methodology** based on Q1 actuals (January–March). It covers:

- **30 employees** (17 FTEs, 13 contractors) across 8 U.S. states and India
- **20 projects** classified as Capital Expense or Operating Expense
- **45 cloud accounts** with growth modeling and budget cap enforcement

| Metric | Value |
|--------|-------|
| Projected Full-Year Budget | ~$7.1M |
| Resource Costs | ~$5.1M |
| Cloud Hosting | ~$2.1M (capped) |
| Forecast Horizon | Apr–Dec 2026 |

---

## 🏗️ Architecture

```
┌─────────────────┐         ┌─────────────┐         ┌──────────────────┐
│  Excel Source   │────────▶│   etl.py    │────────▶│  processed/*.json │
│  (4 sheets)     │  Extract │  Transform  │  Load   │  (5 JSON files)  │
└─────────────────┘         └─────────────┘         └────────┬─────────┘
                                                              │
                                                              ▼
┌─────────────────┐         ┌─────────────┐         ┌──────────────────┐
│    Browser      │◀────────│   app.py    │◀────────│   Flask REST API  │
│  (Dashboard)    │  HTTP    │  (Flask)    │  Reads   │   /api/all       │
└─────────────────┘         └─────────────┘         └──────────────────┘
```

---

## 📁 Project Structure

```
automated-budget-forecast-tool/
├── data/
│   └── sample_data.xlsx            # Source workbook (4 sheets)
├── processed/                      # ETL output — JSON served by Flask
│   ├── roster.json                 # 30 employees
│   ├── projects.json               # 20 projects
│   ├── resource_allocations.json   # 103 employee-project rows
│   ├── aws_accounts.json           # 45 cloud accounts
│   └── summary.json                # Metadata & breakdowns
├── static/
│   └── index.html                  # Frontend dashboard (single-page app)
├── .vscode/
│   └── launch.json                 # F5 launches Flask + opens browser
├── app.py                          # Flask web server & REST API
├── etl.py                          # ETL pipeline (Excel → JSON)
├── requirements.txt                # Python dependencies (pinned)
├── LICENSE                         # MIT
├── CONTRIBUTING.md                 # Contribution guidelines
└── README.md
```

---

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/srushtikarve/automated-budget-forecast-tool.git
cd automated-budget-forecast-tool

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the ETL pipeline (Excel → JSON)
python etl.py

# 4. Start the Flask server
python app.py

# 5. Open in browser
# → http://localhost:5000
```

**VS Code users:** Just press **F5** — the included `launch.json` starts Flask and opens the browser automatically.

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serves the dashboard UI |
| `GET` | `/api/summary` | Dataset metadata (counts, breakdowns) |
| `GET` | `/api/roster` | All 30 employee records |
| `GET` | `/api/projects` | All 20 project records |
| `GET` | `/api/allocations` | 103 employee-project time allocations |
| `GET` | `/api/aws` | 45 cloud account cost records |
| `GET` | `/api/all` | All datasets in a single response |

---

## 📈 Forecasting Methodology

### Resource Costs (Labor)

| Component | Method |
|-----------|--------|
| Base hours | 3-month average (Jan–Mar) |
| Variance | ±10 hours/month random |
| Seasonality | Jun 90%, Jul 85%, Aug 90%, Nov 90%, Dec 80% |
| PTO distribution | FTE: 160 hrs/yr, Contractor: 120 hrs/yr, weighted by seasonal demand |
| Project wind-down | 8-month projects end after Aug; freed hours redistribute at +20% |
| Cost formula | `hours × hourly_rate` per employee per project per month |

### Cloud Infrastructure Costs

| Component | Method |
|-----------|--------|
| Standard accounts (42) | 3-month average ± $300 variance × seasonality |
| Growth accounts (3) | 5% compound month-over-month × seasonality |
| Budget cap | $2.1M annual maximum — proportional scale-down if exceeded |
| Seasonality | Summer 93–95%, December 90% |

---

## 🖥️ Dashboard Features

- **Overview** — Executive summary with total budget, CapEx/OpEx split, monthly charts
- **Resource Forecast** — Project-level breakdown, stacked bars, cost tables
- **Cloud Hosting** — Monthly spend vs. budget cap, growth account trajectories
- **Detail Tables** — Full 12-month data with CSV export
- **Scenario Builder** — Drag-and-drop what-if modeling (add projects, adjust rates, end projects early)
- **One Pager** — Customizable PDF-ready executive presentation

---

## 🛠️ Technologies

| Layer | Technology | Purpose |
|-------|-----------|---------|
| ETL | Python, pandas, openpyxl | Extract from Excel, transform, load to JSON |
| Backend | Flask | REST API, static file serving |
| Frontend | Vanilla JavaScript | DOM manipulation, data transformation |
| Charts | Chart.js 4.x | Bar, doughnut, line charts |
| Styling | CSS3 (no framework) | Responsive grid layout |

---

## 📊 Data Model

The source Excel workbook contains 4 sheets:

| Sheet | Records | Key Fields |
|-------|---------|------------|
| Roster | 30 | employee_id, name, type, hourly_rate, location |
| Project List | 20 | project_number, name, classification, business_unit, duration |
| Employee Time Allocation | 103 | employee_id, project_number, monthly_hours (Jan–Dec) |
| Cloud Model | 45 | account_number, employee_id, monthly_costs (Jan–Dec) |

---

## 📝 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Built as a data science portfolio project demonstrating ETL pipelines, REST APIs, and interactive data visualization.**

</div>
