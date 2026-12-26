# rural-health-scanner-mvp
An offline-first mobile health tool designed for symptom screening and patient data logging in rural areas with limited connectivity
# 1. Clone the repository
git clone https://github.com/;ae926;/offline-first-rural-health-assistant.git
cd offline-first-rural-health-assistant

# 2. Follow local setup instructions for your target environment
# (Add Python/JS/DB setup commands here once source files are committed.)

# Create virtual environment
python3 -m venv venv

# Activate environment
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt

Offline-First Rural Health Assistant MVP — Python & SQLite Setup

Zero-dependency local symptom logging using Python sqlite3

Local database: rural_health.db (WAL mode enabled for reliable offline writes)

Tables: patients (id, full_name, age, village, created_at) and symptom_logs (id, patient_id, symptoms, severity, notes, recorded_at, synced)

Sync-ready: synced defaults to 0 so pending entries can be queried via get_unsynced_logs() once connectivity returns

Quick start:

python3 -m venv .venv

source .venv/bin/activate

python3 app.py
