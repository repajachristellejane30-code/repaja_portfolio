import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "christelle_portfolio_secret_key"
DB_NAME = "portfolio.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            tech_stack TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            summary TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            content TEXT NOT NULL
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM projects")
    if cursor.fetchone()[0] == 0:
        sample_projects = [
            (
                "Little Sprout Experiments",
                "Mini hands-on builds and web experiments made while picking up fresh coding and design tricks.",
                "Basic Coding, Curiosity",
            ),
            (
                "Sketch & Story Corner",
                "Playful visual notes, handmade ideas, and creative concepts grown one idea at a time.",
                "Creative Making, Visuals",
            ),
            (
                "Freshly Rooted Notes",
                "Everyday lessons, study tidbits, and tiny tools built simply to see how they work.",
                "Self-Taught, Tinkering",
            ),
        ]
        cursor.executemany(
            "INSERT INTO projects (title, description, tech_stack) VALUES (?, ?, ?)",
            sample_projects,
        )

    cursor.execute("SELECT COUNT(*) FROM skills")
    if cursor.fetchone()[0] == 0:
        sample_skills = [
            (
                "Growing Foundations",
                "Basic Coding",
                "Learning the ropes of code, testing ideas, and seeing how small pieces come together.",
            ),
            (
                "Creative Sparks",
                "Making & Tinkering",
                "Turning random sparks of curiosity into tangible projects, layouts, and little experiments.",
            ),
            (
                "Everyday Mindset",
                "Curious & Adaptable",
                "Picking up new concepts step by step and enjoying the process along the way.",
            ),
        ]
        cursor.executemany(
            "INSERT INTO skills (category, name, summary) VALUES (?, ?, ?)",
            sample_skills,
        )

    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def home():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        content = request.form.get("message", "").strip()

        if name and email and content:
            cursor.execute(
                "INSERT INTO messages (name, email, content) VALUES (?, ?, ?)",
                (name, email, content),
            )
            conn.commit()
            flash("Your note has been tucked safely into the garden (database)!", "success")
            conn.close()
            return redirect(url_for("home") + "#contact")
        flash("Please fill out all fields before sending.", "error")

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT
    )
""")
cursor.execute("""
    CREATE TABLE IF NOT EXISTS skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        category TEXT
    )
""")
conn.commit()
    projects = cursor.execute("SELECT * FROM projects ORDER BY id ASC").fetchall()
    skill_rows = cursor.execute("SELECT * FROM skills ORDER BY id ASC").fetchall()
    conn.close()

    grouped_skills = {}
    for row in skill_rows:
        grouped_skills.setdefault(row["category"], []).append(dict(row))

    return render_template(
        "index.html",
        projects=projects,
        grouped_skills=grouped_skills,
    )


@app.route("/messages")
def view_messages():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    messages = conn.execute("SELECT * FROM messages ORDER BY id DESC").fetchall()
    conn.close()

    output = "<h2>Saved Messages</h2><a href='/'>← Back to Portfolio</a><hr>"
    for msg in messages:
        output += f"<p><strong>{msg['name']}</strong> ({msg['email']}):<br>{msg['content']}</p><hr>"
    return output or "<p>No messages yet.</p>"

    init_db()
if __name__ == "__main__":
    app.run(debug=True)
