from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from datetime import date
from pathlib import Path

app = Flask(__name__)
app.secret_key = "replace-this-key-before-deployment"
BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "task_manager.db"

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    # Create the database tables using the included schema.sql file.
    schema_path = BASE_DIR / "schema.sql"
    with get_db() as db:
        db.executescript(schema_path.read_text(encoding="utf-8"))

def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper

@app.route("/")
def home():
    return redirect(url_for("tasks") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        if not name or not email or len(password) < 6:
            flash("Complete all fields. Password must contain at least 6 characters.", "error")
        else:
            try:
                with get_db() as db:
                    db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                               (name, email, generate_password_hash(password)))
                flash("Account created. Please log in.", "success")
                return redirect(url_for("login"))
            except sqlite3.IntegrityError:
                flash("This email is already registered.", "error")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            return redirect(url_for("tasks"))
        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/tasks")
@login_required
def tasks():
    search = request.args.get("search", "").strip()
    priority = request.args.get("priority", "")
    status = request.args.get("status", "")
    sql = "SELECT * FROM tasks WHERE user_id=?"
    values = [session["user_id"]]
    if search:
        sql += " AND title LIKE ?"
        values.append("%" + search + "%")
    if priority in ("Low", "Medium", "High"):
        sql += " AND priority=?"
        values.append(priority)
    if status in ("Pending", "Complete"):
        sql += " AND status=?"
        values.append(status)
    sql += " ORDER BY due_date"
    with get_db() as db:
        task_list = db.execute(sql, values).fetchall()
    return render_template("tasks.html", tasks=task_list, search=search,
                           priority=priority, status=status, today=date.today().isoformat())

@app.route("/tasks/add", methods=["GET", "POST"])
@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def task_form(task_id=None):
    task = None
    if task_id is not None:
        with get_db() as db:
            task = db.execute("SELECT * FROM tasks WHERE id=? AND user_id=?",
                              (task_id, session["user_id"])).fetchone()
        if task is None:
            flash("Task not found.", "error")
            return redirect(url_for("tasks"))

    if request.method == "POST":
        title = request.form["title"].strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "Medium")
        due_date = request.form.get("due_date", "")
        category = request.form.get("category", "Personal").strip() or "Personal"

        if not title:
            flash("Task title is required.", "error")
        elif priority not in ("Low", "Medium", "High"):
            flash("Choose a valid priority.", "error")
        else:
            with get_db() as db:
                if task_id is None:
                    db.execute("""INSERT INTO tasks
                        (user_id,title,description,priority,due_date,category)
                        VALUES(?,?,?,?,?,?)""",
                        (session["user_id"], title, description, priority, due_date, category))
                else:
                    db.execute("""UPDATE tasks SET title=?,description=?,priority=?,
                        due_date=?,category=? WHERE id=? AND user_id=?""",
                        (title, description, priority, due_date, category, task_id, session["user_id"]))
            flash("Task saved successfully.", "success")
            return redirect(url_for("tasks"))
    return render_template("task_form.html", task=task)

@app.post("/tasks/<int:task_id>/toggle")
@login_required
def toggle_task(task_id):
    with get_db() as db:
        db.execute("""UPDATE tasks SET status =
            CASE WHEN status='Pending' THEN 'Complete' ELSE 'Pending' END
            WHERE id=? AND user_id=?""", (task_id, session["user_id"]))
    return redirect(url_for("tasks"))

@app.post("/tasks/<int:task_id>/delete")
@login_required
def delete_task(task_id):
    with get_db() as db:
        db.execute("DELETE FROM tasks WHERE id=? AND user_id=?",
                   (task_id, session["user_id"]))
    flash("Task deleted.", "success")
    return redirect(url_for("tasks"))

if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
