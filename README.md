# Expense Tracker

A personal expense tracker web application built with Python and Flask. Users can add, edit, delete, search, and filter expenses, view dashboard totals and charts, generate spending insights, and export reports to CSV.

This project is designed as a complete Crixsoft Python internship demonstration: modular backend, SQLite database, and a responsive Bootstrap 5 interface.

## Features

- Professional dashboard with summary cards, charts, insights, and recent transactions
- Add, edit, and delete expenses with validation and flash notifications
- Expense list with search (title/description), category filter, date range, and sorting
- Category doughnut chart and monthly bar chart (Chart.js)
- Spending insights generated from database calculations (no AI API)
- Reports page with totals and CSV export
- Empty states when there is no data or no filter matches
- Custom 404 and 500 pages
- Optional sample data seeder that never duplicates rows

## Technologies

- Python
- Flask
- SQLite
- SQLAlchemy
- HTML
- CSS
- JavaScript
- Bootstrap
- Chart.js

## Project Structure

```text
expense-tracker/
├── app.py
├── config.py
├── extensions.py
├── seed_data.py
├── requirements.txt
├── README.md
├── .gitignore
├── database/
│   └── expense_tracker.db   (created on first run)
├── models/
│   ├── __init__.py
│   └── expense.py
├── routes/
│   ├── __init__.py
│   ├── expense_routes.py
│   └── dashboard_routes.py
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── expenses.html
│   ├── add_expense.html
│   ├── edit_expense.html
│   ├── reports.html
│   ├── 404.html
│   ├── 500.html
│   └── partials/
│       └── expense_form_fields.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
└── utils/
    ├── __init__.py
    └── insights.py
```

- `app.py` — Flask application factory, database init, error handlers
- `config.py` — settings (secret key and database URL from environment variables)
- `models/` — Expense SQLAlchemy model
- `routes/` — dashboard, CRUD, search/filter, CSV export
- `utils/insights.py` — totals and spending insights
- `templates/` and `static/` — UI, styles, and Chart.js setup

## Installation

From the project folder:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Open the app in your browser:

[http://127.0.0.1:5000/](http://127.0.0.1:5000/)

The SQLite database file is created automatically at `database/expense_tracker.db` on first start.

### Optional sample data

Load realistic sample expenses **only if the table is empty**:

```bash
python seed_data.py
```

Running the seeder again will not insert duplicates.

### Environment variables (optional)

| Variable | Purpose | Default |
| --- | --- | --- |
| `SECRET_KEY` | Flask session signing | development fallback |
| `DATABASE_URL` | SQLAlchemy database URI | local SQLite file |
| `FLASK_DEBUG` | `1` or `0` | `1` |
| `FLASK_HOST` | Bind host | `127.0.0.1` |
| `FLASK_PORT` | Bind port | `5000` |

## GitHub submission notes

- Keep `.env` out of git if you add one (already covered by `.gitignore`)
- Commit source files, not `venv/` or `__pycache__/`
- The SQLite database is ignored; reviewers can generate it by running the app and `seed_data.py`
- Include screenshots of the dashboard, expenses table, and reports page in your submission if required
