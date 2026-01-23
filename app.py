from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
app = Flask(__name__)
app.secret_key = "expense-tracker-secret"


def get_db():
    return sqlite3.connect("expenses.db")
from functools import wraps

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper
@app.route("/")
@login_required
def index():
    db = get_db()
    expenses = db.execute(
        "SELECT * FROM expenses WHERE user_id = ?",
        (session["user_id"],)
    ).fetchall()
    db.close()
    return render_template("index.html", expenses=expenses)


@app.route("/add", methods=["POST"])

def add_expense():
    expense_title = request.form["expense_title"].strip()
    amount = request.form["amount"].strip()
    category = request.form["category"].strip()

    if not expense_title or not amount or not category:
        return redirect(url_for("index"))


    db = get_db()
    db.execute(
    "INSERT INTO expenses (title, amount, category, user_id) VALUES (?, ?, ?, ?)",
    (expense_title, amount, category, session["user_id"])
)

    db.commit()
    db.close()
    return redirect(url_for("index"))
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            db.commit()
            db.close()
            return redirect(url_for("index"))

        except sqlite3.IntegrityError:
            error = "Username already exists"
            db.close()

    return render_template("register.html", error=error)
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user[2], password):
            session["user_id"] = user[0]
            return redirect(url_for("index"))
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))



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
    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    try:
        db.execute("ALTER TABLE expenses ADD COLUMN user_id INTEGER")
    except sqlite3.OperationalError:
        pass

    
    db.commit()
    db.close()
    app.run(debug=True)
