from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db():
    return sqlite3.connect("expenses.db")

@app.route("/")
def index():
    db = get_db()
    expenses = db.execute("SELECT * FROM expenses").fetchall()
    db.close()
    return render_template("index.html", expenses=expenses)

@app.route("/add", methods=["POST"])
def add_expense():
    expense_title = request.form["expense_title"]
    amount = request.form["amount"]
    category = request.form["category"]

    db = get_db()
    db.execute(
        "INSERT INTO expenses (title, amount, category) VALUES (?, ?, ?)",
        (expense_title, amount, category)
    )
    db.commit()
    db.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    db = get_db()
    db.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            amount REAL,
            category TEXT
        )
    """)
    db.commit()
    db.close()
    app.run(debug=True)
