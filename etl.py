"""
etl.py — Extract, Transform, Load pipeline
Reads the Excel workbook and writes structured JSON files to the processed/ folder.

ETL stands for:
  Extract   → read raw data from a source (here: Excel sheets)
  Transform → rename columns, fix types, handle nulls, reshape data
  Load      → write the clean data somewhere useful (here: JSON files)

Run this script any time your source Excel file changes:
  python etl.py
"""

import pandas as pd
import json
import os
import math

# ── Configuration ────────────────────────────────────────────────────────────
# These are the only two things you'd change if you moved files around.
INPUT_FILE = 'data/sample_data.xlsx'
OUTPUT_DIR = 'processed'

# All 12 month abbreviations in order — used in both allocation and AWS sheets.
MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


# ── Helper ───────────────────────────────────────────────────────────────────
def clean(val):
    """Return None if val is NaN (missing), otherwise return val unchanged.

    WHY: pandas represents missing Excel cells as float('nan').
    JSON doesn't understand NaN — it only has null.
    json.dumps() will error or produce invalid JSON if you pass NaN.
    So we convert NaN -> None, which json.dumps() serializes as null.
    """
    if isinstance(val, float) and math.isnan(val):
        return None
    return val


# ── Extract functions ─────────────────────────────────────────────────────────
def extract_roster(df):
    """Parse the Roster sheet into a list of employee dicts.

    Each row = one employee. We rename Excel column headers to snake_case
    (Python convention) so the rest of our code is consistent.
    """
    records = []
    for _, row in df.iterrows():
        company = str(row['Company']).strip()
        # Anonymise the employer name for the public portfolio version
        if company.lower() in ('spectrum', 'techcorp original'):
            company = 'TechCorp'
        records.append({
            'employee_id':  str(row['Employee ID']).strip(),
            'name':         str(row['Employee Name']).strip(),
            'title':        str(row['Title']).strip(),
            'type':         str(row['Type']).strip(),          # 'FTE' or 'Contractor'
            'hourly_rate':  float(row['Hourly Rate']),
            'company':      company,
            'location':     str(row['Location']).strip(),
            'supervisor_2': str(row['Supervisor 2']).strip(),
            'supervisor_3': str(row['Supervisor 3']).strip(),
            'supervisor_4': str(row['Supervisor 4']).strip(),
        })
    return records


def extract_projects(df):
    """Parse the Project List sheet into a list of project dicts.

    'Month Long' tells us how many months the project runs (8 or 12).
    Projects with 8 months end after August — important for forecasting.
    """
    records = []
    for _, row in df.iterrows():
        month_val = row['Month Long ']   # note: trailing space in Excel header
        proj_name = str(row['Project Name']).strip()
        fund_bu   = str(row['Funding Business Unit']).strip()
        # Remove brand-specific references from project/BU names
        proj_name = proj_name.replace('Spectrum News Application Features', 'News Application Features')
        proj_name = proj_name.replace('Spectrum News App Features', 'News App Features')
        proj_name = proj_name.replace('Sports Net - New App Build', 'Sports Platform - New App Build')
        fund_bu   = fund_bu.replace('Spectrum Networks', 'Networks')
        records.append({
            'project_number':            str(row['Project Number']).strip(),
            'project_name':              proj_name,
            'investment_category':       str(row['Investment Category']).strip(),
            'accounting_classification': str(row['Accounting Classification']).strip(),
            'funding_business_unit':     fund_bu,
            'asset_type':                str(row['Asset Type']).strip(),
            # If the cell is blank/NaN default to 12 months
            'month_long': int(month_val) if clean(month_val) is not None else 12,
        })
    return records


def extract_allocations(df):
    """Parse the Employee Time Allocation sheet into a list of dicts.

    Each row = one employee assigned to one project.
    Jan/Feb/Mar are actuals (filled in). Apr–Dec may be null (not yet happened).
    We keep the nulls — the forecast engine will fill them in later.
    """
    records = []
    for _, row in df.iterrows():
        eid = str(row['Employee ID']).strip()
        pnum = str(row['Project Number']).strip()
        # Skip any blank/header rows that pandas might pick up
        if not eid or eid == 'nan' or not pnum or pnum == 'nan':
            continue

        # Build a dict of {month_name: hours_or_null} for all 12 months
        monthly_hours = {}
        for month in MONTHS:
            raw = row.get(month)           # .get() won't crash if column missing
            monthly_hours[month] = clean(raw)

        proj_name  = str(row['Project Name']).strip()
        # Strip brand-specific names from project name column (mirrors extract_projects)
        proj_name = proj_name.replace('Spectrum News Application Features', 'News Application Features')
        proj_name = proj_name.replace('Spectrum News App Features', 'News App Features')
        proj_name = proj_name.replace('Sports Net - New App Build', 'Sports Platform - New App Build')

        records.append({
            'employee_id':     eid,
            'employee_name':   str(row['Employee Name']).strip(),
            'project_number':  pnum,
            'project_name':    proj_name,
            'monthly_hours':   monthly_hours,
            # 3-month average already calculated in Excel — useful as a reference
            'q1_avg_hours':    clean(row.get('Current Avg (3 months) ')),
            'full_year_hours': clean(row.get('Full Year')),
        })
    return records


def extract_aws(df):
    """Parse the AWS Model sheet into a list of cloud account dicts.

    Each row = one AWS account owned by one employee.
    Same pattern as allocations: Jan–Mar are actuals, Apr–Dec are null.
    """
    records = []
    for _, row in df.iterrows():
        acct = str(row['Account Number']).strip()
        if not acct or acct == 'nan':
            continue

        monthly_costs = {}
        for month in MONTHS:
            raw = row.get(month)
            monthly_costs[month] = clean(raw)

        records.append({
            'account_number':  acct,
            'employee_id':     str(row['Employee ID']).strip(),
            'employee_name':   str(row['Employee Name']).strip(),
            'monthly_costs':   monthly_costs,
            'q1_avg_cost':     clean(row.get('Current Average (3 Months)  ')),
            'full_year_cost':  clean(row.get('Full Year')),
        })
    return records


# ── Load helper ───────────────────────────────────────────────────────────────
def write_json(data, filename):
    """Write a list of dicts to a JSON file inside OUTPUT_DIR.

    indent=2 makes the file human-readable (pretty-printed).
    ensure_ascii=False preserves any accented characters in names.
    """
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f'  {filename}: {len(data)} records written -> {path}')


# ── Main pipeline ─────────────────────────────────────────────────────────────
def run():
    """Run the full ETL pipeline: read Excel, transform, write JSON."""

    print('=== ETL Pipeline: Automated Budget and Forecast Tool ===\n')

    # EXTRACT: open the workbook (doesn't load all sheets yet, just the file)
    print(f'Reading: {INPUT_FILE}')
    xl = pd.ExcelFile(INPUT_FILE)

    # Parse each sheet into a DataFrame, then transform with our extract functions
    roster      = extract_roster(xl.parse('Roster'))
    projects    = extract_projects(xl.parse('Project List'))
    allocations = extract_allocations(xl.parse('Employee Time Allocation'))
    aws         = extract_aws(xl.parse('AWS Model'))

    # LOAD: make sure the output folder exists, then write all JSON files
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f'\nWriting JSON to {OUTPUT_DIR}/')
    write_json(roster,      'roster.json')
    write_json(projects,    'projects.json')
    write_json(allocations, 'resource_allocations.json')
    write_json(aws,         'aws_accounts.json')

    # Summary file — a quick overview of what's in the dataset
    # Useful for the dashboard to show metadata without loading all files
    summary = {
        'roster_count':      len(roster),
        'project_count':     len(projects),
        'allocation_rows':   len(allocations),
        'aws_account_count': len(aws),
        # Group employee types: {'FTE': 17, 'Contractor': 13}
        'employee_types': {},
        # Group project classifications: {'Capital Expense': 14, 'Operating Expense': 6}
        'project_classifications': {},
    }
    for emp in roster:
        t = emp['type']
        summary['employee_types'][t] = summary['employee_types'].get(t, 0) + 1
    for proj in projects:
        c = proj['accounting_classification']
        summary['project_classifications'][c] = summary['project_classifications'].get(c, 0) + 1

    write_json(summary, 'summary.json')

    print('\nETL complete.')


# ── Entry point ───────────────────────────────────────────────────────────────
# This block only runs when you execute the file directly: python etl.py
# It does NOT run when another file imports etl (e.g. from etl import run).
# This is standard Python — always include it in scripts.
if __name__ == '__main__':
    run()
