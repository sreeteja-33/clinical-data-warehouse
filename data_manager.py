"""
data_manager.py
---------------
Handles loading, querying, and persisting all CSV data files.
Acts as the central data-access layer for the application.
"""

import csv
import os
from datetime import datetime

from models import (
    Patient,
    Encounter,
    Note,
    Provider,
    Department,
    Procedure,
)


class DataManager:
    """
    Central data manager that loads all CSV files into object lists,
    supports CRUD operations, and persists changes back to disk.
    """

    def __init__(self, data_dir="Data", output_dir="Output"):
        """
        Initialize the DataManager and load all data from CSV files.

        Parameters
        ----------
        data_dir : str
            Directory containing input CSV files.
        output_dir : str
            Directory for output CSV files.
        """
        self.data_dir = data_dir
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

        # Core data collections
        self.patients = []
        self.encounters = []
        self.notes = []
        self.providers = []
        self.departments = []
        self.procedures = []

        # Load all data
        self._load_all()

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def _load_all(self):
        """Load every CSV file into its corresponding object list."""
        self.patients = self._load_patients()
        self.encounters = self._load_encounters()
        self.notes = self._load_notes()
        self.providers = self._load_providers()
        self.departments = self._load_departments()
        self.procedures = self._load_procedures()

    def _load_patients(self):
        """Load patients from patients.csv."""
        patients = []
        filepath = os.path.join(self.data_dir, "patients.csv")
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                patients.append(Patient(
                    patient_id=row["patient_id"],
                    age=row["age"],
                    gender=row["gender"],
                    bmi=row["bmi"],
                    a1c=row["a1c"],
                    bp_sys=row["bp_sys"],
                    bp_dia=row["bp_dia"],
                    smoking=row["smoking"],
                ))
        return patients

    def _load_encounters(self):
        """Load encounters from encounters.csv."""
        encounters = []
        filepath = os.path.join(self.data_dir, "encounters.csv")
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                encounters.append(Encounter(
                    encounter_id=row["encounter_id"],
                    patient_id=row["patient_id"],
                    provider_id=row["provider_id"],
                    department_id=row["department_id"],
                    encounter_date=row["encounter_date"],
                    encounter_type=row["encounter_type"],
                ))
        return encounters

    def _load_notes(self):
        """Load clinical notes from notes.csv."""
        notes = []
        filepath = os.path.join(self.data_dir, "notes.csv")
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                notes.append(Note(
                    note_id=row["note_id"],
                    patient_id=row["patient_id"],
                    encounter_id=row["encounter_id"],
                    note_date=row["note_date"],
                    note_type=row["note_type"],
                    note_text=row["note_text"],
                ))
        return notes

    def _load_providers(self):
        """Load providers from providers.csv."""
        providers = []
        filepath = os.path.join(self.data_dir, "providers.csv")
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                providers.append(Provider(
                    provider_id=row["provider_id"],
                    name=row["name"],
                    specialty=row["specialty"],
                    department_id=row["department_id"],
                ))
        return providers

    def _load_departments(self):
        """Load departments from departments.csv."""
        departments = []
        filepath = os.path.join(self.data_dir, "departments.csv")
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                departments.append(Department(
                    department_id=row["department_id"],
                    name=row["name"],
                    location=row["location"],
                ))
        return departments

    def _load_procedures(self):
        """Load procedures from procedures.csv."""
        procedures = []
        filepath = os.path.join(self.data_dir, "procedures.csv")
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                procedures.append(Procedure(
                    procedure_id=row["procedure_id"],
                    encounter_id=row["encounter_id"],
                    patient_id=row["patient_id"],
                    procedure_code=row["procedure_code"],
                    procedure_name=row["procedure_name"],
                    cost=row["cost"],
                ))
        return procedures

    # ------------------------------------------------------------------
    # Patient CRUD
    # ------------------------------------------------------------------

    def add_patient(self, patient):
        """
        Add a new patient to the data and persist.

        Parameters
        ----------
        patient : Patient
            The Patient object to add.
        """
        self.patients.append(patient)
        self.save_patients()

    def remove_patient(self, patient_id):
        """
        Remove a patient and all associated records by patient_id.

        Parameters
        ----------
        patient_id : str
            The ID of the patient to remove.

        Returns
        -------
        bool
            True if the patient was found and removed, False otherwise.
        """
        original_count = len(self.patients)
        self.patients = [p for p in self.patients
                         if p.patient_id != patient_id]

        if len(self.patients) == original_count:
            return False

        # Also remove related encounters, notes, and procedures
        self.encounters = [e for e in self.encounters
                           if e.patient_id != patient_id]
        self.notes = [n for n in self.notes
                      if n.patient_id != patient_id]
        self.procedures = [pr for pr in self.procedures
                           if pr.patient_id != patient_id]

        self.save_patients()
        self._save_encounters()
        self._save_notes()
        self._save_procedures()
        return True

    def get_patient(self, patient_id):
        """
        Retrieve a patient by their ID.

        Parameters
        ----------
        patient_id : str
            The patient ID to look up.

        Returns
        -------
        Patient or None
            The Patient object if found, None otherwise.
        """
        for p in self.patients:
            if p.patient_id == patient_id:
                return p
        return None

    def patient_exists(self, patient_id):
        """Check whether a patient with the given ID exists."""
        return any(p.patient_id == patient_id for p in self.patients)

    def get_next_patient_id(self):
        """Generate the next available patient ID."""
        max_num = 0
        for p in self.patients:
            try:
                num = int(p.patient_id.replace("P", ""))
                if num > max_num:
                    max_num = num
            except ValueError:
                pass
        return f"P{max_num + 1}"

    # ------------------------------------------------------------------
    # Encounter operations
    # ------------------------------------------------------------------

    def add_encounter(self, encounter):
        """Add a new encounter and persist encounters file."""
        self.encounters.append(encounter)
        self._save_encounters()

    def get_next_encounter_id(self):
        """Generate the next available encounter ID."""
        max_num = 0
        for e in self.encounters:
            try:
                num = int(e.encounter_id.replace("E", ""))
                if num > max_num:
                    max_num = num
            except ValueError:
                pass
        return f"E{max_num + 1}"

    def get_patient_encounters(self, patient_id):
        """Get all encounters for a given patient, sorted by date desc."""
        patient_encounters = [
            e for e in self.encounters if e.patient_id == patient_id
        ]
        patient_encounters.sort(key=lambda e: e.encounter_date, reverse=True)
        return patient_encounters

    def count_visits_on_date(self, date_str):
        """Count total encounters on a specific date."""
        return sum(1 for e in self.encounters
                   if e.encounter_date == date_str)

    def count_visits_per_patient_on_date(self, date_str):
        """Count visits per patient on a specific date."""
        counts = {}
        for e in self.encounters:
            if e.encounter_date == date_str:
                counts[e.patient_id] = counts.get(e.patient_id, 0) + 1
        return counts

    def count_visits_per_department_on_date(self, date_str):
        """Count visits per department on a specific date."""
        counts = {}
        for e in self.encounters:
            if e.encounter_date == date_str:
                dept_name = self._get_department_name(e.department_id)
                counts[dept_name] = counts.get(dept_name, 0) + 1
        return counts

    # ------------------------------------------------------------------
    # Note operations
    # ------------------------------------------------------------------

    def get_notes_for_patient_on_date(self, patient_id, date_str):
        """Retrieve notes for a specific patient on a specific date."""
        return [
            n for n in self.notes
            if n.patient_id == patient_id and n.note_date == date_str
        ]

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    def get_revenue_by_department(self):
        """
        Compute total procedure costs grouped by department.

        Returns
        -------
        dict
            {department_name: total_cost}
        """
        # Map encounter_id -> department_id
        enc_to_dept = {
            e.encounter_id: e.department_id for e in self.encounters
        }

        revenue = {}
        for proc in self.procedures:
            dept_id = enc_to_dept.get(proc.encounter_id, "Unknown")
            dept_name = self._get_department_name(dept_id)
            revenue[dept_name] = revenue.get(dept_name, 0) + proc.cost
        return revenue

    def get_provider_workload(self):
        """
        Rank providers by number of encounters handled.

        Returns
        -------
        list of tuples
            [(provider_name, specialty, encounter_count), ...] sorted desc.
        """
        counts = {}
        for e in self.encounters:
            counts[e.provider_id] = counts.get(e.provider_id, 0) + 1

        workload = []
        for prov in self.providers:
            count = counts.get(prov.provider_id, 0)
            workload.append((prov.name, prov.specialty, count))

        workload.sort(key=lambda x: x[2], reverse=True)
        return workload

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def save_patients(self):
        """Save the current patients list to output and update the input file."""
        for filepath in [
            os.path.join(self.output_dir, "updated_patients.csv"),
            os.path.join(self.data_dir, "patients.csv"),
        ]:
            with open(filepath, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    "patient_id", "age", "gender",
                    "bmi", "a1c", "bp_sys", "bp_dia", "smoking"
                ])
                for p in self.patients:
                    writer.writerow(p.to_row())

    def _save_encounters(self):
        """Save the current encounters list to the data directory."""
        filepath = os.path.join(self.data_dir, "encounters.csv")
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "encounter_id", "patient_id", "provider_id",
                "department_id", "encounter_date", "encounter_type"
            ])
            for e in self.encounters:
                writer.writerow(e.to_row())

    def _save_notes(self):
        """Save the current notes list to the data directory."""
        filepath = os.path.join(self.data_dir, "notes.csv")
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "note_id", "patient_id", "encounter_id",
                "note_date", "note_type", "note_text"
            ])
            for n in self.notes:
                writer.writerow(n.to_row())

    def _save_procedures(self):
        """Save the current procedures list to the data directory."""
        filepath = os.path.join(self.data_dir, "procedures.csv")
        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "procedure_id", "encounter_id", "patient_id",
                "procedure_code", "procedure_name", "cost"
            ])
            for p in self.procedures:
                writer.writerow(p.to_row())

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _get_department_name(self, department_id):
        """Look up a department name by its ID."""
        for d in self.departments:
            if d.department_id == department_id:
                return d.name
        return department_id

    def get_department_ids(self):
        """Return a list of all department IDs."""
        return [d.department_id for d in self.departments]

    def get_provider_ids(self):
        """Return a list of all provider IDs."""
        return [p.provider_id for p in self.providers]
