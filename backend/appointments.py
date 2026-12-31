from flask import Blueprint, jsonify, session
from database import get_appointments, get_notifications, get_prescriptions

appointments_bp = Blueprint("appointments", __name__)
notifications_bp = Blueprint("notifications", __name__)


@appointments_bp.route("/api/appointments", methods=["GET"])
def api_appointments():
    patient_id = session.get("patient_id")
    if not patient_id:
        return jsonify({"error": "Login required"}), 401

    records = get_appointments(patient_id)
    return jsonify({"appointments": [dict(r) for r in records]})


@appointments_bp.route("/api/prescriptions", methods=["GET"])
def api_prescriptions():
    patient_id = session.get("patient_id")
    if not patient_id:
        return jsonify({"error": "Login required"}), 401

    appointments = get_appointments(patient_id)
    records = []

    for appointment in appointments:
        records.extend([
            dict(p) for p in get_prescriptions(appointment["id"])
        ])

    return jsonify({"prescriptions": records})


@notifications_bp.route("/api/notifications", methods=["GET"])
def api_notifications():
    patient_id = session.get("patient_id")
    if not patient_id:
        return jsonify({"error": "Login required"}), 401

    records = get_notifications(patient_id)
    return jsonify({"notifications": [dict(r) for r in records]})