
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_code TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    age INTEGER NOT NULL CHECK(age > 0),
    phone TEXT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    blood_group TEXT,
    emergency_contact TEXT,
    hospital TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS medical_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    cancer_type TEXT,
    diagnosis_date TEXT,
    doctor_name TEXT,
    hospital TEXT,
    treatment_history TEXT,
    allergies TEXT,
    notes TEXT,
    FOREIGN KEY (patient_id)
        REFERENCES patients(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    doctor_name TEXT,
    hospital TEXT,
    appointment_type TEXT,
    consultation_summary TEXT,
    treatment_details TEXT,
    follow_up_date TEXT,
    status TEXT DEFAULT 'Scheduled',
    FOREIGN KEY (patient_id)
        REFERENCES patients(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS prescriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    appointment_id INTEGER NOT NULL,
    medicine_name TEXT NOT NULL,
    dosage TEXT,
    instructions TEXT,
    FOREIGN KEY (appointment_id)
        REFERENCES appointments(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_read INTEGER DEFAULT 0 CHECK(is_read IN (0, 1)),
    FOREIGN KEY (patient_id)
        REFERENCES patients(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_medical_patient
ON medical_history(patient_id);

CREATE INDEX IF NOT EXISTS idx_appointments_patient
ON appointments(patient_id);

CREATE INDEX IF NOT EXISTS idx_prescriptions_appointment
ON prescriptions(appointment_id);

CREATE INDEX IF NOT EXISTS idx_notifications_patient
ON notifications(patient_id);
