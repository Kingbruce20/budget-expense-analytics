# Budget & Expense Analytics Dashboard — Version 2.0

**Michael Ansah | My first data analytics portfolio project**

This is my first data analytics portfolio project, built as a learning experience to turn transaction data into useful, understandable financial visuals. I used Python, Pandas, Excel, HTML, CSS and JavaScript, with AI-assisted development, to practice the workflow from extracting and validating transaction data to analyzing, visualizing and testing the results.
## Live Demo

[Explore the Interactive Dashboard](https://kingbruce20.github.io/budget-expense-analytics/)

## Dashboard Preview

![Budget and Expense Analytics Dashboard](screenshots/dashboard.png)

![Additional Dashboard Visualizations](screenshots/dashboard2.png)

The dashboard uses fictional sample data to demonstrate financial analytics, interactive visualization, and reporting.
## What it does

- Displays income, expenses, net cash flow and savings rate.
- Visualizes monthly income vs. expenses, expense distribution and cumulative net cash flow.
- Compares actual expenses against an editable monthly budget. The default $2,600 is illustrative, not a recommendation.
- Filters the overall dashboard by recorded month. An expense-category filter affects the expense distribution and transaction detail only.
- Provides search, sorting, transaction type filters and pagination.
- Imports CSV files locally in the browser without sending them to a server.
- Downloads the currently filtered transaction rows as CSV.
- Supports light and dark mode and a responsive layout.
- Generates an Excel workbook containing transactions, monthly summaries and spending categories through the Python script.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python dashboard.py
open output/index.html
```

On Windows, activate the virtual environment using its Windows activation script, and open the generated HTML manually. All charts are drawn locally; no chart library or external CDN is required.

You can also open the included `output/index.html` directly to preview the synthetic dataset.

## Data and calculations

`data/sample.csv` contains six months of **fictional transactions**, not personal financial records. Use the included file as a template.

Required columns: `date,type,category,amount`. Dates use YYYY-MM-DD, type is income or expense, category is nonempty, and amount is positive USD (up to two decimals).

- Net cash flow = income − expenses.
- Savings rate = net cash flow ÷ income (undefined when income is zero).
- Cumulative net cash flow = running sum of monthly net cash flow from the beginning of the selected period.
- Budget utilization = actual expenses ÷ (monthly budget × number of recorded months). Only recorded months are counted.

The CSV importer accepts up to 20,000 transactions and files under 5 MB. Browser-imported records exist only in memory until a user explicitly downloads a CSV; reloading restores the bundled dataset. The browser export is transaction CSV, while full Excel analysis is generated separately via Python.

To generate HTML and an Excel workbook from another CSV:
```bash
python dashboard.py --input /path/to/transactions.csv --output /path/to/private-results
```

Do not publish private records or the output generated from them. This is a local descriptive analytics prototype, not a connected banking system or financial advice.

## Testing

```bash
python -m unittest discover -s tests
node tests/browser_logic.test.cjs
```

Python tests verify aggregation, handling a missing expense type and export generation. The Node test uses a mocked DOM/canvas to verify dashboard calculations, pagination, period and category filtering, theme switching, and CSV validation. It is not a real-browser visual or accessibility test.

## Roadmap

My next steps are to test the dashboard with additional datasets, improve accessibility with real-browser testing, add more flexible budget scenarios and continue documenting my learning.

## Author

Michael Ansah — Data Science student, University of Illinois Chicago (incoming transfer, January 2027).
