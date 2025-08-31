from __future__ import annotations
from flask import Flask, render_template, request, redirect, url_for, flash
from pathlib import Path

from services.storage import Storage
from services.tracker import ExpenseTrackerService


def create_app() -> Flask:
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = "dev-secret"  # replace for production

    storage = Storage(base_dir=Path(__file__).resolve().parent)
    tracker = ExpenseTrackerService(storage)

    @app.route("/")
    def index():
        budget, spent, remaining = tracker.budget_status()
        return render_template("index.html", budget=budget, spent=spent, remaining=remaining)

    @app.route("/expenses")
    def view_expenses():
        expenses = tracker.get_expenses()
        total = tracker.get_total()
        return render_template("view_expenses.html", expenses=expenses, total=total)

    @app.route("/add", methods=["GET", "POST"])
    def add_expense():
        if request.method == "POST":
            date = request.form.get("date")
            category = request.form.get("category")
            amount = request.form.get("amount")
            description = request.form.get("description", "")
            try:
                tracker.add_expense(date, category, float(amount), description)
                flash("Expense added", "success")
                return redirect(url_for("view_expenses"))
            except Exception as ex:
                flash(str(ex), "error")
        return render_template("add_expense.html")

    @app.route("/budget", methods=["GET", "POST"])
    def budget():
        if request.method == "POST":
            month = request.form.get("month")
            total = request.form.get("total")
            try:
                tracker.set_budget(month, float(total))
                flash("Budget updated", "success")
                return redirect(url_for("index"))
            except Exception as ex:
                flash(str(ex), "error")
        budget, spent, remaining = tracker.budget_status()
        return render_template("budget.html", budget=budget, spent=spent, remaining=remaining)

    @app.route("/save", methods=["POST"])  # menu-like explicit save
    def save():
        tracker.save()
        flash("Data saved to CSV/JSON", "success")
        return redirect(url_for("index"))

    @app.route("/reload", methods=["POST"])  # for convenience
    def reload():
        tracker.reload()
        # flash("Data reloaded from disk", "info")
        return redirect(url_for("index"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=8000)
