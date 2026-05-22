"""
AutoVault – Vehicle Marketplace with Value Depreciation Calculation
Flask Backend · MySQL Database · HTML5/CSS3/JS Frontend

FIX: All cursors now explicitly use MySQLdb.cursors.DictCursor so rows are
     always dicts (not tuples) regardless of Flask-MySQLdb version or OS.
"""

import os
from datetime import datetime
from functools import wraps

from flask import (Flask, render_template, request, redirect,
                   url_for, session, flash, jsonify)
from flask_mysqldb import MySQL
import MySQLdb.cursors
import bcrypt
from dotenv import load_dotenv

load_dotenv()

# ── App Setup ──────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "autovault-dev-secret-key-2025")

# ── MySQL Config ───────────────────────────────────────────────────────────────
app.config["MYSQL_HOST"]     = os.getenv("MYSQL_HOST", "localhost")
app.config["MYSQL_USER"]     = os.getenv("MYSQL_USER", "root")
app.config["MYSQL_PASSWORD"] = os.getenv("MYSQL_PASSWORD", "")
app.config["MYSQL_DB"]       = os.getenv("MYSQL_DB", "autovault")
# NOTE: Do NOT rely on MYSQL_CURSORCLASS config key — use get_cursor() helper

mysql = MySQL(app)
CURRENT_YEAR = datetime.now().year

# ── Import & Register Blueprints ──────────────────────────────────────────────
from vehicle_route import vehicle_bp
from admin_route import admin_bp
app.register_blueprint(vehicle_bp)
app.register_blueprint(admin_bp)


# ── DictCursor helper ──────────────────────────────────────────────────────────
def get_cursor():
    """Always returns a DictCursor — rows come back as dicts, never tuples."""
    return mysql.connection.cursor(MySQLdb.cursors.DictCursor)


# ── Database Migration ─────────────────────────────────────────────────────────
def migrate_schema():
    """Ensure database schema is up to date"""
    try:
        cur = get_cursor()
        
        # Migration 1: Add image_path column if it doesn't exist
        try:
            cur.execute("""
                ALTER TABLE vehicles ADD COLUMN image_path VARCHAR(255) AFTER emoji
            """)
            mysql.connection.commit()
            print("✓ Database migrated: image_path column added")
        except Exception as e:
            if "Duplicate column" not in str(e) and "already exists" not in str(e):
                raise
        
        # Migration 2: Create vehicle_images table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS vehicle_images (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                vehicle_id      INT NOT NULL,
                image_path      VARCHAR(255) NOT NULL,
                order_index     INT DEFAULT 0,
                is_cover_photo  TINYINT(1) DEFAULT 0,
                created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (vehicle_id) REFERENCES vehicles(id) ON DELETE CASCADE,
                INDEX idx_vehicle_id (vehicle_id),
                INDEX idx_cover_photo (is_cover_photo)
            )
        """)
        mysql.connection.commit()
        print("✓ Database migrated: vehicle_images table created")
        
        # Migration 3: Populate vehicle_images from existing image_path
        # Only migrate if vehicle_images is empty but vehicles have images
        cur.execute("SELECT COUNT(*) as count FROM vehicle_images")
        result = cur.fetchone()
        if result and result['count'] == 0:
            cur.execute("""
                INSERT INTO vehicle_images (vehicle_id, image_path, order_index, is_cover_photo)
                SELECT id, image_path, 0, 1 FROM vehicles WHERE image_path IS NOT NULL
            """)
            mysql.connection.commit()
            print("✓ Database migrated: existing images migrated to vehicle_images table")
            
    except Exception as e:
        print(f"Migration note: {e}")  # Log but don't fail
    finally:
        try:
            cur.close()
        except:
            pass

# Schedule migration to run on first request
@app.before_request
def run_migration():
    """Run database migration on first request"""
    if not hasattr(app, '_migration_done'):
        try:
            migrate_schema()
        except:
            pass  # If migration fails, continue anyway
        app._migration_done = True


# ── Depreciation Engine ────────────────────────────────────────────────────────
def calc_depreciation(orig_price, year, fuel_type, condition, mileage):
    age = CURRENT_YEAR - int(year)
    if age <= 0:
        return float(orig_price)

    dep = 0.15 + max(0, age - 1) * 0.10
    expected_km = age * 15000
    mileage = mileage or 0
    if mileage > expected_km:
        dep += min(0.05, (mileage - expected_km) / expected_km * 0.05)

    cond_adj = {"Excellent": -0.02, "Good": 0.0, "Fair": 0.05, "Poor": 0.10}
    dep += cond_adj.get(condition, 0.0)

    if fuel_type and fuel_type.lower() == "electric":
        dep += 0.03

    dep = min(dep, 0.80)
    return round(float(orig_price) * (1 - dep), 2)


def yearly_values(orig_price, year, fuel_type, condition, mileage):
    return [
        {"year": y, "value": calc_depreciation(orig_price, y, fuel_type, condition, mileage)}
        for y in range(int(year), CURRENT_YEAR + 6)
    ]


# ── Auth Decorator ─────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("signin"))
        return f(*args, **kwargs)
    return decorated


# ── Context Processor ──────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    return {"current_user": session.get("user_name"), "current_year": CURRENT_YEAR}


# ═══════════════════════════════════════════════════════════════════════════════
#  ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route("/")
def home():
    cur = get_cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM vehicles WHERE is_active = 1")
    row = cur.fetchone()
    cur.close()
    return render_template("home.html", listing_count=row["cnt"] if row else 0)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        fname   = request.form.get("first_name", "").strip()
        lname   = request.form.get("last_name",  "").strip()
        email   = request.form.get("email",      "").strip()
        subject = request.form.get("subject",    "").strip()
        message = request.form.get("message",    "").strip()
        if not (fname and email and message):
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("contact"))
        cur = get_cursor()
        cur.execute(
            "INSERT INTO contact_messages (first_name,last_name,email,subject,message) "
            "VALUES (%s,%s,%s,%s,%s)",
            (fname, lname, email, subject, message)
        )
        mysql.connection.commit()
        cur.close()
        flash("✉️ Message sent! We'll reply within 24 hours.", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html")


@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        name     = (request.form.get("user_name", "") or "Anonymous").strip()
        rating   = int(request.form.get("rating", 0) or 0)
        category = request.form.get("category", "General").strip()
        text     = request.form.get("feedback",  "").strip()
        if not text or rating < 1:
            flash("Please add a star rating and write your feedback.", "error")
            return redirect(url_for("feedback"))
        cur = get_cursor()
        cur.execute(
            "INSERT INTO feedback (user_name,rating,category,feedback) VALUES (%s,%s,%s,%s)",
            (name, rating, category, text)
        )
        mysql.connection.commit()
        cur.close()
        flash("🙏 Thank you for your feedback!", "success")
        return redirect(url_for("feedback"))

    cur = get_cursor()
    cur.execute("SELECT * FROM feedback ORDER BY created_at DESC")
    feedbacks = cur.fetchall()
    cur.close()
    return render_template("feedback.html", feedbacks=feedbacks)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect(url_for("home"))
    if request.method == "POST":
        fname = request.form.get("first_name", "").strip()
        lname = request.form.get("last_name",  "").strip()
        email = request.form.get("email",      "").strip().lower()
        phone = request.form.get("phone",      "").strip()
        pwd   = request.form.get("password",         "")
        pwd2  = request.form.get("confirm_password", "")
        if not (fname and lname and email and pwd):
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("signup"))
        if pwd != pwd2:
            flash("Passwords do not match.", "error")
            return redirect(url_for("signup"))
        if len(pwd) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for("signup"))
        cur = get_cursor()
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            flash("An account with this email already exists.", "error")
            cur.close()
            return redirect(url_for("signup"))
        hashed = bcrypt.hashpw(pwd.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cur.execute(
            "INSERT INTO users (first_name,last_name,email,phone,password) "
            "VALUES (%s,%s,%s,%s,%s)",
            (fname, lname, email, phone, hashed)
        )
        mysql.connection.commit()
        uid = cur.lastrowid
        cur.close()
        session["user_id"]    = uid
        session["user_name"]  = fname
        session["user_email"] = email
        flash(f"🎉 Welcome to AutoVault, {fname}!", "success")
        return redirect(url_for("home"))
    return render_template("signup.html")


@app.route("/signin", methods=["GET", "POST"])
def signin():
    if "user_id" in session:
        return redirect(url_for("home"))
    if request.method == "POST":
        email = request.form.get("email",    "").strip().lower()
        pwd   = request.form.get("password", "")
        cur = get_cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and bcrypt.checkpw(pwd.encode("utf-8"), user["password"].encode("utf-8")):
            session["user_id"]    = user["id"]
            session["user_name"]  = user["first_name"]
            session["user_email"] = user["email"]
            flash(f"👋 Welcome back, {user['first_name']}!", "success")
            return redirect(url_for("home"))
        flash("Invalid email or password.", "error")
        return redirect(url_for("signin"))
    return render_template("signin.html")


@app.route("/signout")
def signout():
    return render_template("signout.html")


@app.route("/signout/confirm", methods=["POST"])
def signout_confirm():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("home"))


@app.route("/marketplace")
def marketplace():
    brand = request.args.get("brand",     "").strip()
    fuel  = request.args.get("fuel",      "").strip()
    max_p = request.args.get("max_price", "").strip()
    max_a = request.args.get("max_age",   "").strip()
    cond  = request.args.get("condition", "").strip()

    query  = (
        "SELECT v.*, u.first_name AS seller_name, u.phone AS seller_phone, "
        "vi.image_path AS cover_image "
        "FROM vehicles v "
        "JOIN users u ON v.user_id = u.id "
        "LEFT JOIN vehicle_images vi ON v.id = vi.vehicle_id AND vi.is_cover_photo = 1 "
        "WHERE v.is_active = 1"
    )
    params = []
    if brand:
        query += " AND v.brand = %s";       params.append(brand)
    if fuel:
        query += " AND v.fuel_type = %s";   params.append(fuel)
    if cond:
        query += " AND v.`condition` = %s"; params.append(cond)
    if max_a and max_a.isdigit():
        query += " AND v.year >= %s";       params.append(CURRENT_YEAR - int(max_a))
    query += " ORDER BY v.created_at DESC"

    cur = get_cursor()
    cur.execute(query, params)
    rows = cur.fetchall()

    vehicles = []
    for v in rows:
        cur_val = calc_depreciation(
            v["orig_price"], v["year"], v["fuel_type"], v["condition"], v["mileage_km"]
        )
        ask     = float(v["ask_price"]) if v["ask_price"] else cur_val
        dep_pct = round((1 - cur_val / float(v["orig_price"])) * 100)
        if max_p and max_p.replace(".","").isdigit() and ask > float(max_p):
            continue
        v["cur_val"] = cur_val
        v["ask"]     = ask
        v["dep_pct"] = dep_pct
        v["ret_pct"] = 100 - dep_pct
        v["age"]     = CURRENT_YEAR - int(v["year"])
        vehicles.append(v)

    cur.execute("SELECT DISTINCT brand FROM vehicles WHERE is_active=1 ORDER BY brand")
    brands = [r["brand"] for r in cur.fetchall()]
    cur.close()

    return render_template("marketplace.html", vehicles=vehicles, brands=brands,
                           filters={"brand": brand, "fuel": fuel,
                                    "max_price": max_p, "max_age": max_a, "condition": cond})


@app.route("/vehicle/<int:vid>")
def vehicle_detail(vid):
    cur = get_cursor()
    cur.execute(
        "SELECT v.*, u.first_name AS seller_name, "
        "u.phone AS seller_phone, u.email AS seller_email "
        "FROM vehicles v JOIN users u ON v.user_id = u.id "
        "WHERE v.id = %s AND v.is_active = 1",
        (vid,)
    )
    v = cur.fetchone()
    
    # Fetch all images for this vehicle
    cur.execute(
        "SELECT image_path, order_index, is_cover_photo FROM vehicle_images "
        "WHERE vehicle_id = %s ORDER BY order_index ASC",
        (vid,)
    )
    images = cur.fetchall()
    
    cur.close()
    if not v:
        flash("Vehicle not found.", "error")
        return redirect(url_for("marketplace"))

    cur_val = calc_depreciation(v["orig_price"], v["year"], v["fuel_type"], v["condition"], v["mileage_km"])
    ask     = float(v["ask_price"]) if v["ask_price"] else cur_val
    dep_pct = round((1 - cur_val / float(v["orig_price"])) * 100)
    yearly  = yearly_values(v["orig_price"], v["year"], v["fuel_type"], v["condition"], v["mileage_km"])
    max_val = max(y["value"] for y in yearly) or 1

    return render_template("vehicle_detail.html", v=v, images=images, cur_val=cur_val, ask=ask,
                           dep_pct=dep_pct, ret_pct=100 - dep_pct,
                           age=CURRENT_YEAR - int(v["year"]),
                           yearly=yearly[:12], max_val=max_val)


@app.route("/list-vehicle", methods=["GET", "POST"])
@login_required
def list_vehicle():
    if request.method == "POST":
        brand = request.form.get("brand",       "").strip()
        model = request.form.get("model",       "").strip()
        year  = request.form.get("year",        "").strip()
        fuel  = request.form.get("fuel_type",   "Petrol")
        mil   = int(request.form.get("mileage", 0) or 0)
        cond  = request.form.get("condition",   "Good")
        orig  = float(request.form.get("orig_price", 0) or 0)
        ask   = float(request.form.get("ask_price",  0) or 0)
        emoji = request.form.get("emoji",       "🚗")
        loc   = request.form.get("location",    "").strip()
        desc  = request.form.get("description", "").strip()
        if not (brand and model and year and orig):
            flash("Please fill in Brand, Model, Year and Original Price.", "error")
            return redirect(url_for("list_vehicle"))
        cur = get_cursor()
        cur.execute(
            "INSERT INTO vehicles (user_id,brand,model,year,fuel_type,mileage_km,`condition`,"
            "orig_price,ask_price,emoji,location,description) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
            (session["user_id"], brand, model, year, fuel, mil, cond, orig, ask, emoji, loc, desc)
        )
        mysql.connection.commit()
        cur.close()
        flash("🚀 Your listing is live!", "success")
        return redirect(url_for("marketplace"))
    return render_template("list_vehicle.html")


@app.route("/vehicle/<int:vid>/delete", methods=["POST"])
@login_required
def delete_vehicle(vid):
    cur = get_cursor()
    cur.execute("UPDATE vehicles SET is_active=0 WHERE id=%s AND user_id=%s",
                (vid, session["user_id"]))
    mysql.connection.commit()
    cur.close()
    flash("Listing removed.", "success")
    return redirect(url_for("marketplace"))


@app.route("/calculator", methods=["GET", "POST"])
def calculator():
    result = None
    if request.method == "POST":
        orig = float(request.form.get("orig_price", 0) or 0)
        year = int(request.form.get("year", CURRENT_YEAR) or CURRENT_YEAR)
        fuel = request.form.get("fuel_type", "Petrol")
        cond = request.form.get("condition", "Good")
        mil  = int(request.form.get("mileage", 0) or 0)
        if orig and year:
            cur_v  = calc_depreciation(orig, year, fuel, cond, mil)
            dep    = orig - cur_v
            age    = CURRENT_YEAR - year
            yearly = yearly_values(orig, year, fuel, cond, mil)[:12]
            max_v  = max(y["value"] for y in yearly) or 1
            result = {"orig": orig, "cur_val": cur_v, "dep_amt": dep,
                      "dep_pct": round(dep / orig * 100) if orig else 0,
                      "age": age, "annual_loss": round(dep / max(1, age)),
                      "yearly": yearly, "max_val": max_v, "fuel": fuel, "cond": cond, "mil": mil}
    return render_template("calculator.html", result=result)


@app.route("/api/depreciation")
def api_depreciation():
    try:
        orig  = float(request.args.get("orig_price", 0))
        year  = int(request.args.get("year", CURRENT_YEAR))
        fuel  = request.args.get("fuel_type", "Petrol")
        cond  = request.args.get("condition", "Good")
        mil   = int(request.args.get("mileage", 0))
        cur_v = calc_depreciation(orig, year, fuel, cond, mil)
        dep   = orig - cur_v
        return jsonify({"cur_val": cur_v,
                        "dep_pct": round(dep / orig * 100) if orig else 0,
                        "dep_amt": round(dep),
                        "yearly":  yearly_values(orig, year, fuel, cond, mil)[:12]})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/my-listings")
@login_required
def my_listings():
    cur = get_cursor()
    cur.execute(
        "SELECT v.*, vi.image_path AS cover_image "
        "FROM vehicles v "
        "LEFT JOIN vehicle_images vi ON v.id = vi.vehicle_id AND vi.is_cover_photo = 1 "
        "WHERE v.user_id=%s AND v.is_active=1 "
        "ORDER BY v.created_at DESC",
        (session["user_id"],)
    )
    rows = cur.fetchall()
    cur.close()
    vehicles = []
    for v in rows:
        cv = calc_depreciation(v["orig_price"], v["year"], v["fuel_type"], v["condition"], v["mileage_km"])
        v["cur_val"] = cv
        v["dep_pct"] = round((1 - cv / float(v["orig_price"])) * 100)
        v["age"]     = CURRENT_YEAR - int(v["year"])
        vehicles.append(v)
    return render_template("my_listings.html", vehicles=vehicles)


if __name__ == "__main__":
    app.run(debug=True, port=5000)






