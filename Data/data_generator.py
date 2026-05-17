"""
data_generator.py
-----------------
Generates synthetic CSV data files for the Clinical Data Warehouse.
Run this script once from inside the Data/ folder to regenerate all data.

Usage:
    cd Data
    python3 data_generator.py
"""

import csv
import random
from datetime import datetime, timedelta

NUM_PATIENTS   = 200
NUM_PROVIDERS  = 20
NUM_ENCOUNTERS = 400
NUM_PROCEDURES = 250
NUM_NOTES      = 350

random.seed(42)


def generate_credentials():
    rows = [
        ["alice",   "pass123",  "clinician"],
        ["brandon", "pass124",  "clinician"],
        ["carmen",  "pass125",  "clinician"],
        ["nina",    "pass201",  "nurse"],
        ["omar",    "pass202",  "nurse"],
        ["paige",   "pass203",  "nurse"],
        ["dave",    "pass000",  "admin"],
        ["erin",    "admin456", "admin"],
        ["frank",   "admin789", "admin"],
        ["carol",   "pass789",  "management"],
        ["mia",     "mgmt456",  "management"],
        ["sam",     "mgmt789",  "management"],
    ]
    with open("credentials.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["username", "password", "role"])
        writer.writerows(rows)
    print("credentials.csv generated.")


def generate_patients():
    genders = ["Male", "Female", "Non-binary"]
    rows = []
    for i in range(NUM_PATIENTS):
        rows.append([
            f"P{i+1}",
            random.randint(18, 90),
            random.choice(genders),
            round(random.uniform(18, 40), 1),
            "" if random.random() < 0.1 else round(random.uniform(4.5, 10.0), 1),
            random.randint(100, 170),
            random.randint(60, 100),
            random.choice([True, False]),
        ])
    with open("patients.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["patient_id","age","gender","bmi","a1c","bp_sys","bp_dia","smoking"])
        writer.writerows(rows)
    print("patients.csv generated.")


def generate_providers():
    specialties = ["Cardiology","Primary Care","Endocrinology",
                   "Pulmonology","Oncology","Pediatric","Emergency Medicine"]
    rows = []
    for i in range(NUM_PROVIDERS):
        rows.append([f"PR{i+1}", f"Dr_{i+1}", random.choice(specialties), f"D{random.randint(1,4)}"])
    with open("providers.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["provider_id","name","specialty","department_id"])
        writer.writerows(rows)
    print("providers.csv generated.")


def generate_departments():
    rows = [
        ("D1","Cardiology","Building A"),
        ("D2","Primary Care","Building B"),
        ("D3","Endocrinology","Building C"),
        ("D4","Pulmonology","Building D"),
    ]
    with open("departments.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["department_id","name","location"])
        writer.writerows(rows)
    print("departments.csv generated.")


def generate_encounters():
    enc_types = ["Outpatient","Inpatient","Emergency"]
    rows = []
    for i in range(NUM_ENCOUNTERS):
        date = datetime.today() - timedelta(days=random.randint(0, 365))
        rows.append([
            f"E{i+1}",
            f"P{random.randint(1, NUM_PATIENTS)}",
            f"PR{random.randint(1, NUM_PROVIDERS)}",
            f"D{random.randint(1, 4)}",
            date.strftime("%Y-%m-%d"),
            random.choice(enc_types),
        ])
    with open("encounters.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["encounter_id","patient_id","provider_id",
                         "department_id","encounter_date","encounter_type"])
        writer.writerows(rows)
    print("encounters.csv generated.")
    return rows


def generate_procedures(encounters):
    catalog = [
        ("93000","Electrocardiogram"), ("80053","Metabolic Panel"),
        ("83036","Hemoglobin A1C Test"), ("71020","Chest X-Ray"),
        ("85025","Complete Blood Count"), ("99213","Office Visit"),
        ("93306","Echocardiogram"), ("45378","Colonoscopy"),
    ]
    rows = []
    for i in range(NUM_PROCEDURES):
        code, name = random.choice(catalog)
        enc = random.choice(encounters)
        rows.append([f"PROC{i+1}", enc[0], enc[1], code, name,
                     round(random.uniform(100, 2000), 2)])
    with open("procedures.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["procedure_id","encounter_id","patient_id",
                         "procedure_code","procedure_name","cost"])
        writer.writerows(rows)
    print("procedures.csv generated.")


def generate_notes(encounters):
    note_types = ["Progress","Discharge","Nursing","Consult","Emergency"]
    templates = [
        "Patient was evaluated. Symptoms reviewed and care plan discussed.",
        "Patient reports ongoing symptoms. Medication and follow-up provided.",
        "Clinical assessment completed. Patient advised to return if symptoms worsen.",
        "Care team reviewed patient history and treatment options.",
        "Patient tolerated the visit well. Follow-up appointment recommended.",
    ]
    rows = []
    for i in range(NUM_NOTES):
        enc = random.choice(encounters)
        rows.append([f"N{i+1}", enc[1], enc[0], enc[4],
                     random.choice(note_types), random.choice(templates)])
    with open("notes.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["note_id","patient_id","encounter_id",
                         "note_date","note_type","note_text"])
        writer.writerows(rows)
    print("notes.csv generated.")


def main():
    generate_credentials()
    generate_patients()
    generate_providers()
    generate_departments()
    encounters = generate_encounters()
    generate_procedures(encounters)
    generate_notes(encounters)
    print("\nAll data files generated successfully.")
    print("Run 'python3 ../main.py' from the project root to start the app.")


if __name__ == "__main__":
    main()
