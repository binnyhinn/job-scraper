from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import requests
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "a228c03dd653bb52f0a42f7db8e07b97")

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

def get_db():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    return conn
def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS saved_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT,
            company TEXT,
            location TEXT,
            redirect_url TEXT,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            job_title TEXT,
            location TEXT,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    conn.commit()
    conn.close()

init_db()

class User(UserMixin):
    def __init__(self, id, username):
        self.id = id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if row:
        return User(row["id"], row["username"])
    return None

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        password_hash = generate_password_hash(password)

        conn = get_db()
        try:
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (username, password_hash))
            conn.commit()
            conn.close()
            flash("Account created. Please log in.")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            conn.close()
            flash("That username is already taken.")
            return redirect(url_for("signup"))

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db()
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        if row and check_password_hash(row["password_hash"], password):
            user = User(row["id"], row["username"])
            login_user(user)
            return redirect(url_for("home"))
        else:
            flash("Invalid username or password.")
            return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/", methods=["GET", "POST"])
@login_required
def home():
    jobs = []
    prefill_title = request.args.get("job_title", "")
    prefill_location = request.args.get("location", "")
    prefill_country = request.args.get("country", "in")

    print(f"DEBUG: method={request.method}")

    if request.method == "GET" and (prefill_title or prefill_location):
        url = f"https://api.adzuna.com/v1/api/jobs/{prefill_country}/search/1"
        params = {
            "app_id": APP_ID,
            "app_key": APP_KEY,
            "results_per_page": 20,
        }
        if prefill_title:
            params["what"] = prefill_title
        if prefill_location:
            params["where"] = prefill_location
        response = requests.get(url, params=params)
        print(f"DEBUG (GET): status={response.status_code}")
        if response.status_code == 200:
            jobs = response.json().get("results", [])
            print(f"DEBUG (GET): got {len(jobs)} results")

    if request.method == "POST":
        job_title = request.form.get("job_title", "")
        location = request.form.get("location", "Chennai")
        location_state = request.form.get("location_state", "")
        country = request.form.get("country", "in")

        print(f"DEBUG (POST): job_title='{job_title}' location='{location}' country='{country}'")

        url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"

        base_params = {
            "app_id": APP_ID,
            "app_key": APP_KEY,
            "results_per_page": 20,
        }
        if job_title:
            base_params["what"] = job_title

        search_levels = [loc for loc in [location, location_state, ""] if loc is not None]
        used_level = None

        for level in search_levels:
            params = dict(base_params)
            if level:
                params["where"] = level
            response = requests.get(url, params=params)
            print(f"DEBUG: level='{level}' status={response.status_code}")
            if response.status_code == 200:
                results = response.json().get("results", [])
                print(f"DEBUG: got {len(results)} results")
                if results:
                    jobs = results
                    used_level = level if level else "all locations"
                    break
            else:
                print(f"DEBUG: error response: {response.text[:200]}")

        if used_level and used_level != location:
            flash(f"No jobs found in {location}. Showing results for {used_level} instead.")

        conn = get_db()
        conn.execute("INSERT INTO search_history (user_id, job_title, location) VALUES (?, ?, ?)",
                     (current_user.id, job_title, location))
        conn.commit()
        conn.close()

        prefill_title = job_title
        prefill_location = location
        prefill_country = country

    print(f"DEBUG: final jobs count = {len(jobs)}")

    return render_template("index.html", jobs=jobs, prefill_title=prefill_title, prefill_location=prefill_location, prefill_country=prefill_country)

@app.route("/save_job", methods=["POST"])
@login_required
def save_job():
    title = request.form.get("title")
    company = request.form.get("company")
    location = request.form.get("location")
    redirect_url = request.form.get("redirect_url")

    conn = get_db()
    conn.execute(
        "INSERT INTO saved_jobs (user_id, title, company, location, redirect_url) VALUES (?, ?, ?, ?, ?)",
        (current_user.id, title, company, location, redirect_url)
    )
    conn.commit()
    conn.close()

    flash("Job saved.")
    return redirect(url_for("home"))

@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()
    saved_jobs = conn.execute(
        "SELECT * FROM saved_jobs WHERE user_id = ? ORDER BY saved_at DESC", (current_user.id,)
    ).fetchall()
    history = conn.execute(
        "SELECT * FROM search_history WHERE user_id = ? ORDER BY searched_at DESC LIMIT 10", (current_user.id,)
    ).fetchall()
    conn.close()

    return render_template("dashboard.html", saved_jobs=saved_jobs, history=history)

if __name__ == "__main__":
    app.run(debug=True)