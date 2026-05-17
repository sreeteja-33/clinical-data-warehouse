"""
user.py
-------
Simple `User` model required by the project specification.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class User:
    username: str
    role: str
    created_at: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self):
        return {"username": self.username, "role": self.role, "created_at": self.created_at}
