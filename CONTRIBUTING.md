# Contributing

Thanks for your interest in this project! Here's how to get involved.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/automated-budget-forecast-tool.git`
3. Create a branch: `git checkout -b feature/your-feature`
4. Install dependencies: `pip install -r requirements.txt`
5. Run the ETL: `python etl.py`
6. Start the server: `python app.py`

## Making Changes

- Keep code simple and well-commented
- Follow PEP 8 for Python
- Test that `python etl.py` and `python app.py` both run without errors
- Verify the dashboard loads at `http://localhost:5000`

## Pull Request Process

1. Update the README.md if you change any functionality
2. Ensure no hardcoded sensitive or company-specific data is included
3. Describe what you changed and why in the PR description

## Code Style

- Python: snake_case, docstrings on all functions
- JavaScript: camelCase, comments for complex logic
- HTML/CSS: semantic markup, accessibility-friendly

## Reporting Issues

Open a GitHub issue with:
- What you expected to happen
- What actually happened
- Steps to reproduce
- Your OS and Python version
