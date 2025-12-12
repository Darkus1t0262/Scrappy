# Scrappy - Social Media Benford's Law Analyzer

This project scrapes data from Instagram accounts, applies Benford's law analysis to detect anomalies, and outputs results to an Excel file with data and graphics.

## Installation

1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\activate` (Windows PowerShell) or `venv\Scripts\Activate.ps1` (if execution policy allows)
4. Install dependencies: `pip install -r requirements.txt`

## Usage

Run the main script: `python src/main.py`

Enter the Instagram username when prompted.

To use cookies for better access (optional, for logged-in session):
1. Log in to Instagram in Chrome.
2. Use a browser extension like "Export Cookies" to export cookies as JSON.
3. Save the file as `cookies.json` in the project root.
4. The script will load them automatically.

The results will be saved to `results.xlsx`.

## Requirements

- Python 3.8+
- Chrome browser installed
- Libraries: requests, beautifulsoup4, selenium, pandas, numpy, matplotlib, openpyxl, scipy, webdriver-manager