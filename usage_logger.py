"""
usage_logger.py
---------------
Logs every user action and login attempt to a CSV file for auditing.
"""

import csv
import os
from datetime import datetime


class UsageLogger:
    """Records all system usage events to a persistent CSV log file."""

    HEADER = ["timestamp", "username", "role", "action", "details"]

    def __init__(self, log_path=None):
        if log_path is None:
            log_path = os.path.join("Output", "usage_statistics.csv")

        self.log_path = log_path
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)

        if not os.path.exists(self.log_path):
            with open(self.log_path, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(self.HEADER)

    def log_action(self, username, role, action, details=""):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(self.log_path, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, username, role, action, details])

    def log_login_success(self, username, role):
        self.log_action(username, role, "login_success",
                        f"User '{username}' logged in as {role}")

    def log_login_failure(self, username):
        self.log_action(username, "unknown", "login_failure",
                        f"Failed login attempt for '{username}'")

    def log_logout(self, username, role):
        self.log_action(username, role, "logout",
                        f"User '{username}' logged out")
