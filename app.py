from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "career_secret_key"


# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect("career.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS education(
        user_id INTEGER,
        first_name TEXT,
        last_name TEXT,
        age INTEGER,
        college TEXT,
        branch TEXT,
        interest TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS skills(
        user_id INTEGER,
        skill_list TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS projects(
        user_id INTEGER,
        project_name TEXT,
        technologies TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()


def check_login():
    return "user_id" in session


@app.route("/")
def home():
    return redirect("/login")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("career.db")
        cur = conn.cursor()

        try:
            cur.execute("INSERT INTO users(username,password) VALUES(?,?)",
                        (username, password))
            conn.commit()
            message = "Registered Successfully! Please Login."
        except:
            message = "User Already Exists!"

        conn.close()

    return render_template("register.html", message=message)


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("career.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?",
                    (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user_id"] = user[0]
            return redirect("/education")
        else:
            message = "Invalid Username or Password"

    return render_template("login.html", message=message)


# ---------------- EDUCATION ----------------
@app.route("/education", methods=["GET", "POST"])
def education():
    if not check_login():
        return redirect("/login")

    if request.method == "POST":
        conn = sqlite3.connect("career.db")
        cur = conn.cursor()

        cur.execute("DELETE FROM education WHERE user_id=?",
                    (session["user_id"],))

        cur.execute("""
        INSERT INTO education VALUES(?,?,?,?,?,?,?)
        """, (
            session["user_id"],
            request.form["first_name"],
            request.form["last_name"],
            request.form["age"],
            request.form["college"],
            request.form["branch"],
            request.form["interest"]
        ))

        conn.commit()
        conn.close()

        return redirect("/skills")

    return render_template("education.html")


# ---------------- SKILLS ----------------
@app.route("/skills", methods=["GET", "POST"])
def skills():
    if not check_login():
        return redirect("/login")

    if request.method == "POST":
        selected = request.form.getlist("skills")
        skill_string = ",".join(selected)

        conn = sqlite3.connect("career.db")
        cur = conn.cursor()

        cur.execute("DELETE FROM skills WHERE user_id=?",
                    (session["user_id"],))
        cur.execute("INSERT INTO skills VALUES(?,?)",
                    (session["user_id"], skill_string))

        conn.commit()
        conn.close()

        return redirect("/projects")

    return render_template("skills.html")


# ---------------- PROJECTS ----------------
@app.route("/projects", methods=["GET", "POST"])
def projects():
    if not check_login():
        return redirect("/login")

    if request.method == "POST":
        conn = sqlite3.connect("career.db")
        cur = conn.cursor()

        cur.execute("DELETE FROM projects WHERE user_id=?",
                    (session["user_id"],))
        cur.execute("INSERT INTO projects VALUES(?,?,?)",
                    (session["user_id"],
                     request.form["project"],
                     request.form["technologies"]))

        conn.commit()
        conn.close()

        return redirect("/result")

    return render_template("projects.html")


# ---------------- RESULT ----------------
@app.route("/result")
def result():
    if not check_login():
        return redirect("/login")

    conn = sqlite3.connect("career.db")
    cur = conn.cursor()

    cur.execute("SELECT skill_list FROM skills WHERE user_id=?",
                (session["user_id"],))
    data = cur.fetchone()
    conn.close()

    if not data:
        return redirect("/skills")

    skills = data[0].split(",")

    required = ["Python", "SQL", "Flask", "HTML"]
    matched = len(set(skills) & set(required))
    confidence = int((matched / len(required)) * 100)
    missing = list(set(required) - set(skills))

    return render_template("result.html",
                           career="Software Developer",
                           confidence=confidence,
                           missing=missing)


# ---------------- PROFILE ----------------
@app.route("/profile", methods=["GET", "POST"])
def profile():
    if not check_login():
        return redirect("/login")

    conn = sqlite3.connect("career.db")
    cur = conn.cursor()
    user_id = session["user_id"]

    if request.method == "POST":
        cur.execute("DELETE FROM education WHERE user_id=?", (user_id,))
        cur.execute("""
        INSERT INTO education VALUES(?,?,?,?,?,?,?)
        """, (
            user_id,
            request.form["first_name"],
            request.form["last_name"],
            request.form["age"],
            request.form["college"],
            request.form["branch"],
            request.form["interest"]
        ))

        cur.execute("DELETE FROM projects WHERE user_id=?", (user_id,))
        cur.execute("INSERT INTO projects VALUES(?,?,?)",
                    (user_id,
                     request.form["project"],
                     request.form["technologies"]))
        conn.commit()

    cur.execute("SELECT * FROM education WHERE user_id=?", (user_id,))
    education = cur.fetchone()

    cur.execute("SELECT skill_list FROM skills WHERE user_id=?", (user_id,))
    skills = cur.fetchone()

    cur.execute("SELECT * FROM projects WHERE user_id=?", (user_id,))
    project = cur.fetchone()

    conn.close()

    skills_list = skills[0].split(",") if skills else []

    return render_template("profile.html",
                           education=education,
                           skills=skills_list,
                           project=project)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)