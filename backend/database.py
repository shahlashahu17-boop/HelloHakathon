
import sqlite3
import os
from werkzeug.security import generate_password_hash


# Database paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "oncocare.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


# Database connection
def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Initialize database and insert demo data
def init_db():
    conn = get_db_connection()

    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            conn.executescript(file.read())

        conn.commit()
        print("Database tables created successfully!")

    finally:
        conn.close()

    seed_demo_data()


# Get patient information
def get_patient(patient_id):
    conn = get_db_connection()

    try:
        patient = conn.execute("""
            SELECT id, patient_code, full_name, age, phone,
                   email, blood_group, emergency_contact,
                   hospital, created_at
            FROM patients
            WHERE id = ?
        """, (patient_id,)).fetchone()

        return patient

    finally:
        conn.close()


# Get medical history
def get_medical_history(patient_id):
    conn = get_db_connection()

    try:
        history = conn.execute("""
            SELECT *
            FROM medical_history
            WHERE patient_id = ?
        """, (patient_id,)).fetchall()

        return history

    finally:
        conn.close()


# Get appointments
def get_appointments(patient_id):
    conn = get_db_connection()

    try:
        appointments = conn.execute("""
            SELECT *
            FROM appointments
            WHERE patient_id = ?
            ORDER BY appointment_date DESC
        """, (patient_id,)).fetchall()

        return appointments

    finally:
        conn.close()


# Get prescriptions
def get_prescriptions(appointment_id):
    conn = get_db_connection()

    try:
        prescriptions = conn.execute("""
            SELECT *
            FROM prescriptions
            WHERE appointment_id = ?
        """, (appointment_id,)).fetchall()

        return prescriptions

    finally:
        conn.close()


# Get notifications
def get_notifications(patient_id):
    conn = get_db_connection()

    try:
        notifications = conn.execute("""
            SELECT *
            FROM notifications
            WHERE patient_id = ?
            ORDER BY created_at DESC
        """, (patient_id,)).fetchall()

        return notifications

    finally:
        conn.close()


# Insert fictional demo data
def seed_demo_data():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        # Check whether demo patient already exists
        existing = cursor.execute("""
            SELECT id
            FROM patients
            WHERE email = ?
        """, ("demo@oncocare.test",)).fetchone()

        if existing:
            print("Demo patient already exists. Skipping insertion.")
            return

        # Insert demo patient
        cursor.execute("""
            INSERT INTO patients
            (patient_code, full_name, age, phone, email,
             password_hash, blood_group, emergency_contact, hospital)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            "ONCO-DEMO-001",
            "Ananya Nair",
            45,
            "9000000001",
            "demo@oncocare.test",
            generate_password_hash("Demo@12345"),
            "B+",
            "9000000002",
            "City Care Demo Hospital"
        ))

        patient_id = cursor.lastrowid

        # Insert fictional medical history
        cursor.execute("""
            INSERT INTO medical_history
            (patient_id, cancer_type, diagnosis_date,
             doctor_name, hospital, treatment_history,
             allergies, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            patient_id,
            "Demo oncology record",
            "2026-10-15",
            "Dr. Demo",
            "City Care Demo Hospital",
            "Sample historical treatment record",
            "No allergies recorded in this demo",
            "Fictional information for application testing."
        ))

        # Insert three appointments
        appointments = [
            (
                patient_id, "2026-11-10", "10:00",
                "Dr. Demo", "City Care Demo Hospital",
                "Follow-up", "Previous consultation sample",
                "Refer to fictional doctor-provided record",
                "2026-12-10", "Completed"
            ),
            (
                patient_id, "2026-12-10", "11:00",
                "Dr. Demo", "City Care Demo Hospital",
                "Review", "Previous review sample",
                "Refer to fictional doctor-provided record",
                "2027-01-05", "Completed"
            ),
            (
                patient_id, "2027-01-05", "09:30",
                "Dr. Demo", "City Care Demo Hospital",
                "Follow-up", "Upcoming appointment sample",
                "Details to be provided by the doctor",
                None, "Scheduled"
            )
        ]

        cursor.executemany("""
            INSERT INTO appointments
            (patient_id, appointment_date, appointment_time,
             doctor_name, hospital, appointment_type,
             consultation_summary, treatment_details,
             follow_up_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, appointments)

        # Get second appointment ID
        second_appointment = cursor.execute("""
            SELECT id
            FROM appointments
            WHERE patient_id = ?
            AND appointment_date = ?
        """, (patient_id, "2026-12-10")).fetchone()

        second_appointment_id = second_appointment["id"]

        # Insert fictional sample prescriptions
        prescriptions = [
            (
                second_appointment_id,
                "Demo medication A",
                "See fictional doctor record",
                "Sample only. Not a real prescription."
            ),
            (
                second_appointment_id,
                "Demo medication B",
                "See fictional doctor record",
                "Sample only. Not a real prescription."
            )
        ]

        cursor.executemany("""
            INSERT INTO prescriptions
            (appointment_id, medicine_name, dosage, instructions)
            VALUES (?, ?, ?, ?)
        """, prescriptions)

        # Insert three notifications
        notifications = [
            (
                patient_id,
                "Appointment reminder",
                "Your demo appointment is scheduled for 5 January 2027."
            ),
            (
                patient_id,
                "Medical record updated",
                "A fictional medical history record is available."
            ),
            (
                patient_id,
                "Welcome to OncoCare",
                "Your demo patient account has been created."
            )
        ]

        cursor.executemany("""
            INSERT INTO notifications
            (patient_id, title, message)
            VALUES (?, ?, ?)
        """, notifications)

        conn.commit()

        print("Demo patient inserted successfully!")
        print("Demo appointments inserted successfully!")
        print("Demo prescriptions inserted successfully!")
        print("Demo notifications inserted successfully!")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
