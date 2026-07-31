# 🔍 Job Scraper — Full-Stack Job Search Platform

![Python](https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-black?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-3-07405e?logo=sqlite&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

A full-stack Python web application for searching real job listings across multiple countries — with user authentication, geolocation-based search, and a personal dashboard to track saved jobs and search history.

Originally a simple RemoteOK scraper that exported jobs to CSV. Rebuilt from the ground up into a session-authenticated, multi-country, API-driven web app.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Authentication | Signup/login/logout with hashed passwords (Werkzeug + Flask-Login) |
| 🌍 Multi-country search | India, USA, UK, Canada, Australia, Germany, and more |
| 📍 Geolocation | Auto-detects your location with a town → state → country fallback |
| 💾 Dashboard | Save jobs and view your last 10 searches, backed by SQLite |
| 🔑 Secure config | API keys and secrets kept out of source control via `.env` |
| ⚡ Live data | Real-time job listings via the Adzuna API |

---

## 🛠 Tech Stack

**Backend:** Flask · Flask-Login · SQLite · Werkzeug
**Frontend:** HTML · CSS · Jinja2
**APIs:** [Adzuna Job Search API](https://developer.adzuna.com) · [OpenStreetMap Nominatim](https://nominatim.org) (reverse geocoding)

---

## 🏗 Project Structure

```
job-scraper/
├── app.py                  # Main Flask application & routes
├── database.py             # SQLite schema setup
├── templates/
│   ├── base.html            # Shared layout (navbar, theme)
│   ├── login.html
│   ├── signup.html
│   ├── index.html            # Job search page
│   └── dashboard.html        # Saved jobs + search history
├── .env                     # API keys (not committed)
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- A free [Adzuna API](https://developer.adzuna.com) account

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/binnyhinn/job-scraper.git
cd job-scraper

# 2. Install dependencies
pip install flask flask-login requests python-dotenv

# 3. Set up environment variables
```

Create a `.env` file in the project root:
```
ADZUNA_APP_ID=your_app_id
ADZUNA_APP_KEY=your_app_key
```

```bash
# 4. Initialize the database
python database.py

# 5. Run the app
python app.py
```

Visit **http://127.0.0.1:5000**, sign up, and start searching.

---

## 🗺 How It Works

1. User signs up / logs in — credentials are hashed and stored in SQLite
2. User searches by job title + location, or clicks "Use my location" to auto-detect their city via the browser's Geolocation API + OpenStreetMap reverse geocoding
3. The app queries the Adzuna API for that country/location — if no results, it automatically retries at a broader level (state, then country-wide)
4. Every search is logged to the user's history; any job can be saved to their dashboard for later

---

## 🔮 Roadmap
- [ ] Resume-to-job fit scoring (NLP-based match %)
- [ ] Email alerts for new matching jobs
- [ ] Pagination for large result sets
- [ ] Deploy to Render/Railway with a production-ready WSGI server

---

## 👤 Author

**R. Binny Hinn**
Computer Science Engineering (AI & ML) — Ponjesly College of Engineering, Anna University
[GitHub](https://github.com/binnyhinn) · [LinkedIn](https://www.linkedin.com/in/binny-hinn-4303873ba)

---

## 📄 License
This project is open source under the [MIT License](LICENSE).