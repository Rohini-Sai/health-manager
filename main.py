import csv
import io
import os
import secrets
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    Response,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)

from authentication import authenticate_user, register_user
from database import (
    add_activity_log,
    add_food_log,
    add_medicine_reminder,
    add_sleep_log,
    add_steps,
    add_water_log,
    get_activity_history,
    get_due_medicine_reminders,
    get_food_history,
    get_last_seven_days_steps,
    get_medicine_history,
    get_sleep_history,
    get_today_activity_total,
    get_today_food_logs,
    get_today_sleep_logs,
    get_today_steps,
    get_today_water_logs,
    get_today_water_total,
    initialize_database,
    mark_medicine_reminder_notified,
    reset_today_steps,
)

BASE_DIR = Path(__file__).resolve().parent
ALLOWED_MEDIA = {"wellness_banner.png", "wellness_bottom.png"}
MEAL_TYPES = ["Breakfast", "Lunch", "Dinner", "Snack"]

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("SESSION_COOKIE_SECURE") == "1"

initialize_database()


def get_csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


def validate_csrf():
    expected = session.get("csrf_token")
    supplied = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    if not expected or not supplied or not secrets.compare_digest(expected, supplied):
        abort(400, description="Invalid or missing CSRF token.")


@app.context_processor
def inject_globals():
    return {
        "current_user": session.get("user"),
        "csrf_token": get_csrf_token,
        "current_date": datetime.now().strftime("%A, %d %B %Y"),
    }


@app.template_filter("duration")
def format_duration(minutes):
    minutes = int(minutes or 0)
    return f"{minutes // 60} hours {minutes % 60} minutes"


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required."}), 401
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def current_user_id():
    return session["user"]["id"]


def parse_step_amount(raw_value):
    try:
        amount = int(str(raw_value).strip())
        if not 1 <= amount <= 100000:
            raise ValueError
        return amount
    except (TypeError, ValueError):
        return None


# MEDIA ASSETS
@app.route("/media/<path:filename>")
def media_asset(filename):
    if filename not in ALLOWED_MEDIA:
        abort(404)
    return send_from_directory(BASE_DIR, filename)


# AUTHENTICATION
@app.route("/login", methods=["GET", "POST"])
def login():
    if "user" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        validate_csrf()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = authenticate_user(username, password)
        if user:
            session.clear()
            session["user"] = user
            session["csrf_token"] = secrets.token_hex(16)
            return redirect(url_for("dashboard"))
        flash("Incorrect username or password.", "error")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        validate_csrf()
        full_name = request.form.get("full_name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        success, message = register_user(full_name, username, password)
        if success:
            flash(message, "success")
            return redirect(url_for("login"))
        flash(message, "error")

    return render_template("register.html")


@app.route("/logout", methods=["POST"])
def logout():
    validate_csrf()
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("login"))


# DASHBOARD
@app.route("/")
@login_required
def dashboard():
    user_id = current_user_id()
    water_logs = get_today_water_logs(user_id)
    water_total = get_today_water_total(user_id)
    sleep_logs = get_today_sleep_logs(user_id)
    sleep_minutes = sum(item["duration_minutes"] for item in sleep_logs)
    activity_minutes = get_today_activity_total(user_id)
    food_logs = get_today_food_logs(user_id)
    medicine_count = len(get_medicine_history(user_id))
    today_steps = get_today_steps(user_id)

    return render_template(
        "dashboard.html",
        active_page="dashboard",
        water_total=water_total,
        water_entries=len(water_logs),
        sleep_minutes=sleep_minutes,
        sleep_entries=len(sleep_logs),
        activity_minutes=activity_minutes,
        food_count=len(food_logs),
        medicine_count=medicine_count,
        today_steps=today_steps,
    )


# STEP COUNTER
@app.route("/steps")
@login_required
def step_counter():
    user_id = current_user_id()
    today_steps = get_today_steps(user_id)
    weekly_steps = [
        {"day": day, "steps": steps}
        for day, steps in get_last_seven_days_steps(user_id)
    ]
    return render_template(
        "steps.html",
        active_page="steps",
        today_steps=today_steps,
        weekly_steps=weekly_steps,
    )


@app.route("/api/steps/add", methods=["POST"])
@login_required
def api_add_steps():
    validate_csrf()
    payload = request.get_json(silent=True) or request.form
    amount = parse_step_amount(payload.get("amount"))
    if amount is None:
        return jsonify(
            {"ok": False, "error": "Enter a whole number between 1 and 100000."}
        ), 400

    user_id = current_user_id()
    add_steps(user_id, amount)
    weekly = [
        {"day": day, "steps": steps}
        for day, steps in get_last_seven_days_steps(user_id)
    ]
    return jsonify(
        {
            "ok": True,
            "today_steps": get_today_steps(user_id),
            "weekly_steps": weekly,
        }
    )


@app.route("/api/steps/reset", methods=["POST"])
@login_required
def api_reset_steps():
    validate_csrf()
    user_id = current_user_id()
    reset_today_steps(user_id)
    weekly = [
        {"day": day, "steps": steps}
        for day, steps in get_last_seven_days_steps(user_id)
    ]
    return jsonify(
        {
            "ok": True,
            "today_steps": get_today_steps(user_id),
            "weekly_steps": weekly,
        }
    )


# WATER TRACKER
@app.route("/water", methods=["GET", "POST"])
@login_required
def water_tracker():
    user_id = current_user_id()
    if request.method == "POST":
        validate_csrf()
        try:
            amount = int(request.form.get("amount_ml", "").strip())
            if not 1 <= amount <= 5000:
                raise ValueError
        except ValueError:
            flash("Enter a whole number from 1 to 5000 ml.", "error")
        else:
            add_water_log(user_id, amount)
            flash(f"{amount} ml recorded successfully!", "success")
            return redirect(url_for("water_tracker"))

    return render_template(
        "water.html",
        active_page="water",
        total=get_today_water_total(user_id),
        logs=get_today_water_logs(user_id),
    )


# SLEEP TRACKER
@app.route("/sleep", methods=["GET", "POST"])
@login_required
def sleep_tracker():
    user_id = current_user_id()
    if request.method == "POST":
        validate_csrf()
        try:
            hours = int(request.form.get("hours", "").strip() or "0")
            minutes = int(request.form.get("minutes", "").strip() or "0")
            total = hours * 60 + minutes
            if hours < 0 or hours > 24 or minutes < 0 or minutes > 59:
                raise ValueError
            if total <= 0 or total > 1440:
                raise ValueError
        except ValueError:
            flash("Enter valid hours (0–24) and minutes (0–59).", "error")
        else:
            add_sleep_log(user_id, total)
            flash("Sleep record saved successfully!", "success")
            return redirect(url_for("sleep_tracker"))

    today_logs = get_today_sleep_logs(user_id)
    return render_template(
        "sleep.html",
        active_page="sleep",
        today_total=sum(item["duration_minutes"] for item in today_logs),
        history=get_sleep_history(user_id),
    )


# ACTIVITY TRACKER
@app.route("/activity", methods=["GET", "POST"])
@login_required
def activity_tracker():
    user_id = current_user_id()
    if request.method == "POST":
        validate_csrf()
        name = request.form.get("activity_name", "").strip()
        duration_text = request.form.get("duration_minutes", "").strip()
        notes = request.form.get("notes", "").strip()

        if not name:
            flash("Enter an activity name.", "error")
        else:
            try:
                duration = int(duration_text)
                if not 1 <= duration <= 1440:
                    raise ValueError
            except ValueError:
                flash("Enter a whole number of minutes from 1 to 1440.", "error")
            else:
                add_activity_log(user_id, name, duration, notes)
                flash("Activity recorded successfully!", "success")
                return redirect(url_for("activity_tracker"))

    return render_template(
        "activity.html",
        active_page="activity",
        total=get_today_activity_total(user_id),
        history=get_activity_history(user_id),
    )


# FOOD JOURNAL
@app.route("/food", methods=["GET", "POST"])
@login_required
def food_journal():
    user_id = current_user_id()
    if request.method == "POST":
        validate_csrf()
        food_name = request.form.get("food_name", "").strip()
        meal_type = request.form.get("meal_type", "Breakfast").strip()
        notes = request.form.get("notes", "").strip()

        if not food_name:
            flash("Please enter a food name.", "error")
        elif meal_type not in MEAL_TYPES:
            flash("Please select a valid meal type.", "error")
        else:
            add_food_log(user_id, food_name, meal_type, notes)
            flash("Food entry saved successfully!", "success")
            return redirect(url_for("food_journal"))

    return render_template(
        "food.html",
        active_page="food",
        meal_types=MEAL_TYPES,
        today_count=len(get_today_food_logs(user_id)),
        history=get_food_history(user_id),
    )


# MEDICINE REMINDERS
@app.route("/medicine", methods=["GET", "POST"])
@login_required
def medicine():
    user_id = current_user_id()
    if request.method == "POST":
        validate_csrf()
        name = request.form.get("medicine_name", "").strip()
        dosage = request.form.get("dosage_text", "").strip()
        reminder_raw = request.form.get("reminder_at", "").strip()
        reminder_at = reminder_raw.replace("T", " ")[:16]
        notes = request.form.get("notes", "").strip()

        if not name:
            flash("Enter a medicine name.", "error")
        else:
            try:
                datetime.strptime(reminder_at, "%Y-%m-%d %H:%M")
            except ValueError:
                flash(
                    "Enter date and time as YYYY-MM-DD HH:MM (example: 2026-12-10 18:30).",
                    "error",
                )
            else:
                add_medicine_reminder(user_id, name, dosage, reminder_at, notes)
                flash(
                    "Your reminder has been saved. Keep this page open in your browser for its alert.",
                    "success",
                )
                return redirect(url_for("medicine"))

    return render_template(
        "medicine.html",
        active_page="medicine",
        history=get_medicine_history(user_id),
        default_time=datetime.now().strftime("%Y-%m-%dT%H:%M"),
    )


@app.route("/api/reminders/due")
@login_required
def api_due_reminders():
    due = get_due_medicine_reminders(current_user_id())
    items = []
    for item in due:
        mark_medicine_reminder_notified(item["id"])
        items.append(
            {
                "id": item["id"],
                "medicine_name": item["medicine_name"],
                "dosage_text": item["dosage_text"] or "",
                "reminder_at": item["reminder_at"],
            }
        )
    return jsonify({"due": items})


# HEALTH REPORTS
@app.route("/reports")
@login_required
def health_reports():
    user_id = current_user_id()
    water_total = get_today_water_total(user_id)
    sleep_today = get_today_sleep_logs(user_id)
    sleep_total = sum(row["duration_minutes"] for row in sleep_today)
    activity_total = get_today_activity_total(user_id)
    food_today = get_today_food_logs(user_id)
    medicine_history = get_medicine_history(user_id)
    activity_history = get_activity_history(user_id)
    sleep_history = get_sleep_history(user_id)
    steps_today = get_today_steps(user_id)

    summary_items = [
        ("Water recorded today", f"{water_total:,} ml"),
        (
            "Sleep recorded today",
            format_duration(sleep_total) if sleep_total else "No entry",
        ),
        ("Activity recorded today", f"{activity_total} minutes"),
        ("Steps recorded today", f"{steps_today:,} steps"),
        ("Food entries today", str(len(food_today))),
        ("Medicine reminders saved", str(len(medicine_history))),
    ]

    return render_template(
        "reports.html",
        active_page="reports",
        summary_items=summary_items,
        recent_activities=activity_history[:5],
        recent_sleep=sleep_history[:5],
        food_today=food_today,
    )


@app.route("/reports/export")
@login_required
def export_health_report():
    user_id = current_user_id()
    rows = []
    for item in get_activity_history(user_id):
        rows.append(
            [
                "Activity",
                item["activity_name"],
                item["duration_minutes"],
                item["logged_at"],
                item["notes"] or "",
            ]
        )
    for item in get_sleep_history(user_id):
        rows.append(
            ["Sleep", "Sleep record", item["duration_minutes"], item["logged_at"], ""]
        )
    for item in get_food_history(user_id):
        rows.append(
            [
                "Food",
                item["food_name"],
                item["meal_type"],
                item["logged_at"],
                item["notes"] or "",
            ]
        )
    for item in get_medicine_history(user_id):
        rows.append(
            [
                "Medicine reminder",
                item["medicine_name"],
                item["dosage_text"] or "",
                item["reminder_at"],
                item["notes"] or "",
            ]
        )
    rows.append(
        [
            "Steps",
            "Daily step count",
            get_today_steps(user_id),
            datetime.now().strftime("%Y-%m-%d"),
            "Manually entered",
        ]
    )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        ["Record Type", "Name", "Value / Details", "Date / Time", "Notes"]
    )
    writer.writerows(rows)

    csv_bytes = ("\ufeff" + buffer.getvalue()).encode("utf-8")
    return Response(
        csv_bytes,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=health_report.csv"},
    )


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    print(f"Wellnest Personal Health Manager running at http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
