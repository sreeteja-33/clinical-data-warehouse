"""
main.py
-------
Entry point for the Clinical Data Warehouse application.
Run this file to launch the Tkinter GUI.
"""

import os
import sys

os.environ["TK_SILENCE_DEPRECATION"] = "1"

# Always run from the script's own directory so relative paths work
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import ClinicalDataWarehouseApp


def main():
    """Create and run the Clinical Data Warehouse application."""
    application = ClinicalDataWarehouseApp()
    application.run()


if __name__ == "__main__":
    main()
