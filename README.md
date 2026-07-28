# Automated Budget and Forecast Tool

A full-stack budget planning and forecasting dashboard built with Python (Flask) and vanilla JavaScript. Designed to ingest workforce and cloud infrastructure cost data, run forward projections, and present results through an interactive browser dashboard.

## What This Project Demonstrates

- **ETL pipeline** — reads raw Excel data, transforms it into structured JSON, and loads it to a local data store
- **REST API** — Flask server exposes data through clean HTTP endpoints
- **Frontend dashboard** — interactive charts, tables, and scenario modeling built with Chart.js
- **Forecasting logic** — 3-month average methodology with seasonality adjustments, PTO distribution, and budget cap enforcement

## Project Structure

```
automated-budget-forecast-tool/
├── data/
│   └── sample_data.xlsx          # Source data (Excel workbook with 4 sheets)
├── processed/                    # ETL output (JSON files served by Flask)
│   ├── roster.json
│   ├── projects.json
│   ├── resource_allocations.json
│   ├── aws_accounts.json
│   └── summary.json
├── static/
│   └── index.html                # Frontend dashboard
├── etl.py                        # Extract-Transform-Load pipeline
├── app.py                        # Flask web server
└── README.md
```

## Setup and Running

**1. Install dependencies**
```bash
pip install flask pandas openpyxl
```

**2. Run the ETL pipeline** (converts Excel → JSON)
```bash
python etl.py
```

**3. Start the Flask server**
```bash
python app.py
```

**4. Open the dashboard**

Navigate to `http://localhost:5000` in your browser.

## Data Model

The source Excel workbook contains 4 sheets:

| Sheet | Description | Rows |
|---|---|---|
| Roster | 30 employees with hourly rates, types, and org hierarchy | 30 |
| Project List | 20 projects with classifications (CapEx/OpEx) and business units | 20 |
| Employee Time Allocation | Hours per employee per project per month (Jan–Dec) | 103 |
| AWS Model | Cloud account monthly costs tied to employee owners | 45 |

## API Endpoints

| Endpoint | Description |
|---|---|
| `GET /` | Serves the dashboard HTML |
| `GET /api/summary` | Dataset counts and breakdowns |
| `GET /api/roster` | All employee records |
| `GET /api/projects` | All project records |
| `GET /api/allocations` | Employee-project time allocations |
| `GET /api/aws` | AWS account cost data |
| `GET /api/all` | All datasets in one response |

## Forecasting Methodology

### Resource Costs (Apr–Dec forecast)
- Base: 3-month average hours (Jan–Mar actuals) ± random variance
- Seasonality: reduced hours in summer (Jul: 85%, Jun/Aug: 90%) and year-end (Nov: 90%, Dec: 80%)
- PTO: FTEs allocated 160 hrs/year, Contractors 120 hrs/year, weighted by seasonal demand
- Project wind-down: projects with `month_long = 8` end after August; freed hours redistribute to active projects

### AWS Costs (Apr–Dec forecast)
- Standard accounts (42): 3-month average ± $300 variance × AWS seasonality
- Growth accounts (3): compound 5% month-over-month growth × AWS seasonality
- Budget cap: $2.1M annual maximum; if projections exceed cap, all forecast values scale down proportionally

## Technologies

- **Python 3** — ETL pipeline and web server
- **pandas** — Excel parsing and data transformation
- **Flask** — REST API and static file serving
- **Chart.js** — Bar, doughnut, and line charts
- **Vanilla JavaScript** — No frontend framework; direct DOM manipulation
