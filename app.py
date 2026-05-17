from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)

app.secret_key = "secret123"

def get_db():
    return sqlite3.connect("database.db")

def init_db():

    conn = get_db()

    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        title TEXT,
        description TEXT,
        status TEXT,
        priority TEXT,
        due_date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET", "POST"])
def login():

    error = ""

    if request.method == "POST":

        user = request.form["username"]
        pwd = request.form["password"]

        conn = get_db()

        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (user, pwd)
        )

        data = cur.fetchone()

        conn.close()

        if data:

            session["user"] = user

            return redirect("/dashboard")

        else:

            error = "Wrong username or password"

    return render_template("login.html", error=error)

@app.route("/signup", methods=["GET", "POST"])
def signup():

    error = ""

    if request.method == "POST":

        username = request.form["username"]

        password = request.form["password"]

        confirm = request.form["confirm_password"]

        if password != confirm:

            error = "Passwords do not match"

            return render_template(
                "signup.html",
                error=error
            )

        conn = get_db()

        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("signup.html", error=error)

@app.route("/dashboard")
def dashboard():

    user = session["user"]

    conn = get_db()

    cur = conn.cursor()

    cur.execute(
        "SELECT COUNT(*) FROM tasks WHERE username=?",
        (user,)
    )

    total = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM tasks WHERE username=? AND status='Completed'",
        (user,)
    )

    completed = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM tasks WHERE username=? AND status='Pending'",
        (user,)
    )

    pending = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM tasks WHERE username=? AND status='In Progress'",
        (user,)
    )

    progress = cur.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total=total,
        completed=completed,
        pending=pending,
        progress=progress
    )

@app.route("/tasks")
def tasks():

    user = session["user"]

    conn = get_db()

    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM tasks WHERE username=?",
        (user,)
    )

    data = cur.fetchall()

    conn.close()

    return render_template("tasks.html", tasks=data)

@app.route("/add", methods=["GET", "POST"])
def add_task():

    if request.method == "POST":

        user = session["user"]

        title = request.form["title"]
        desc = request.form["desc"]
        status = request.form["status"]
        priority = request.form["priority"]
        due = request.form["due"]

        conn = get_db()

        cur = conn.cursor()

        cur.execute(
            "INSERT INTO tasks (username, title, description, status, priority, due_date) VALUES (?, ?, ?, ?, ?, ?)",
            (user, title, desc, status, priority, due)
        )

        conn.commit()
        conn.close()

        return redirect("/tasks")

    return render_template("add_task.html")

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):

    conn = get_db()

    cur = conn.cursor()

    if request.method == "POST":

        title = request.form["title"]
        desc = request.form["desc"]
        status = request.form["status"]
        priority = request.form["priority"]
        due = request.form["due"]

        cur.execute(
            "UPDATE tasks SET title=?, description=?, status=?, priority=?, due_date=? WHERE id=?",
            (title, desc, status, priority, due, id)
        )

        conn.commit()

        return redirect("/tasks")

    cur.execute(
        "SELECT * FROM tasks WHERE id=?",
        (id,)
    )

    task = cur.fetchone()

    conn.close()

    return render_template("edit_task.html", task=task)

@app.route("/complete/<int:id>")
def complete(id):

    conn = get_db()

    cur = conn.cursor()

    cur.execute(
        "UPDATE tasks SET status='Completed' WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tasks")

@app.route("/delete/<int:id>")
def delete(id):

    conn = get_db()

    cur = conn.cursor()

    cur.execute(
        "DELETE FROM tasks WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/tasks")

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")

if __name__ == "__main__":

    app.run(debug=True)