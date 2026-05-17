# Clinical Data Warehouse

A Tkinter-based desktop application for managing clinical patient data, built for HI 741 Spring 2026.

## How to Run

```bash
python3 main.py
```

Ensure your working directory contains the `Data/` folder with the required CSV files before launching.

### Sample login credentials

| Username | Password  | Role       |
|----------|-----------|------------|
| alice    | pass123   | clinician  |
| nina     | pass201   | nurse      |
| dave     | pass000   | admin      |
| carol    | pass789   | management |

Use any credentials from `Data/credentials.csv` to log in.

## Requirements

Install dependencies using the provided environment file:

```bash
pip install -r requirements.txt
```

Or with conda:

```bash
conda install --file requirements.txt
```

Python 3.9 or higher is required. All other packages (tkinter, csv, os, datetime) are part of the Python standard library.

**Linux users:** If you see "No module named tkinter", install it with:
```bash
sudo apt install python3-tk      # Ubuntu/Debian
sudo dnf install python3-tkinter # Fedora
```

## Project Structure

```
project/
├── main.py              # Entry point — run this file
├── app.py               # Main Tkinter UI (ClinicalDataWarehouseApp)
├── auth_manager.py      # Login and role-based access control
├── data_manager.py      # CSV data loading, CRUD, statistics
├── usage_logger.py      # Audit logging to Output/usage_statistics.csv
├── models.py            # Data classes: Patient, Encounter, Note, Provider, Department, Procedure
├── user.py              # User dataclass
├── requirements.txt     # Python package dependencies
├── Data/                # Input CSV files (credentials, patients, encounters, notes, etc.)
├── Output/              # Generated output files (updated_patients.csv, usage_statistics.csv)
└── UML/                 # UML class diagram
```

## Data Folder Setup

The `Data/` folder must contain:
- `credentials.csv` — columns: username, password, role
- `patients.csv` — columns: patient_id, age, gender, bmi, a1c, bp_sys, bp_dia, smoking
- `encounters.csv` — columns: encounter_id, patient_id, provider_id, department_id, encounter_date, encounter_type
- `notes.csv` — columns: note_id, patient_id, encounter_id, note_date, note_type, note_text
- `providers.csv` — columns: provider_id, name, specialty, department_id
- `departments.csv` — columns: department_id, name, location
- `procedures.csv` — columns: procedure_id, encounter_id, patient_id, procedure_code, procedure_name, cost

To regenerate all data files from scratch, run:
```bash
cd Data
python3 data_generator.py
cd ..
python3 main.py
```

## User Roles and Actions

| Role       | Permitted Actions |
|------------|-------------------|
| clinician  | Add, remove, retrieve patient; count visits; view note; eligible patients |
| nurse      | Add, remove, retrieve patient; count visits; view note; eligible patients |
| admin      | Count visits; monitor provider workload |
| management | Generate key statistics; monitor department revenue |

## Output Files

- `Output/updated_patients.csv` — patient file updated after add/remove actions
- `Output/usage_statistics.csv` — log of every login and action performed, including failed login attempts

## Notes for Developers

- `main.py` is the only file meant to be run directly. All other `.py` files are modules imported by it.
- Role-based access is enforced in `auth_manager.py` via `ROLE_PERMISSIONS`.
- All CSV data is loaded at login time via `DataManager`. Changes are persisted immediately after each add/remove action.
