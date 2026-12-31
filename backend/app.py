from flask_cors import CORS
from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import secrets
import re

from database import (
    init_db,
    get_db_connection,
    get_patient,
    get_medical_history,
    get_appointments,
    get_prescriptions,
    get_notifications
)


app = Flask(__name__)
CORS(app, supports_credentials=True)

# Session security
app.secret_key = secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# Initialize database
init_db()


# --------------------------------
# LOGIN REQUIRED DECORATOR
# --------------------------------

def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "patient_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# --------------------------------
# HOME
# --------------------------------

@app.route("/")
def home():
    if "patient_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# --------------------------------
# PATIENT REGISTRATION
# --------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        age = request.form.get("age", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        blood_group = request.form.get("blood_group", "").strip()
        emergency_contact = request.form.get(
            "emergency_contact", ""
        ).strip()
        hospital = request.form.get("hospital", "").strip()

        if not all([full_name, age, email, password]):
            flash("Please complete all required fields.", "danger")
            return redirect(url_for("register"))

        try:
            age = int(age)
            if age < 1 or age > 120:
                raise ValueError
        except ValueError:
            flash("Enter a valid age.", "danger")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect(url_for("register"))

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.", "danger")
            return redirect(url_for("register"))

        patient_code = "ONCO-" + secrets.token_hex(4).upper()
        password_hash = generate_password_hash(password)

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO patients
                (patient_code, full_name, age, phone, email,
                 password_hash, blood_group, emergency_contact, hospital)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                patient_code, full_name, age, phone, email,
                password_hash, blood_group,
                emergency_contact, hospital
            ))

            conn.commit()

            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))

        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                flash("This email is already registered.", "danger")
            else:
                flash("Registration failed. Please try again.", "danger")

        finally:
            conn.close()

    return render_template("register.html")


# --------------------------------
# PATIENT LOGIN
# --------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()

        try:
            patient = conn.execute("""
                SELECT id, email, password_hash
                FROM patients
                WHERE email = ?
            """, (email,)).fetchone()

        finally:
            conn.close()

        if patient and check_password_hash(
            patient["password_hash"], password
        ):
            session.clear()
            session["patient_id"] = patient["id"]

            flash("Welcome to OncoCare!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html")


# --------------------------------
# LOGOUT
# --------------------------------

@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("login"))


# --------------------------------
# DASHBOARD
# --------------------------------

@app.route("/dashboard")
@login_required
def dashboard():

    patient_id = session["patient_id"]

    patient = get_patient(patient_id)
    appointments = get_appointments(patient_id)
    notifications = get_notifications(patient_id)
    medical_history = get_medical_history(patient_id)

    return render_template(
        "dashboard.html",
        patient=patient,
        appointments=appointments,
        notifications=notifications,
        medical_history=medical_history
    )


# --------------------------------
# PATIENT PROFILE
# --------------------------------

@app.route("/profile")
@login_required
def profile():

    patient_id = session["patient_id"]

    patient = get_patient(patient_id)

    return render_template(
        "profile.html",
        patient=patient
    )


# --------------------------------
# MEDICAL HISTORY
# --------------------------------
@app.route("/api/patient", methods=["GET"])
@login_required
def api_patient():
    patient_id = session["patient_id"]
    patient = get_patient(patient_id)

    if patient is None:
        return jsonify({"error": "Patient not found"}), 404

    return jsonify(dict(patient)), 200


@app.route("/api/medical-history", methods=["GET"])
@login_required
def api_medical_history():
    patient_id = session["patient_id"]
    records = get_medical_history(patient_id)

    return jsonify({
        "medical_history": [dict(record) for record in records]
    }), 200
@app.route("/api/appointments", methods=["GET"])
@login_required
def api_appointments():
    patient_id = session["patient_id"]
    appointments = get_appointments(patient_id)

    return jsonify({
        "appointments": [dict(appointment) for appointment in appointments]
    }), 200
@app.route("/api/notifications", methods=["GET"])
@login_required
def api_notifications():
    patient_id = session["patient_id"]
    notifications = get_notifications(patient_id)

    return jsonify({
        "notifications": [dict(n) for n in notifications]
    }), 200


@app.route("/api/prescriptions", methods=["GET"])
@login_required
def api_prescriptions():
    patient_id = session["patient_id"]
    appointments = get_appointments(patient_id)

    prescriptions = []
    for appointment in appointments:
        records = get_prescriptions(appointment["id"])
        prescriptions.extend([dict(p) for p in records])

    return jsonify({
        "prescriptions": prescriptions
    }), 200
@app.route("/medical-history")
@login_required
def medical_history():

    patient_id = session["patient_id"]

    history = get_medical_history(patient_id)

    return render_template(
        "medical_history.html",
        history=history
    )


# --------------------------------
# BLUEPRINT INTEGRATION
# --------------------------------

# Appointment and AI teammates will provide these files.
# Import them after they are available.

try:
    from appointments import appointments_bp, notifications_bp

    app.register_blueprint(appointments_bp)
    app.register_blueprint(notifications_bp)

    print("Appointment and notification blueprints registered.")

except ImportError as error:
    print("Appointment modules not yet available:", error)


try:
    from ai_assistant import ai_bp

    app.register_blueprint(ai_bp)

    print("AI blueprint registered.")

except ImportError as error:
    print("AI module not yet available:", error)


# --------------------------------
# APPLICATION START
# --------------------------------

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
