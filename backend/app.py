"""
Personal Expense Calculator - Backend (SIMPLE version)
======================================================
Flask backend. Read it top to bottom, it is just 5 ideas:

  1. DATA   - one dictionary holds the budget and the expense list.
  2. ROUTE  - @app.route("/some/url") means:
              "when the browser visits this URL, run the function below it".
  3. JSON   - frontend and backend talk in JSON.
              jsonify() turns a Python dict into JSON.
              request.get_json() reads the JSON the frontend sent.
  4. HELPER - small functions that do one job each.
  5. RUN    - the last 2 lines start the server.

How to run:
    pip install -r requirements.txt
    python app.py
    Open http://127.0.0.1:5000/
"""

from datetime import datetime

from flask import Flask, jsonify, request

# ------------------------------------------------------------------
# 1. SETUP - create the Flask app.
#    static_folder="../frontend" means: the website files (index.html)
#    live in the "frontend" folder next to "backend".
# ------------------------------------------------------------------
app = Flask(__name__, static_folder="../frontend", static_url_path="")


# ------------------------------------------------------------------
# 2. DATA - everything the app remembers, in one dictionary.
#    budget  : the monthly budget (0 means "not set yet")
#    expenses: a list, each item is one expense (a small dictionary)
#    next_id : the id number for the next expense (1, 2, 3, ...)
# ------------------------------------------------------------------
CATEGORIES = [
    "Food & Dining",
    "Transport",
    "Shopping",
    "Bills & Utilities",
    "Entertainment",
    "Health",
    "Education",
    "Other",
]

state = {"budget": 0, "expenses": [], "next_id": 1}


# ------------------------------------------------------------------
# 3. HELPER FUNCTIONS - small jobs used by the routes below.
# ------------------------------------------------------------------
def total_spent():
    # Add up the amount of every expense, one by one.
    total = 0
    for expense in state["expenses"]:
        total = total + expense["amount"]
    return total


def budget_status():
    # Decide the budget status from the numbers.
    budget = state["budget"]
    total = total_spent()
    if budget <= 0:
        return "No budget set"
    if total > budget:
        return "Over budget"
    if total >= 0.8 * budget:
        return "Close to limit"
    return "On track"


def find_biggest_category():
    # Find which category got the most money.
    # Step 1: add up money per category.
    totals = {}
    for expense in state["expenses"]:
        name = expense["category"]
        if name in totals:
            totals[name] = totals[name] + expense["amount"]
        else:
            totals[name] = expense["amount"]
    # Step 2: pick the biggest one.
    biggest_name = None
    biggest_amount = 0
    for name in totals:
        if totals[name] > biggest_amount:
            biggest_amount = totals[name]
            biggest_name = name
    if biggest_name is None:
        return None
    return {"name": biggest_name, "amount": biggest_amount}


def find_highest_expense():
    # Find the single biggest expense.
    highest = None
    for expense in state["expenses"]:
        if highest is None:
            highest = expense
        elif expense["amount"] > highest["amount"]:
            highest = expense
    return highest


def make_summary():
    # Build the summary dictionary the frontend shows.
    expenses = state["expenses"]
    total = total_spent()
    count = len(expenses)
    if count == 0:
        average = 0
    else:
        average = total / count
    summary = {
        "count": count,
        "total": total,
        "average": average,
        "budget": state["budget"],
        "remaining": state["budget"] - total,
        "status": budget_status(),
        "highest": find_highest_expense(),
        "biggest_category": find_biggest_category(),
    }
    return summary


# ------------------------------------------------------------------
# 4. ROUTES - one function per URL.
#    @app.route("/api/...") is just a label:
#    "when the browser visits this URL, run this function".
# ------------------------------------------------------------------
@app.route("/")
def home():
    # The main page: send the frontend file to the browser.
    return app.send_static_file("index.html")


@app.route("/api/state")
def get_state():
    # Send the whole state: budget + all expenses.
    answer = {"budget": state["budget"], "expenses": state["expenses"]}
    return jsonify(answer)


@app.route("/api/budget", methods=["POST"])
def set_budget():
    # The frontend sends {"budget": 20000}. Save it.
    data = request.get_json()
    if data is None:
        data = {}
    budget = data.get("budget")
    if budget is None:
        return jsonify({"error": "budget missing"}), 400
    try:
        budget = float(budget)
    except (TypeError, ValueError):
        return jsonify({"error": "budget must be a number"}), 400
    if budget <= 0:
        return jsonify({"error": "budget must be greater than 0"}), 400
    state["budget"] = budget
    return jsonify({"budget": budget})


@app.route("/api/expenses", methods=["POST"])
def add_expense():
    # The frontend sends {"amount": 500, "category": "...", "desc": "..."}.
    data = request.get_json()
    if data is None:
        data = {}
    amount = data.get("amount")
    if amount is None:
        return jsonify({"error": "amount missing"}), 400
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        return jsonify({"error": "amount must be a number"}), 400
    if amount <= 0:
        return jsonify({"error": "amount must be greater than 0"}), 400
    category = data.get("category")
    if category not in CATEGORIES:
        return jsonify({"error": "unknown category"}), 400
    desc = data.get("desc")
    if desc is None:
        desc = ""
    desc = str(desc).strip()
    if len(desc) > 60:
        desc = desc[:60]
    if desc == "":
        desc = category
    # Build the new expense. id comes from next_id, then next_id grows by 1.
    expense = {
        "id": state["next_id"],
        "amount": round(amount, 2),
        "category": category,
        "desc": desc,
        # Time as simple text, e.g. "09:30 PM". The frontend shows it as it is.
        "time": datetime.now().strftime("%I:%M %p"),
    }
    state["next_id"] = state["next_id"] + 1
    # Newest expense goes first in the list.
    state["expenses"].insert(0, expense)
    return jsonify(expense), 201


@app.route("/api/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense(expense_id):
    # Remove the expense with this id. Build a new list without it.
    new_list = []
    found = False
    for expense in state["expenses"]:
        if expense["id"] == expense_id:
            found = True
        else:
            new_list.append(expense)
    state["expenses"] = new_list
    if found is False:
        return jsonify({"error": "expense not found"}), 404
    return jsonify({"deleted": expense_id})


@app.route("/api/expenses", methods=["DELETE"])
def clear_expenses():
    # Remove all expenses.
    state["expenses"] = []
    return jsonify({"cleared": True})


@app.route("/api/summary")
def get_summary():
    # Send the computed summary.
    return jsonify(make_summary())


# ------------------------------------------------------------------
# 5. RUN - start the server.
#    This "if" only means: "run these lines when this file is started
#    directly (python app.py), not when it is imported somewhere else".
# ------------------------------------------------------------------
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
