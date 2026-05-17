"""
models.py
---------
Data model classes for the Clinical Data Warehouse.
Each class represents a core entity in the hospital system.
"""


class Patient:
    """Represents a patient with demographic and clinical attributes."""

    def __init__(self, patient_id, age, gender, bmi, a1c, bp_sys, bp_dia, smoking):
        self.patient_id = patient_id
        self.age = int(age)
        self.gender = gender
        self.bmi = float(bmi) if bmi != "" else None
        self.a1c = float(a1c) if (a1c is not None and a1c != "") else None
        self.bp_sys = int(bp_sys)
        self.bp_dia = int(bp_dia)
        self.smoking = str(smoking).strip().lower() in ("true", "1", "yes")

    def to_row(self):
        """Return a list suitable for CSV writing."""
        return [
            self.patient_id,
            self.age,
            self.gender,
            self.bmi if self.bmi is not None else "",
            self.a1c if self.a1c is not None else "",
            self.bp_sys,
            self.bp_dia,
            self.smoking,
        ]

    def __str__(self):
        return (
            f"Patient({self.patient_id}, age={self.age}, gender={self.gender}, "
            f"bmi={self.bmi}, a1c={self.a1c}, bp={self.bp_sys}/{self.bp_dia}, "
            f"smoking={self.smoking})"
        )

    def add_encounter(self, encounter):
        """Attach an Encounter object to this patient's visit list."""
        if not hasattr(self, 'visit_list'):
            self.visit_list = []
        self.visit_list.append(encounter)

    def count_encounters(self):
        """Return total number of encounters for this patient."""
        return len(getattr(self, 'visit_list', []))

    def most_recent_encounter(self):
        """Return the most recent Encounter object, or None."""
        visits = getattr(self, 'visit_list', [])
        if not visits:
            return None
        return max(visits, key=lambda e: e.encounter_date)

    def meets_criteria(self, criteria):
        """
        Check if patient meets a dict of {field: value_or_range} criteria.
        Range is a tuple (min, max) where None means no bound.
        """
        for field, condition in criteria.items():
            val = getattr(self, field, None)
            if val is None:
                return False
            if isinstance(condition, tuple):
                lo, hi = condition
                if lo is not None and val < lo:
                    return False
                if hi is not None and val > hi:
                    return False
            elif val != condition:
                return False
        return True


class Encounter:
    """Represents a clinical encounter (visit) between a patient and provider."""

    def __init__(self, encounter_id, patient_id, provider_id, department_id,
                 encounter_date, encounter_type):
        self.encounter_id = encounter_id
        self.patient_id = patient_id
        self.provider_id = provider_id
        self.department_id = department_id
        self.encounter_date = encounter_date
        self.encounter_type = encounter_type

    def to_row(self):
        """Return a list suitable for CSV writing."""
        return [
            self.encounter_id,
            self.patient_id,
            self.provider_id,
            self.department_id,
            self.encounter_date,
            self.encounter_type,
        ]

    def __str__(self):
        return (
            f"Encounter({self.encounter_id}, patient={self.patient_id}, "
            f"date={self.encounter_date}, type={self.encounter_type})"
        )

    def add_procedure(self, procedure):
        """Attach a Procedure to this encounter."""
        if not hasattr(self, 'procedures'):
            self.procedures = []
        self.procedures.append(procedure)

    def count_procedures(self):
        """Return number of procedures in this encounter."""
        return len(getattr(self, 'procedures', []))


class Note:
    """Represents a clinical note associated with an encounter."""

    def __init__(self, note_id, patient_id, encounter_id, note_date,
                 note_type, note_text):
        self.note_id = note_id
        self.patient_id = patient_id
        self.encounter_id = encounter_id
        self.note_date = note_date
        self.note_type = note_type
        self.note_text = note_text

    def to_row(self):
        """Return a list suitable for CSV writing."""
        return [
            self.note_id,
            self.patient_id,
            self.encounter_id,
            self.note_date,
            self.note_type,
            self.note_text,
        ]

    def __str__(self):
        return (
            f"Note({self.note_id}, patient={self.patient_id}, "
            f"type={self.note_type}, date={self.note_date})"
        )


class Provider:
    """Represents a healthcare provider (clinician)."""

    def __init__(self, provider_id, name, specialty, department_id):
        self.provider_id = provider_id
        self.name = name
        self.specialty = specialty
        self.department_id = department_id

    def to_row(self):
        return [
            self.provider_id,
            self.name,
            self.specialty,
            self.department_id,
        ]

    def __str__(self):
        return f"Provider({self.provider_id}, {self.name}, {self.specialty})"

    def add_encounter(self, encounter):
        """Attach an Encounter to this provider."""
        if not hasattr(self, 'visit_list'):
            self.visit_list = []
        self.visit_list.append(encounter)

    def count_encounters(self):
        """Return number of encounters handled by this provider."""
        return len(getattr(self, 'visit_list', []))


class Department:
    """Represents a hospital department."""

    def __init__(self, department_id, name, location):
        self.department_id = department_id
        self.name = name
        self.location = location

    def to_row(self):
        return [
            self.department_id,
            self.name,
            self.location,
        ]

    def __str__(self):
        return f"Department({self.department_id}, {self.name})"

    def add_encounter(self, encounter):
        """Attach an Encounter to this department."""
        if not hasattr(self, 'visit_list'):
            self.visit_list = []
        self.visit_list.append(encounter)

    def count_encounters(self):
        """Return number of encounters in this department."""
        return len(getattr(self, 'visit_list', []))

    def total_revenue(self):
        """Sum all procedure costs across all encounters in this department."""
        total = 0.0
        for visit in getattr(self, 'visit_list', []):
            for proc in getattr(visit, 'procedures', []):
                total += proc.cost
        return total


class Procedure:
    """Represents a medical procedure performed during an encounter."""

    def __init__(self, procedure_id, encounter_id, patient_id,
                 procedure_code, procedure_name, cost):
        self.procedure_id = procedure_id
        self.encounter_id = encounter_id
        self.patient_id = patient_id
        self.procedure_code = procedure_code
        self.procedure_name = procedure_name
        self.cost = float(cost)

    def to_row(self):
        return [
            self.procedure_id,
            self.encounter_id,
            self.patient_id,
            self.procedure_code,
            self.procedure_name,
            self.cost,
        ]

    def __str__(self):
        return (
            f"Procedure({self.procedure_id}, {self.procedure_name}, "
            f"cost={self.cost})"
        )
