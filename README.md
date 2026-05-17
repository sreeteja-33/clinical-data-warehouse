# 🏥 Clinical Data Warehouse

> A role-based desktop application for hospital staff to manage patient records, clinical notes, encounters, and analytics — built with Python and Tkinter.

**Course:** HI 741 — Health Informatics | Spring 2026 | University of Wisconsin–Milwaukee

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Launch the application
python3 main.py
```

The login window will appear. Use any credentials below to get started.

### 🔑 Login Credentials

| Username | Password  | Role       | Access Level |
|----------|-----------|------------|--------------|
| alice    | pass123   | Clinician  | Full patient access |
| brandon  | pass124   | Clinician  | Full patient access |
| carmen   | pass125   | Clinician  | Full patient access |
| nina     | pass201   | Nurse      | Full patient access |
| omar     | pass202   | Nurse      | Full patient access |
| paige    | pass203   | Nurse      | Full patient access |
| dave     | pass000   | Admin      | Non-PHI operations only |
| erin     | admin456  | Admin      | Non-PHI operations only |
| frank    | admin789  | Admin      | Non-PHI operations only |
| carol    | pass789   | Management | Statistics and revenue only |
| mia      | mgmt456   | Management | Statistics and revenue only |
| sam      | mgmt789   | Management | Statistics and revenue only |

---

## 📋 Features

### Role-Based Access Control

The application enforces strict role-based permissions. Each user only sees actions permitted for their role.

| Feature | Clinician | Nurse | Admin | Management |
|---------|:---------:|:-----:|:-----:|:----------:|
| Add Patient | ✅ | ✅ | — | — |
| Remove Patient | ✅ | ✅ | — | — |
| Retrieve Patient | ✅ | ✅ | — | — |
| Count Visits | ✅ | ✅ | ✅ | — |
| View Clinical Note | ✅ | ✅ | — | — |
| Identify Eligible Patients | ✅ | ✅ | — | — |
| Monitor Provider Workload | — | — | ✅ | — |
| Generate Key Statistics | — | — | — | ✅ |
| Monitor Department Revenue | — | — | — | ✅ |

### 9 Core Actions

1. **Add Patient** — Enter patient demographics. If the patient already exists, prompts for a new visit date and creates an encounter record.
2. **Remove Patient** — Remove a patient and all associated encounters, notes, and procedures. Confirmation required.
3. **Retrieve Patient** — Look up a patient by ID. Displays demographics and most recent visit details.
4. **Count Visits** — Enter a date to see total visits. Supports breakdown by patient or by department.
5. **View Clinical Note** — Enter a patient ID and date to read clinical notes from that visit.
6. **Identify Eligible Patients** — Filter patients by age, gender, BMI, A1C, and smoking status for clinical study eligibility.
7. **Generate Key Statistics** — Displays 4 charts: age distribution, gender breakdown, encounter types, and BMI distribution.
8. **Monitor Revenue** — Shows total procedure costs grouped by department in a sortable table.
9. **Monitor Workload** — Ranks providers by number of encounters handled.

### Additional Features

- Sidebar navigation with user info and role display
- Welcome dashboard with live patient, encounter, and note counts
- Usage logging for every action including failed login attempts
- Automatic patient file updates on add/remove operations
- Dropdown selectors for categorical fields (gender, smoking status)

---

## 🗂️ Project Structure

```
clinical-data-warehouse/
│
├── main.py                 # Entry point — run this file
├── app.py                  # Main Tkinter UI (ClinicalDataWarehouseApp class)
├── auth_manager.py         # Login validation and role-based permissions
├── data_manager.py         # CSV data loading, CRUD operations, statistics
├── models.py               # Data model classes (Patient, Encounter, Note, etc.)
├── user.py                 # User class for authenticated sessions
├── usage_logger.py         # Audit trail — logs all actions to CSV
├── requirements.txt        # Python package dependencies
├── .gitignore              # Git ignore rules
│
├── Data/                   # Input data files
│   ├── credentials.csv     # Username, password, role
│   ├── patients.csv        # Patient demographics and clinical data
│   ├── encounters.csv      # Visit records
│   ├── notes.csv           # Clinical notes
│   ├── providers.csv       # Healthcare providers
│   ├── departments.csv     # Hospital departments
│   ├── procedures.csv      # Procedures with costs
│   └── data_generator.py   # Script to regenerate all sample data
│
├── Output/                 # Generated output files
│   ├── updated_patients.csv    # Patient file after add/remove actions
│   └── usage_statistics.csv    # Log of all logins and actions
│
└── UML/                    # Design documentation
    └── UML_diagram.png     # Class diagram (created with draw.io)
```

---

## 🧱 Architecture

The application follows a clean separation of concerns:

| Class | File | Responsibility |
|-------|------|----------------|
| `ClinicalDataWarehouseApp` | app.py | UI layer — login screen, sidebar dashboard, all 9 action screens |
| `AuthManager` | auth_manager.py | Authentication — loads credentials, validates login, enforces role permissions |
| `DataManager` | data_manager.py | Data layer — loads all CSVs, handles CRUD, computes statistics |
| `UsageLogger` | usage_logger.py | Audit layer — writes timestamped events to usage CSV |
| `User` | user.py | Session model — stores username, role, login time |
| `Patient` | models.py | Patient demographics, encounters list, eligibility checks |
| `Encounter` | models.py | Clinical visit with provider, department, date, type |
| `Note` | models.py | Clinical note linked to a patient and encounter |
| `Provider` | models.py | Healthcare provider with specialty and encounter tracking |
| `Department` | models.py | Hospital department with encounter and revenue tracking |
| `Procedure` | models.py | Medical procedure with cost, linked to an encounter |

---

## 💾 Data Files

### Input Files (Data/)

| File | Records | Description |
|------|---------|-------------|
| credentials.csv | 12 | Login credentials for all user roles |
| patients.csv | 200 | Patient demographics (age, gender, BMI, A1C, BP, smoking) |
| encounters.csv | 400 | Clinical visits with dates, types, providers, departments |
| notes.csv | 350 | Clinical notes linked to encounters |
| providers.csv | 20 | Healthcare providers with specialties |
| departments.csv | 4 | Cardiology, Primary Care, Endocrinology, Pulmonology |
| procedures.csv | 250 | Medical procedures with costs |

### Regenerating Data

To create a fresh dataset:

```bash
cd Data
python3 data_generator.py
cd ..
```

This generates all 7 CSV files with randomized but realistic clinical data.

### Output Files (Output/)

| File | Description |
|------|-------------|
| updated_patients.csv | Patient records reflecting all add/remove changes |
| usage_statistics.csv | Audit log: timestamp, username, role, action, details |

The usage log captures successful logins, failed login attempts, and every action performed by each user.

---

## ⚙️ Requirements

- **Python** 3.9 or higher
- **matplotlib** (for statistical charts)
- **tkinter** (included with Python on macOS and Windows)

```bash
pip install -r requirements.txt
```

**Linux users** — if tkinter is not installed:

```bash
sudo apt install python3-tk        # Ubuntu / Debian
sudo dnf install python3-tkinter   # Fedora
```

---

## 📊 UML Class Diagram

The UML class diagram is located at `UML/UML_diagram.png` and was created using [draw.io](https://diagrams.net). It shows all 11 classes, their attributes, methods, and relationships.

---

## 🔒 Security Notes

- Passwords are stored in plain text in `credentials.csv` (as required by the project specification).
- Role-based access is enforced at the application level — users cannot access actions outside their role.
- All login attempts (successful and failed) are recorded in the usage statistics file.
- Admin and Management roles cannot access any patient health information (PHI).

---

## 📝 Notes for Developers

- `main.py` is the only file meant to be executed directly. All other `.py` files are modules.
- Role permissions are defined in `auth_manager.py` via the `ROLE_PERMISSIONS` dictionary.
- CSV data is loaded into memory after successful login. Changes from add/remove operations are persisted immediately to disk.
- The application uses relative file paths (`Data/`, `Output/`) — always run from the project root directory.
