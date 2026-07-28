"""
app.py — Flask web server for the Automated Budget and Forecast Tool

WHAT THIS FILE DOES:
  Flask is a lightweight Python web framework. When you run this file,
  it starts a local HTTP server on port 5000. Your browser connects to it
  at http://localhost:5000 — just like visiting a real website, except
  the server is running on your own machine.

HOW A REQUEST WORKS (interview explanation):
  1. Browser sends GET http://localhost:5000/api/roster
  2. Flask matches the URL to the function decorated with @app.route('/api/roster')
  3. That function reads the JSON file and returns it
  4. Browser receives JSON and your JavaScript renders it on screen

WHY THIS MATTERS vs. opening the HTML file directly:
  - When you open a file:// URL, the browser blocks fetch() calls for security
  - A real server uses http://, which allows JavaScript to call APIs
  - This is how every real web app works: frontend talks to a backend over HTTP

TO RUN:
  pip install flask
  python app.py
  Then open http://localhost:5000 in your browser
"""

import os
import json
from flask import Flask, jsonify, send_from_directory

# Flask(__name__) creates the app.
# __name__ tells Flask where to look for files (the current directory).
app = Flask(__name__, static_folder='static')

PROCESSED_DIR = 'processed'


# ── Helper ────────────────────────────────────────────────────────────────────
def load_json(filename):
    """Read a JSON file from the processed/ folder and return its contents.

    This is the 'serve' step — we load what etl.py already wrote to disk.
    If the file doesn't exist, we return an error dict instead of crashing.
    """
    path = os.path.join(PROCESSED_DIR, filename)
    if not os.path.exists(path):
        return {'error': f'{filename} not found. Run etl.py first.'}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


# ── Routes ────────────────────────────────────────────────────────────────────
# A "route" is a URL path + the Python function that handles it.
# @app.route('/api/roster') means: when the browser requests /api/roster,
# run the roster() function and return whatever it returns.

@app.route('/')
def index():
    """Serve the main dashboard HTML page.

    send_from_directory() safely serves a file from a folder.
    Flask will look inside the 'static' folder for 'index.html'.
    """
    return send_from_directory('static', 'index.html')


@app.route('/api/summary')
def summary():
    """Return dataset summary (counts, breakdowns)."""
    return jsonify(load_json('summary.json'))


@app.route('/api/roster')
def roster():
    """Return the full employee roster (30 employees)."""
    return jsonify(load_json('roster.json'))


@app.route('/api/projects')
def projects():
    """Return the full project list (20 projects)."""
    return jsonify(load_json('projects.json'))


@app.route('/api/allocations')
def allocations():
    """Return employee-project time allocations (103 rows)."""
    return jsonify(load_json('resource_allocations.json'))


@app.route('/api/aws')
def aws():
    """Return AWS account data (45 accounts)."""
    return jsonify(load_json('aws_accounts.json'))


@app.route('/api/all')
def all_data():
    """Return all datasets in a single response.

    The dashboard can call this once on load instead of making 4 separate
    requests. Fewer HTTP round trips = faster load.
    """
    return jsonify({
        'summary':     load_json('summary.json'),
        'roster':      load_json('roster.json'),
        'projects':    load_json('projects.json'),
        'allocations': load_json('resource_allocations.json'),
        'aws':         load_json('aws_accounts.json'),
    })


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    # debug=True: auto-reloads the server when you save app.py
    # (never use debug=True in production — it exposes internals)
    print('Starting server at http://localhost:5000')
    print('Press Ctrl+C to stop.')
    app.run(debug=True, port=5000)
