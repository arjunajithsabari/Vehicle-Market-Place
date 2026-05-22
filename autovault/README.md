# AutoVault – Vehicle Marketplace with Value Depreciation Calculation

**BCA Final Year Project · Bengaluru North University · 2025–26**
**Student:** Arjun Ajith (U19BU23S0103)
**Guide:** Ms. Swetha E · Koshys Institute of Management Studies, Bengaluru

---

## Tech Stack

| Layer      | Technology               |
|------------|--------------------------|
| Front-end  | HTML5, CSS3, JavaScript  |
| Back-end   | Python 3.x + Flask 3.x   |
| Database   | MySQL 8.x                |
| ORM/DB     | Flask-MySQLdb            |
| Auth       | bcrypt password hashing  |
| Templating | Jinja2 (Flask built-in)  |

---

## Project Structure

```
autovault/
├── app.py                  ← Flask application (routes, logic, depreciation engine)
├── requirements.txt        ← Python dependencies
├── schema.sql              ← MySQL database schema + seed data
├── .env.example            ← Environment variable template
├── README.md               ← This file
│
├── templates/              ← Jinja2 HTML templates
│   ├── base.html           ← Base layout (navbar, flash messages, footer)
│   ├── home.html           ← Home / landing page
│   ├── marketplace.html    ← Vehicle listings with filters
│   ├── vehicle_detail.html ← Individual vehicle page with depreciation chart
│   ├── list_vehicle.html   ← List / sell a vehicle (login required)
│   ├── my_listings.html    ← User's own listings (login required)
│   ├── calculator.html     ← Standalone depreciation calculator
│   ├── about.html          ← About page
│   ├── contact.html        ← Contact form
│   ├── feedback.html       ← Feedback & ratings
│   ├── signin.html         ← Sign in page
│   ├── signup.html         ← Sign up / registration page
│   └── signout.html        ← Sign out confirmation page
│
└── static/
    ├── css/
    │   └── style.css       ← Complete stylesheet (dark theme, responsive)
    └── js/
        └── main.js         ← Navbar scroll, mobile menu, live preview, AJAX
```

---

## Setup Instructions

### 1. Prerequisites

- Python 3.10+
- MySQL 8.x (running locally or via XAMPP)
- pip

---

### 2. Clone / Extract the Project

```bash
cd /path/to/your/projects
# Extract the zip or place the autovault/ folder here
cd autovault
```

---

### 3. Create a Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

---

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 5. Set Up the MySQL Database

Open MySQL (via XAMPP phpMyAdmin, MySQL Workbench, or CLI):

```sql
-- In MySQL CLI or phpMyAdmin SQL tab:
source /path/to/autovault/schema.sql
```

Or via command line:

```bash
mysql -u root -p < schema.sql
```

This will:
- Create the `autovault` database
- Create all tables (users, vehicles, contact_messages, feedback, watchlist)
- Insert 8 sample vehicle listings
- Insert 3 sample feedbacks
- Create a demo user account

---

### 6. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your MySQL credentials:

```
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-random-secret-key-here

MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password_here
MYSQL_DB=autovault
```

> **Note:** If your MySQL has no root password (default XAMPP), leave `MYSQL_PASSWORD=` blank.

---

### 7. Run the Application

```bash
flask run
```

Or:

```bash
python app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

---

## Demo Account

| Field    | Value                |
|----------|----------------------|
| Email    | demo@autovault.in    |
| Password | demo1234             |

---

## Pages & Routes

| URL                        | Page                        | Auth Required |
|----------------------------|-----------------------------|---------------|
| `/`                        | Home / Landing Page         | No            |
| `/marketplace`             | Vehicle Listings            | No            |
| `/vehicle/<id>`            | Vehicle Detail + Chart      | No            |
| `/calculator`              | Depreciation Calculator     | No            |
| `/about`                   | About Page                  | No            |
| `/contact`                 | Contact Form                | No            |
| `/feedback`                | Feedback & Ratings          | No            |
| `/signup`                  | User Registration           | No            |
| `/signin`                  | User Login                  | No            |
| `/signout`                 | Sign Out Confirmation       | No            |
| `/list-vehicle`            | List a Vehicle              | ✅ Yes        |
| `/my-listings`             | View Your Listings          | ✅ Yes        |
| `/vehicle/<id>/delete`     | Remove a Listing            | ✅ Yes        |
| `/api/depreciation`        | AJAX Depreciation API       | No            |

---

## Depreciation Formula

```
Depreciation % = Base Rate + Mileage Penalty + Condition Adj + Fuel Adj

Base Rate:
  Year 1    → 15%
  Year 2+   → +10% per year

Mileage Penalty (if mileage > age × 15,000 km):
  → up to +5%

Condition Adjustment:
  Excellent → −2%
  Good      →  0%
  Fair      → +5%
  Poor      → +10%

Fuel Adjustment:
  Electric  → +3%

Maximum depreciation cap: 80% (minimum 20% residual value)

Current Value = Original Price × (1 − Depreciation %)
```

---

## Database Tables

| Table              | Purpose                              |
|--------------------|--------------------------------------|
| `users`            | Registered accounts (bcrypt hashed)  |
| `vehicles`         | Vehicle listings                     |
| `contact_messages` | Messages from the contact form       |
| `feedback`         | User ratings and feedback            |
| `watchlist`        | Saved/favourited vehicles (per user) |

---

## Security Features

- Passwords hashed with **bcrypt** (cost factor 12)
- Flask **session-based** authentication
- Server-side form validation on all POST routes
- SQL queries use **parameterised statements** (no raw string interpolation)
- `@login_required` decorator protects sensitive routes

---

## Common Issues

**MySQL connection refused**
→ Make sure MySQL is running (`sudo service mysql start` or start XAMPP)

**ModuleNotFoundError: flask_mysqldb**
→ Run `pip install Flask-MySQLdb`

**`schema.sql` import error**
→ Run MySQL as root: `mysql -u root -p < schema.sql`

**Port 5000 already in use**
→ Run with: `flask run --port 5001`

---

*Submitted in partial fulfilment of the requirement of Bachelor of Computer Applications Degree of Bengaluru North University.*
