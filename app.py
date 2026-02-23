from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)

# ------------------ DATABASE ------------------

def init_db():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            priority TEXT,
            created_at TEXT,
            completed INTEGER DEFAULT 0,
            completed_at TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ------------------ HOME ------------------

@app.route('/')
def index():
    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()

    c.execute("SELECT * FROM tasks ORDER BY id DESC")
    tasks = c.fetchall()

    today = datetime.now().strftime('%Y-%m-%d')
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    month = datetime.now().strftime('%Y-%m')

    # TOTALS
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t[4] == 1])

    overall_percent = int((completed_tasks / total_tasks) * 100) if total_tasks > 0 else 0

    # DAILY
    c.execute("SELECT COUNT(*) FROM tasks WHERE completed=1 AND completed_at LIKE ?", (f"{today}%",))
    daily_completed = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM tasks WHERE created_at LIKE ?", (f"{today}%",))
    daily_total = c.fetchone()[0]

    daily_percent = int((daily_completed / daily_total) * 100) if daily_total > 0 else 0

    # WEEKLY
    c.execute("SELECT COUNT(*) FROM tasks WHERE completed=1 AND completed_at >= ?", (week_ago,))
    weekly_completed = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM tasks WHERE created_at >= ?", (week_ago,))
    weekly_total = c.fetchone()[0]

    weekly_percent = int((weekly_completed / weekly_total) * 100) if weekly_total > 0 else 0

    # MONTHLY
    c.execute("SELECT COUNT(*) FROM tasks WHERE completed=1 AND completed_at LIKE ?", (f"{month}%",))
    monthly_completed = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM tasks WHERE created_at LIKE ?", (f"{month}%",))
    monthly_total = c.fetchone()[0]

    monthly_percent = int((monthly_completed / monthly_total) * 100) if monthly_total > 0 else 0

    conn.close()

    return render_template(
        "index.html",
        tasks=tasks,
        overall_percent=overall_percent,
        daily_percent=daily_percent,
        weekly_percent=weekly_percent,
        monthly_percent=monthly_percent
    )

# ------------------ ADD TASK ------------------

@app.route('/add', methods=['POST'])
def add_task():
    title = request.form['title']
    priority = request.form['priority']
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute("INSERT INTO tasks (title, priority, created_at) VALUES (?, ?, ?)",
              (title, priority, created_at))
    conn.commit()
    conn.close()

    return redirect('/')

# ------------------ COMPLETE ------------------

@app.route('/complete/<int:task_id>')
def complete_task(task_id):
    completed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    conn = sqlite3.connect('tasks.db')
    c = conn.cursor()
    c.execute("UPDATE tasks SET completed=1, completed_at=? WHERE id=?",
              (completed_at, task_id))
    conn.commit()
    conn.close()

    return redirect('/')

# ------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
