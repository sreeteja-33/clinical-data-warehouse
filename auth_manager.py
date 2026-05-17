"""
auth_manager.py
---------------
Handles user authentication and role-based access control.
Loads credentials from CSV and validates login attempts.
"""

import csv
import os


class AuthManager:
    """Manages user authentication using credentials from a CSV file."""

    # Define which actions each role can access
    ROLE_PERMISSIONS = {
        "clinician": [
            "add_patient",
            "remove_patient",
            "retrieve_patient",
            "count_visits",
            "view_note",
            "eligible_patients",
        ],
        "nurse": [
            "add_patient",
            "remove_patient",
            "retrieve_patient",
            "count_visits",
            "view_note",
            "eligible_patients",
        ],
        "admin": [
            "count_visits",
            "monitor_workload",
        ],
        "management": [
            "generate_key_statistics",
            "monitor_revenue",
        ],
    }

    def __init__(self, credentials_path=None):
        if credentials_path is None:
            credentials_path = os.path.join("Data", "credentials.csv")

        self.credentials = {}
        self._load_credentials(credentials_path)

    def _load_credentials(self, filepath):
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                username = row["username"].strip()
                password = row["password"].strip()
                role = row["role"].strip().lower()
                self.credentials[username] = {
                    "password": password,
                    "role": role,
                }

    def authenticate(self, username, password):
        username = username.strip()
        password = password.strip()

        if username in self.credentials:
            if self.credentials[username]["password"] == password:
                return self.credentials[username]["role"]
        return None

    def get_permissions(self, role):
        return self.ROLE_PERMISSIONS.get(role.lower(), [])

    def has_permission(self, role, action):
        return action in self.get_permissions(role.lower())
