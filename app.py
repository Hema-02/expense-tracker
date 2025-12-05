from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import json
import os

EXPENSES_FILE = "expenses.json"

def add_demo_expenses():
    # Create file if it doesn't exist
    if not os.path.exists(EXPENSES_FILE):
        with open(EXPENSES_FILE, "w") as f:
            json.dump([], f)

    with open(EXPENSES_FILE, "r") as f:
        expenses = json.load(f)

    demo_expenses = [
        {"username": "demo_user", "title": "Lunch", "amount": 150, "type": "expense", "category": "Food", "date": "2025-11-27"},
        {"username": "demo_user", "title": "Salary", "amount": 50000, "type": "income", "category": "Salary", "date": "2025-11-01"},
        {"username": "demo_user", "title": "Movie", "amount": 300, "type": "expense", "category": "Entertainment", "date": "2025-11-25"}
    ]

    # Only add if not already present
    for d in demo_expenses:
        if d not in expenses:
            expenses.append(d)

    with open(EXPENSES_FILE, "w") as f:
        json.dump(expenses, f, indent=4)

# Call this once at the start
add_demo_expenses()



app = Flask(__name__)
app.secret_key = "supersecretkey"  # required for login session

USERS_FILE = "users.json"
EXPENSES_FILE = "expenses.json"

# Load JSON helper
def load_json(path):
    if not os.path.exists(path):
        with open(path, 'w') as f:
            json.dump([], f)
    with open(path, 'r') as f:
        return json.load(f)

def save_json(path, data):
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)

BUDGET_FILE = "budgets.json"

# Helper functions for budgets

def load_budgets():
    try:
        with open(BUDGET_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_budgets(data):
    with open(BUDGET_FILE, "w") as f:
        json.dump(data, f, indent=4)



# ROUTES
@app.before_request
def auto_login_demo():
    if 'user' not in session:
        session['user'] = 'demo_user'

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        users = load_json(USERS_FILE)

        username = request.form["username"]
        password = request.form["password"]

        # check if user exists
        for u in users:
            if u["username"] == username:
                return render_template("signup.html", message="User already exists!")

        users.append({"username": username, "password": password})
        save_json(USERS_FILE, users)

        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        users = load_json(USERS_FILE)

        username = request.form["username"]
        password = request.form["password"]

        for u in users:
            if u["username"] == username and u["password"] == password:
                session["user"] = username
                return redirect(url_for("dashboard"))

        return render_template("login.html", message="Invalid credentials!")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html", user=session["user"])


@app.route("/transactions")
def transactions():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("transactions.html")


@app.route("/get-expenses")
def get_expenses():
    if "user" not in session:
        return jsonify([])

    expenses = load_json(EXPENSES_FILE)
    user_expenses = [e for e in expenses if e["username"] == session["user"]]
    return jsonify(user_expenses)


@app.route("/add", methods=["POST"])
def add():
    if "user" not in session:
        return jsonify({"error": "Not logged in"})
@app.route("/add_expense")
def add_expense_page():
    return render_template("add_expense.html")
@app.route("/save_expense", methods=["POST"])
def save_expense():
    if "user" not in session:
        return jsonify({"error": "Not logged in"}), 401

    new_expense = request.get_json()  # get JSON from fetch
    if not new_expense:
        return jsonify({"error": "Invalid data"}), 400

    new_expense["username"] = session["user"]  # attach user

    # Load existing expenses
    expenses = load_json(EXPENSES_FILE)
    expenses.append(new_expense)  # add new
    save_json(EXPENSES_FILE, expenses)  # save back

    return jsonify({"status": "success"})
@app.route("/budget")
def budget_page():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("budget.html", user=session["user"])
@app.route("/get-budgets")
def get_budgets():
    if "user" not in session:
        return jsonify([])
    budgets = load_budgets()
    user_budgets = [b for b in budgets if b["username"] == session["user"]]
    return jsonify(user_budgets)
@app.route("/save-budget", methods=["POST"])
def save_budget():
    if "user" not in session:
        return jsonify({"error": "Not logged in"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid data"}), 400

    budgets = load_budgets()
    # Remove old budgets for user
    budgets = [b for b in budgets if b["username"] != session["user"]]

    # Add new budgets
    for cat, limit in data.items():
        budgets.append({"username": session["user"], "category": cat, "limit": limit})

    save_budgets(budgets)
    return jsonify({"status": "success"})
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect(url_for("login"))

    users = load_json(USERS_FILE)
    user_info = next((u for u in users if u["username"] == session["user"]), None)
    return render_template("profile.html", user=user_info)
@app.route("/save-profile", methods=["POST"])
def save_profile():
    if "user" not in session:
        return jsonify({"error": "Not logged in"}), 401

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid data"}), 400

    users = load_json(USERS_FILE)
    for u in users:
        if u["username"] == session["user"]:
            u["full_name"] = data.get("full_name", u.get("full_name"))
            u["email"] = data.get("email", u.get("email"))
            u["currency"] = data.get("currency", u.get("currency"))
            u["theme"] = data.get("theme", u.get("theme"))
            u["notifications"] = data.get("notifications", u.get("notifications"))
            u["preferences"] = data.get("preferences", u.get("preferences"))
            break

    save_json(USERS_FILE, users)
    return jsonify({"status": "success"})
# API route to fetch current logged-in user's settings
@app.route("/get-user-info")
def get_user_info():
    if "user" not in session:
        return jsonify({})
    users = load_json(USERS_FILE)
    user_info = next((u for u in users if u["username"] == session["user"]), {})
    return jsonify(user_info)
@app.route("/settings")
def settings():
    if "user" not in session:
        return redirect(url_for("login"))

    users = load_json(USERS_FILE)
    user_info = next((u for u in users if u["username"] == session["user"]), None)
    return render_template("settings.html", user=user_info)









if __name__ == "__main__":
    app.run(debug=True)
