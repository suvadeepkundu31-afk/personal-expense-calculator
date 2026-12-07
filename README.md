# Personal Expense Calculator - Full-stack version

A monthly budget tracker with a Python (Flask) backend and a liquid-glass web frontend.

## Project structure

```
personal-expense-calculator-fullstack/
  backend/
    app.py              Flask backend: serves the frontend + REST API
    requirements.txt    Python dependencies (Flask)
  frontend/
    index.html          The whole web app (HTML + CSS + JavaScript)
  README.md
```

## How to run

1. Install Python 3, then:

   ```
   pip install -r backend/requirements.txt
   ```

2. Start the backend (from the project folder):

   ```
   python backend/app.py
   ```

3. Open http://127.0.0.1:5000/ in your browser.

## What it does

- Set a monthly budget and see how much is left (progress ring + status)
- Add expenses with amount, category and a short note
- Total spent, remaining budget, average and highest expense
- Category-wise totals with share bars
- Over-budget warning (and a warning at 80% of budget)
- Session summary, delete one expense, clear all
- Light / Dark theme toggle

## API

| Method | URL | Body | What it does |
| ------ | --- | ---- | ------------ |
| GET | /api/state | - | Budget + all expenses |
| POST | /api/budget | {"budget": 20000} | Set the monthly budget |
| POST | /api/expenses | {"amount": 500, "category": "Food & Dining", "desc": "Groceries"} | Add an expense |
| DELETE | /api/expenses/3 | - | Delete one expense |
| DELETE | /api/expenses | - | Delete all expenses |
| GET | /api/summary | - | Totals, average, highest, remaining, status |

## Notes

- The frontend talks to the backend with fetch(); both run on the same
  address, so no CORS setup is needed.
- Data lives in the server's memory and resets when the server stops,
  same as the web app's session-only behaviour.
- No database, no extra JavaScript libraries.
- `backend/app.py` is the SIMPLE version: plain style, no lambda, no
  shortcuts, every step commented so it is easy to explain.
