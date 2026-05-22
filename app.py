"""
app.py
------
Tkinter-based GUI for the Clinical Data Warehouse.
Implements login, role-based dashboards, and all 8 essential actions.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
from datetime import datetime
import platform
import subprocess

from auth_manager import AuthManager
from data_manager import DataManager
from usage_logger import UsageLogger
from models import Patient, Encounter
from user import User

# Try to import matplotlib for embedded plots
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


def _is_dark_mode():
    try:
        system = platform.system()
        if system == "Darwin":
            result = subprocess.run(
                ["defaults", "read", "-g", "AppleInterfaceStyle"],
                capture_output=True, text=True
            )
            return result.stdout.strip().lower() == "dark"
        elif system == "Windows":
            import winreg
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
            )
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return value == 0
    except Exception:
        pass
    return False


def _build_theme():
    dark = _is_dark_mode()
    if dark:
        return dict(
            root_bg        = "#1C1C1E",
            banner_bg      = "#0A2540",
            banner_fg      = "#FFFFFF",
            card_bg        = "#2C2C2E",
            card_border    = "#3A3A3C",
            content_bg     = "#1C1C1E",
            title_fg       = "#FFFFFF",
            subtitle_fg    = "#AEAEB2",
            label_fg       = "#E5E5EA",
            entry_bg       = "#3A3A3C",
            entry_fg       = "#FFFFFF",
            entry_ins      = "#FFFFFF",
            btn_bg         = "#0A84FF",
            btn_fg         = "#FFFFFF",
            btn_active     = "#0071E3",
            error_fg       = "#FF453A",
        )
    else:
        return dict(
            root_bg        = "#F0F4F8",
            banner_bg      = "#1E3A5F",
            banner_fg      = "#FFFFFF",
            card_bg        = "#FFFFFF",
            card_border    = "#E0E0E0",
            content_bg     = "#F0F4F8",
            stat_bg        = "#FFFFFF",
            stat_num_fg    = "#1E3A5F",
            stat_lbl_fg    = "#5b6570",
            title_fg       = "#2C3E50",
            subtitle_fg    = "#7F8C8D",
            label_fg       = "#2C3E50",
            entry_bg       = "#FFFFFF",
            entry_fg       = "#2C3E50",
            entry_ins      = "#2C3E50",
            sidebar_bg     = "#1E3A5F",
            sidebar_fg     = "#FFFFFF",
            sidebar_sub_fg = "#c7d3e0",
            btn_bg         = "#1E3A5F",
            btn_fg         = "#FFFFFF",
            btn_relief     = "raised",
            btn_active     = "#2E86AB",
            error_fg       = "#E74C3C",
        )

class ClinicalDataWarehouseApp:
    """Main application class — manages login and role-based dashboard."""

    # Friendly button labels mapped to internal action names
    ACTION_LABELS = {
        "add_patient": "Add Patient",
        "remove_patient": "Remove Patient",
        "retrieve_patient": "Retrieve Patient",
        "count_visits": "Count Visits",
        "view_note": "View Note",
        "generate_key_statistics": "Key Statistics",
        "monitor_revenue": "Monitor Revenue",
        "monitor_workload": "Monitor Workload",
        "eligible_patients": "Identify Eligible Patients",
    }

    # Explicit color scheme to avoid macOS dark-mode rendering issues
    BG = "#f0f0f0"
    FG = "#000000"
    ENTRY_BG = "#ffffff"
    ENTRY_FG = "#000000"
    BTN_BG = "#4a90d9"
    BTN_FG = "#ffffff"

    def __init__(self):
        self.root = tk.Tk()
        self.T = _build_theme()
        self.root.title("Clinical Data Warehouse")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # Force colors at the Tcl level — works on ALL Tk versions
        self.root.tk_setPalette(
            background="#f0f0f0",
            foreground="#000000",
            activeBackground="#e0e0e0",
            activeForeground="#000000",
            highlightBackground="#f0f0f0",
            highlightColor="#4a90d9",
            insertBackground="#000000",
        )
        self.root.configure(bg=self.BG)

        # Force the 'clam' theme so colors are respected on macOS
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            try:
                style.theme_use("default")
            except Exception:
                pass
        style.configure("TLabel", background=self.BG, foreground=self.FG)
        style.configure("TFrame", background=self.BG)
        style.configure("TButton", background=self.BTN_BG,
                         foreground=self.BTN_FG, font=("Helvetica", 11))
        style.map("TButton",
               background=[("active", "#3a7bc8")])
        style.configure("TRadiobutton", background=self.BG,
                         foreground=self.FG)
        style.configure("Header.TLabel", font=("Helvetica", 20, "bold"),
                         background=self.BG, foreground=self.FG)
        style.configure("SubHeader.TLabel", font=("Helvetica", 14, "bold"),
                         background=self.BG, foreground=self.FG)
        style.configure("Info.TLabel", font=("Helvetica", 12),
                         background=self.BG, foreground=self.FG)
        style.configure("Field.TLabel", font=("Helvetica", 11),
                         background=self.BG, foreground=self.FG)
        style.configure("Danger.TButton", background="#e74c3c",
                         foreground="white")
        style.map("Danger.TButton",
               background=[("active", "#c0392b")])
        style.configure("Sidebar.TButton", background="#24476f",
                 foreground="white", font=("Helvetica", 10, "bold"))
        style.map("Sidebar.TButton",
               background=[("active", "#315b8d")],
               foreground=[("active", "white")])

        # Backend managers
        self.auth = AuthManager()
        # Defer loading data until after successful login per spec
        self.data = None
        self.logger = UsageLogger()

        # Authenticated user object (set after login)
        self.user = None

        # Session state
        self.current_user = None
        self.current_role = None
        self.main_content = None

        self._build_login()
        # Center window on screen for consistent cross-platform placement
        try:
            self._center_window(800, 600)
        except Exception:
            pass
        # Try to raise and briefly make the window topmost so it renders above OS UI
        try:
            self.root.lift()
            self.root.attributes("-topmost", True)
            self.root.after(200, lambda: self.root.attributes("-topmost", False))
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Login UI
    # ------------------------------------------------------------------

    def _center(self, w, h):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = max(0, (sw - w) // 2)
        y = max(0, (sh - h) // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def _toggle_pw(self):
        self._p_entry.config(show="" if self._show_pw.get() else "•")

    def _build_login(self):
        self._clear()
        t = self.T
        self.root.configure(bg=t["root_bg"])
        self._center(480, 560)

        # Banner
        banner = tk.Frame(self.root, bg=t["banner_bg"], height=110)
        banner.pack(fill="x")
        banner.pack_propagate(False)
        tk.Label(
            banner,
            text="🏥  Clinical Data Warehouse",
            font=("Helvetica", 20, "bold"),
            bg=t["banner_bg"],
            fg=t["banner_fg"],
        ).pack(expand=True)

        # Card
        card = tk.Frame(
            self.root,
            bg=t["card_bg"],
            highlightthickness=1,
            highlightbackground=t["card_border"],
        )
        card.place(relx=0.5, rely=0.57, anchor="center", width=380, height=340)

        tk.Label(card, text="Sign In",
                 font=("Helvetica", 18, "bold"),
                 bg=t["card_bg"], fg=t["title_fg"]).pack(pady=(28, 4))

        tk.Label(card, text="Enter your credentials to continue",
                 font=("Helvetica", 10),
                 bg=t["card_bg"], fg=t["subtitle_fg"]).pack(pady=(0, 18))

        # Username
        tk.Label(card, text="Username",
                 font=("Helvetica", 11, "bold"),
                 bg=t["card_bg"], fg=t["label_fg"],
                 anchor="w").pack(fill="x", padx=40)
        self._u_entry = tk.Entry(
            card, width=28,
            font=("Helvetica", 12),
            bg=t["entry_bg"], fg=t["entry_fg"],
            insertbackground=t["entry_ins"],
            relief="solid", bd=1,
        )
        self._u_entry.pack(fill="x", padx=40, ipady=6, pady=(3, 12))
        self._u_entry.focus_set()

        # Password
        tk.Label(card, text="Password",
                 font=("Helvetica", 11, "bold"),
                 bg=t["card_bg"], fg=t["label_fg"],
                 anchor="w").pack(fill="x", padx=40)
        self._p_entry = tk.Entry(
            card, width=28, show="•",
            font=("Helvetica", 12),
            bg=t["entry_bg"], fg=t["entry_fg"],
            insertbackground=t["entry_ins"],
            relief="solid", bd=1,
        )
        self._p_entry.pack(fill="x", padx=40, ipady=6, pady=(3, 6))

        # Show password checkbox
        self._show_pw = tk.BooleanVar(value=False)
        tk.Checkbutton(
            card, text="Show password",
            variable=self._show_pw,
            command=self._toggle_pw,
            font=("Helvetica", 9),
            bg=t["card_bg"], fg=t["subtitle_fg"],
            selectcolor=t["entry_bg"],
            activebackground=t["card_bg"],
            activeforeground=t["subtitle_fg"],
            relief="flat", bd=0,
        ).pack(anchor="e", padx=42)

        # Error label
        self._err_var = tk.StringVar()
        tk.Label(
            card, textvariable=self._err_var,
            font=("Helvetica", 10),
            bg=t["card_bg"], fg=t["error_fg"],
        ).pack(pady=(4, 2))

        # Login button
        tk.Button(
            card, text="Log In",
            command=self._handle_login,
            bg="#1E3A5F",
            fg="#FFFFFF",
            font=("Helvetica", 12, "bold"),
            relief="raised",
            cursor="hand2",
            padx=10, pady=10, width=18,
            activebackground="#2E86AB",
            activeforeground="#FFFFFF",
            borderwidth=2,
        ).pack(pady=12, ipadx=4)

        self.root.bind("<Return>", lambda e: self._handle_login())

    def _handle_login(self):
        username = self._u_entry.get().strip()
        password = self._p_entry.get().strip()
        role = self.auth.authenticate(username, password)
        if role:
            self.current_user = username
            self.current_role = role
            self.user = User(username, role)
            try:
                self.data = DataManager()
            except Exception as exc:
                self.logger.log_action(username, role, "data_load_error", str(exc))
            self.logger.log_login_success(username, role)
            self.root.unbind("<Return>")
            self._build_dashboard()
        else:
            self.logger.log_login_failure(username)
            self._err_var.set("⚠  Invalid username or password.")

    def _clear_content(self):
        """Clear the dashboard content panel."""
        if self.main_content is None:
            return
        for widget in self.main_content.winfo_children():
            widget.destroy()

    def _content_page(self, title, subtitle=None):
        """Create a standard page inside the right content area."""
        self._clear_content()
        page = tk.Frame(self.main_content, bg=self.BG, padx=24, pady=24)
        page.pack(fill="both", expand=True)
        if title:
            tk.Label(page, text=title, font=("Helvetica", 18, "bold"),
                     bg=self.BG, fg=self.FG).pack(anchor="w")
        if subtitle:
            tk.Label(page, text=subtitle, font=("Helvetica", 11),
                     bg=self.BG, fg=self.FG).pack(anchor="w", pady=(4, 18))
        return page

    def _show_dashboard_home(self):
        """Render the welcome panel and summary cards."""
        self._clear_content()
        t = self.T
        page = tk.Frame(self.main_content, bg=self.BG, padx=24, pady=24)
        page.pack(fill="both", expand=True)
        self._content = page

        tk.Label(page, text=f"Welcome, {self.current_user}!",
                 font=("Helvetica", 22, "bold"), bg=self.BG, fg=self.FG).pack(anchor="w")
        tk.Label(page, text="Select an action from the sidebar to continue.",
                 font=("Helvetica", 11), bg=self.BG, fg=self.FG).pack(anchor="w", pady=(6, 18))

        stats_row = tk.Frame(self._content, bg=t["content_bg"])
        stats_row.pack(pady=40)

        counts = []
        if self.data:
            counts = [
                ("👥 Patients",    len(self.data.patients)),
                ("🏥 Encounters",  len(self.data.encounters)),
                ("📋 Notes",       len(self.data.notes)),
            ]

        for label, val in counts:
            card = tk.Frame(
                stats_row,
                bg=t["stat_bg"],
                highlightthickness=1,
                highlightbackground=t["card_border"],
                width=200,
                height=100,
            )
            card.pack(side="left", padx=16)
            card.pack_propagate(False)
            tk.Label(
                card, text=str(val),
                font=("Helvetica", 32, "bold"),
                bg=t["stat_bg"], fg=t["stat_num_fg"],
            ).pack(pady=(18, 2))
            tk.Label(
                card, text=label,
                font=("Helvetica", 10),
                bg=t["stat_bg"], fg=t["stat_lbl_fg"],
            ).pack()

    def _build_dashboard(self):
        """Build the role-specific dashboard with sidebar navigation."""
        self._clear_root()
        self.root.configure(bg=self.BG)
        t = self.T

        dashboard = tk.Frame(self.root, bg=self.BG)
        dashboard.pack(fill="both", expand=True)

        sidebar_bg = "#1E3A5F"
        sidebar = tk.Frame(dashboard, bg=sidebar_bg, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        sidebar_inner = tk.Frame(sidebar, bg=sidebar_bg, padx=18, pady=18)
        sidebar_inner.pack(fill="both", expand=True)

        tk.Label(sidebar,
             text="🏥",
             font=("Helvetica", 28),
             bg=t["sidebar_bg"], fg=t["sidebar_fg"]).pack(pady=(24, 2))
        tk.Label(sidebar,
             text="Clinical DW",
             font=("Helvetica", 13, "bold"),
             bg=t["sidebar_bg"], fg=t["sidebar_fg"]).pack()
        tk.Frame(sidebar, bg=t["sidebar_sub_fg"],
             height=1).pack(fill="x", padx=20, pady=12)
        tk.Label(sidebar,
             text=f"👤  {self.current_user}",
             font=("Helvetica", 11, "bold"),
             bg=t["sidebar_bg"], fg=t["sidebar_fg"]).pack(anchor="w", padx=18)
        tk.Label(sidebar,
             text=f"Role: {self.current_role.title()}",
             font=("Helvetica", 9),
             bg=t["sidebar_bg"], fg=t["sidebar_sub_fg"]).pack(anchor="w", padx=18, pady=(2, 16))
        tk.Frame(sidebar, bg=t["sidebar_sub_fg"],
             height=1).pack(fill="x", padx=20, pady=(0, 8))

        ttk.Button(sidebar_inner, text="Logout", style="Sidebar.TButton",
               command=self._handle_logout).pack(fill="x", pady=(0, 6))
        ttk.Button(sidebar_inner, text="Exit", style="Danger.TButton",
               command=self._handle_exit).pack(fill="x", pady=(0, 10))

        actions = tk.Frame(sidebar_inner, bg=sidebar_bg)
        actions.pack(fill="both", expand=True)

        permissions = self.auth.get_permissions(self.current_role)
        action_methods = {
            "add_patient": self._action_add_patient,
            "remove_patient": self._action_remove_patient,
            "retrieve_patient": self._action_retrieve_patient,
            "count_visits": self._action_count_visits,
            "view_note": self._action_view_note,
            "generate_key_statistics": self._action_key_statistics,
            "monitor_revenue": self._action_monitor_revenue,
            "monitor_workload": self._action_monitor_workload,
            "eligible_patients": self._action_eligible_patients,
        }

        for action in permissions:
            if action == "eligible_patients" and self.current_role not in {"clinician", "nurse"}:
                continue
            command = action_methods.get(action)
            if command:
                ttk.Button(actions, text=self.ACTION_LABELS.get(action, action),
                           style="Sidebar.TButton", command=command).pack(fill="x", pady=4)

        self.main_content = tk.Frame(dashboard, bg=self.BG)
        self.main_content.pack(side="left", fill="both", expand=True)
        self._show_dashboard_home()

    def _handle_logout(self):
        """Log out and return to login screen."""
        self.logger.log_logout(self.current_user, self.current_role)
        self.current_user = None
        self.current_role = None
        self._build_login()

    def _handle_exit(self):
        """Log the exit event and terminate the program."""
        if self.current_user:
            self.logger.log_action(self.current_user, self.current_role,
                                   "exit", "User exited the program")
        self.root.destroy()

    def _action_add_patient(self):
        page = self._content_page("Add Patient")
        status_label = tk.Label(page, text="", bg=self.BG, fg=self.FG,
                                font=("Helvetica", 11))
        status_label.pack(anchor="w", pady=(6, 12))

        form = tk.Frame(page, bg=self.BG)
        form.pack(anchor="nw")

        fields = ["Patient ID:", "Age:", "Gender:", "BMI:", "A1C:", "BP Systolic:", "BP Diastolic:", "Smoker:"]
        for row, label in enumerate(fields):
            tk.Label(form, text=label, bg=self.BG, fg=self.FG).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 10))

        entries = {}
        entries["patient_id"] = tk.Entry(form, width=24)
        entries["patient_id"].grid(row=0, column=1, pady=4, sticky="w")
        entries["age"] = tk.Entry(form, width=24)
        entries["age"].grid(row=1, column=1, pady=4, sticky="w")
        entries["gender"] = ttk.Combobox(form, values=["Male", "Female", "Non-binary"], width=21, state="readonly")
        entries["gender"].grid(row=2, column=1, pady=4, sticky="w")
        entries["gender"].current(0)
        entries["bmi"] = tk.Entry(form, width=24)
        entries["bmi"].grid(row=3, column=1, pady=4, sticky="w")
        entries["a1c"] = tk.Entry(form, width=24)
        entries["a1c"].grid(row=4, column=1, pady=4, sticky="w")
        entries["bp_sys"] = tk.Entry(form, width=24)
        entries["bp_sys"].grid(row=5, column=1, pady=4, sticky="w")
        entries["bp_dia"] = tk.Entry(form, width=24)
        entries["bp_dia"].grid(row=6, column=1, pady=4, sticky="w")
        entries["smoking"] = ttk.Combobox(form, values=["Yes", "No"], width=21, state="readonly")
        entries["smoking"].grid(row=7, column=1, pady=4, sticky="w")
        entries["smoking"].current(1)

        visit_frame = {"widget": None}

        def submit():
            pid = entries["patient_id"].get().strip()
            if not pid:
                status_label.config(text="Patient ID is required.", fg="#c0392b")
                return
            try:
                age = int(entries["age"].get())
                bmi = float(entries["bmi"].get()) if entries["bmi"].get() else 0
                a1c = entries["a1c"].get().strip()
                bp_sys = int(entries["bp_sys"].get())
                bp_dia = int(entries["bp_dia"].get())
            except ValueError:
                status_label.config(text="Please enter valid numeric values.", fg="#c0392b")
                return

            if visit_frame["widget"] is not None:
                visit_frame["widget"].destroy()
                visit_frame["widget"] = None

            if self.data.patient_exists(pid):
                visit_frame["widget"] = tk.Frame(page, bg=self.BG)
                visit_frame["widget"].pack(anchor="w", pady=(8, 0))
                tk.Label(visit_frame["widget"], text=f"Patient {pid} exists. Enter visit date:",
                         bg=self.BG, fg=self.FG).grid(row=0, column=0, columnspan=2, sticky="w")
                date_entry = tk.Entry(visit_frame["widget"], width=24)
                date_entry.grid(row=1, column=0, pady=(6, 0), sticky="w")
                date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

                def confirm_visit():
                    visit_date = date_entry.get().strip()
                    if not visit_date:
                        status_label.config(text="Visit date is required.", fg="#c0392b")
                        return
                    enc_id = self.data.get_next_encounter_id()
                    dept_ids = self.data.get_department_ids()
                    prov_ids = self.data.get_provider_ids()
                    import random
                    encounter = Encounter(
                        encounter_id=enc_id,
                        patient_id=pid,
                        provider_id=random.choice(prov_ids),
                        department_id=random.choice(dept_ids),
                        encounter_date=visit_date,
                        encounter_type="Outpatient",
                    )
                    self.data.add_encounter(encounter)
                    self.logger.log_action(self.current_user, self.current_role,
                                           "add_patient", f"New visit {enc_id} for existing patient {pid}")
                    status_label.config(text=f"New visit ({enc_id}) recorded for patient {pid}.", fg="#1e7e34")
                    if visit_frame["widget"] is not None:
                        visit_frame["widget"].destroy()
                        visit_frame["widget"] = None

                ttk.Button(visit_frame["widget"], text="Confirm", style="TButton",
                           command=confirm_visit).grid(row=1, column=1, padx=(10, 0), pady=(6, 0), sticky="w")
            else:
                patient = Patient(pid, age, entries["gender"].get(), bmi, a1c if a1c else "",
                                  bp_sys, bp_dia, entries["smoking"].get())
                self.data.add_patient(patient)
                self.logger.log_action(self.current_user, self.current_role, "add_patient", f"Added new patient {pid}")
                status_label.config(text=f"Patient {pid} added successfully.", fg="#1e7e34")

        ttk.Button(form, text="Submit", width=15, style="TButton", command=submit).grid(row=8, column=0, columnspan=2, pady=(14, 0))

    def _action_remove_patient(self):
        page = self._content_page("Remove Patient")
        status_label = tk.Label(page, text="", bg=self.BG, fg=self.FG, font=("Helvetica", 11))
        status_label.pack(anchor="w", pady=(6, 12))

        tk.Label(page, text="Patient ID:", bg=self.BG, fg=self.FG).pack(anchor="w")
        pid_entry = tk.Entry(page, width=28)
        pid_entry.pack(anchor="w", pady=(0, 12))

        def submit():
            pid = pid_entry.get().strip()
            if not pid:
                status_label.config(text="Patient ID is required.", fg="#c0392b")
                return
            if not messagebox.askyesno("Confirm Removal", f"Are you sure you want to remove this patient ({pid})?"):
                return
            if self.data.remove_patient(pid):
                self.logger.log_action(self.current_user, self.current_role, "remove_patient", f"Removed patient {pid}")
                status_label.config(text=f"Patient {pid} and all records removed.", fg="#1e7e34")
            else:
                status_label.config(text=f"Patient {pid} not found.", fg="#c0392b")

        ttk.Button(page, text="Remove", width=15, style="Danger.TButton", command=submit).pack(anchor="w")

    def _action_retrieve_patient(self):
        page = self._content_page("Retrieve Patient")
        status_label = tk.Label(page, text="", bg=self.BG, fg=self.FG, font=("Helvetica", 11))
        status_label.pack(anchor="w", pady=(6, 12))

        tk.Label(page, text="Patient ID:", bg=self.BG, fg=self.FG).pack(anchor="w")
        pid_entry = tk.Entry(page, width=28)
        pid_entry.pack(anchor="w", pady=(0, 10))

        result_text = scrolledtext.ScrolledText(page, width=74, height=18, state="disabled")
        result_text.pack(fill="both", expand=True, pady=(6, 0))

        def submit():
            pid = pid_entry.get().strip()
            if not pid:
                status_label.config(text="Patient ID is required.", fg="#c0392b")
                return
            patient = self.data.get_patient(pid)
            result_text.config(state="normal")
            result_text.delete("1.0", tk.END)
            if not patient:
                result_text.insert(tk.END, f"Patient {pid} not found.\n")
                result_text.config(state="disabled")
                status_label.config(text=f"Patient {pid} not found.", fg="#c0392b")
                return

            encounters = self.data.get_patient_encounters(pid)
            most_recent = encounters[0] if encounters else None
            result_text.insert(tk.END, f"Patient ID:   {patient.patient_id}\n")
            result_text.insert(tk.END, f"Age:          {patient.age}\n")
            result_text.insert(tk.END, f"Gender:       {patient.gender}\n")
            result_text.insert(tk.END, f"BMI:          {patient.bmi}\n")
            result_text.insert(tk.END, f"A1C:          {patient.a1c}\n")
            result_text.insert(tk.END, f"BP:           {patient.bp_sys}/{patient.bp_dia}\n")
            result_text.insert(tk.END, f"Smoking:      {'Yes' if patient.smoking else 'No'}\n")
            result_text.insert(tk.END, "\n--- Most Recent Visit ---\n")
            if most_recent:
                result_text.insert(tk.END, f"Encounter:    {most_recent.encounter_id}\n")
                result_text.insert(tk.END, f"Date:         {most_recent.encounter_date}\n")
                result_text.insert(tk.END, f"Type:         {most_recent.encounter_type}\n")
                result_text.insert(tk.END, f"Provider:     {most_recent.provider_id}\n")
                result_text.insert(tk.END, f"Department:   {most_recent.department_id}\n")
            else:
                result_text.insert(tk.END, "No encounters found.\n")
            result_text.config(state="disabled")
            self.logger.log_action(self.current_user, self.current_role, "retrieve_patient", f"Retrieved patient {pid}")
            status_label.config(text=f"Retrieved patient {pid}.", fg="#1e7e34")

        ttk.Button(page, text="Search", width=15, style="TButton", command=submit).pack(anchor="w", pady=5)

    def _action_count_visits(self):
        page = self._content_page("Count Visits")
        status_label = tk.Label(page, text="", bg=self.BG, fg=self.FG, font=("Helvetica", 11))
        status_label.pack(anchor="w", pady=(6, 12))

        tk.Label(page, text="Date (YYYY-MM-DD):", bg=self.BG, fg=self.FG).pack(anchor="w")
        date_entry = tk.Entry(page, width=28)
        date_entry.pack(anchor="w", pady=(0, 8))

        tk.Label(page, text="Breakdown by:", bg=self.BG, fg=self.FG).pack(anchor="w", pady=(6, 0))
        breakdown_var = tk.StringVar(value="total")
        for text, value in [("Total only", "total"), ("Per Patient", "patient"), ("Per Department", "department")]:
            tk.Radiobutton(page, text=text, variable=breakdown_var, value=value,
                           bg=self.BG, fg=self.FG, selectcolor=self.ENTRY_BG).pack(anchor="w")

        result_text = scrolledtext.ScrolledText(page, width=74, height=14, state="disabled")
        result_text.pack(fill="both", expand=True, pady=(10, 0))

        def submit():
            date_str = date_entry.get().strip()
            if not date_str:
                status_label.config(text="Date is required.", fg="#c0392b")
                return

            result_text.config(state="normal")
            result_text.delete("1.0", tk.END)
            total = self.data.count_visits_on_date(date_str)
            result_text.insert(tk.END, f"Total visits on {date_str}: {total}\n\n")
            mode = breakdown_var.get()
            if mode == "patient":
                counts = self.data.count_visits_per_patient_on_date(date_str)
                if counts:
                    result_text.insert(tk.END, "Visits per Patient:\n")
                    for pid, cnt in sorted(counts.items()):
                        result_text.insert(tk.END, f"  {pid}: {cnt}\n")
                else:
                    result_text.insert(tk.END, "No visits found.\n")
            elif mode == "department":
                counts = self.data.count_visits_per_department_on_date(date_str)
                if counts:
                    result_text.insert(tk.END, "Visits per Department:\n")
                    for dept, cnt in sorted(counts.items()):
                        result_text.insert(tk.END, f"  {dept}: {cnt}\n")
                else:
                    result_text.insert(tk.END, "No visits found.\n")
            result_text.config(state="disabled")
            self.logger.log_action(self.current_user, self.current_role, "count_visits", f"Date={date_str}, mode={mode}")
            status_label.config(text=f"Counted visits for {date_str}.", fg="#1e7e34")

        ttk.Button(page, text="Count", width=15, style="TButton", command=submit).pack(anchor="w", pady=5)

    def _action_view_note(self):
        page = self._content_page("View Clinical Note")
        status_label = tk.Label(page, text="", bg=self.BG, fg=self.FG, font=("Helvetica", 11))
        status_label.pack(anchor="w", pady=(6, 12))

        row = tk.Frame(page, bg=self.BG)
        row.pack(anchor="w", pady=(0, 10))
        tk.Label(row, text="Patient ID:", bg=self.BG, fg=self.FG).pack(side="left")
        pid_entry = tk.Entry(row, width=16)
        pid_entry.pack(side="left", padx=(6, 12))
        tk.Label(row, text="Date (YYYY-MM-DD):", bg=self.BG, fg=self.FG).pack(side="left")
        date_entry = tk.Entry(row, width=16)
        date_entry.pack(side="left", padx=(6, 0))

        result_text = scrolledtext.ScrolledText(page, width=74, height=18, state="disabled")
        result_text.pack(fill="both", expand=True, pady=(8, 0))

        def submit():
            pid = pid_entry.get().strip()
            date_str = date_entry.get().strip()
            if not pid or not date_str:
                status_label.config(text="Both Patient ID and Date are required.", fg="#c0392b")
                return
            notes = self.data.get_notes_for_patient_on_date(pid, date_str)
            result_text.config(state="normal")
            result_text.delete("1.0", tk.END)
            if notes:
                for note in notes:
                    result_text.insert(tk.END, f"Note ID:    {note.note_id}\n")
                    result_text.insert(tk.END, f"Type:       {note.note_type}\n")
                    result_text.insert(tk.END, f"Date:       {note.note_date}\n")
                    result_text.insert(tk.END, f"Text:       {note.note_text}\n")
                    result_text.insert(tk.END, "-" * 50 + "\n")
            else:
                result_text.insert(tk.END, f"No notes found for {pid} on {date_str}.\n")
            result_text.config(state="disabled")
            self.logger.log_action(self.current_user, self.current_role, "view_note", f"Patient={pid}, Date={date_str}")
            status_label.config(text=f"Loaded notes for {pid} on {date_str}.", fg="#1e7e34")

        ttk.Button(page, text="Search", width=15, style="TButton", command=submit).pack(anchor="w", pady=5)

    def _action_key_statistics(self):
        page = self._content_page("Key Statistics")
        if not HAS_MATPLOTLIB:
            tk.Label(page, text="matplotlib is required for plots.\nInstall with: pip install matplotlib",
                     font=("Helvetica", 12), bg=self.BG, fg=self.FG).pack(expand=True)
            self.logger.log_action(self.current_user, self.current_role, "generate_key_statistics", "matplotlib not available")
            return

        fig = Figure(figsize=(10, 7), dpi=90)
        ax1 = fig.add_subplot(2, 2, 1)
        ages = [p.age for p in self.data.patients]
        ax1.hist(ages, bins=15, color="#4a90d9", edgecolor="black")
        ax1.set_title("Age Distribution")
        ax1.set_xlabel("Age")
        ax1.set_ylabel("Count")

        ax2 = fig.add_subplot(2, 2, 2)
        gender_counts = {}
        for p in self.data.patients:
            gender_counts[p.gender] = gender_counts.get(p.gender, 0) + 1
        ax2.bar(gender_counts.keys(), gender_counts.values(), color=["#4a90d9", "#e74c3c", "#2ecc71"])
        ax2.set_title("Gender Breakdown")
        ax2.set_ylabel("Count")

        ax3 = fig.add_subplot(2, 2, 3)
        enc_type_counts = {}
        for e in self.data.encounters:
            enc_type_counts[e.encounter_type] = enc_type_counts.get(e.encounter_type, 0) + 1
        ax3.pie(enc_type_counts.values(), labels=enc_type_counts.keys(), autopct="%1.1f%%",
                colors=["#4a90d9", "#e74c3c", "#f39c12"])
        ax3.set_title("Encounter Types")

        ax4 = fig.add_subplot(2, 2, 4)
        bmis = [p.bmi for p in self.data.patients if p.bmi is not None]
        ax4.hist(bmis, bins=15, color="#2ecc71", edgecolor="black")
        ax4.set_title("BMI Distribution")
        ax4.set_xlabel("BMI")
        ax4.set_ylabel("Count")

        fig.tight_layout(pad=2.0)
        canvas = FigureCanvasTkAgg(fig, master=page)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self.logger.log_action(self.current_user, self.current_role, "generate_key_statistics", "Displayed 4 statistical plots")

    def _action_monitor_revenue(self):
        page = self._content_page("Monitor Revenue")
        tk.Label(page, text="Revenue by Department", font=("Helvetica", 14, "bold"),
                 bg=self.BG, fg=self.FG).pack(anchor="w", pady=(0, 10))
        revenue = self.data.get_revenue_by_department()
        tree = ttk.Treeview(page, columns=("dept", "revenue"), show="headings", height=8)
        tree.heading("dept", text="Department")
        tree.heading("revenue", text="Total Revenue ($)")
        tree.column("dept", width=200)
        tree.column("revenue", width=150, anchor="e")
        total = 0
        for dept, amt in sorted(revenue.items()):
            tree.insert("", "end", values=(dept, f"{amt:,.2f}"))
            total += amt
        tree.insert("", "end", values=("TOTAL", f"{total:,.2f}"), tags=("total",))
        tree.tag_configure("total", font=("Helvetica", 10, "bold"))
        tree.pack(fill="both", expand=True)
        if HAS_MATPLOTLIB and revenue:
            fig = Figure(figsize=(5, 3), dpi=80)
            ax = fig.add_subplot(111)
            ax.barh(list(revenue.keys()), list(revenue.values()), color="#4a90d9")
            ax.set_xlabel("Revenue ($)")
            ax.set_title("Revenue by Department")
            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=page)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, pady=(10, 0))
        self.logger.log_action(self.current_user, self.current_role, "monitor_revenue", "Viewed department revenue")

    def _action_monitor_workload(self):
        page = self._content_page("Monitor Workload")
        tk.Label(page, text="Provider Workload (Ranked)", font=("Helvetica", 14, "bold"),
                 bg=self.BG, fg=self.FG).pack(anchor="w", pady=(0, 10))
        workload = self.data.get_provider_workload()
        table_frame = tk.Frame(page, bg=self.BG)
        table_frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(table_frame, columns=("rank", "provider", "specialty", "encounters"),
                            show="headings", height=12)
        tree.heading("rank", text="Rank")
        tree.heading("provider", text="Provider")
        tree.heading("specialty", text="Specialty")
        tree.heading("encounters", text="Encounters")
        tree.column("rank", width=50, anchor="center")
        tree.column("provider", width=150)
        tree.column("specialty", width=150)
        tree.column("encounters", width=100, anchor="center")
        for index, (name, specialty, count) in enumerate(workload, 1):
            tree.insert("", "end", values=(index, name, specialty, count))
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.logger.log_action(self.current_user, self.current_role, "monitor_workload", "Viewed provider workload")

    def _action_eligible_patients(self):
        page = self._content_page("Identify Eligible Patients")
        status_label = tk.Label(page, text="", bg=self.BG, fg=self.FG, font=("Helvetica", 11))
        status_label.pack(anchor="w", pady=(6, 12))

        filters = tk.Frame(page, bg=self.BG)
        filters.pack(fill="x", pady=(0, 10))

        tk.Label(filters, text="Age min:", bg=self.BG, fg=self.FG).grid(row=0, column=0, sticky="w", padx=(0, 6), pady=5)
        age_min_entry = tk.Entry(filters, width=10)
        age_min_entry.grid(row=0, column=1, sticky="w", pady=5)
        tk.Label(filters, text="Age max:", bg=self.BG, fg=self.FG).grid(row=0, column=2, sticky="w", padx=(16, 6), pady=5)
        age_max_entry = tk.Entry(filters, width=10)
        age_max_entry.grid(row=0, column=3, sticky="w", pady=5)

        tk.Label(filters, text="Gender:", bg=self.BG, fg=self.FG).grid(row=1, column=0, sticky="w", padx=(0, 6), pady=5)
        gender_var = ttk.Combobox(filters, values=["Any", "Male", "Female", "Non-binary"], width=13, state="readonly")
        gender_var.grid(row=1, column=1, sticky="w", pady=5)
        gender_var.current(0)
        tk.Label(filters, text="BMI max:", bg=self.BG, fg=self.FG).grid(row=1, column=2, sticky="w", padx=(16, 6), pady=5)
        bmi_max_entry = tk.Entry(filters, width=10)
        bmi_max_entry.grid(row=1, column=3, sticky="w", pady=5)

        tk.Label(filters, text="A1C max:", bg=self.BG, fg=self.FG).grid(row=2, column=0, sticky="w", padx=(0, 6), pady=5)
        a1c_max_entry = tk.Entry(filters, width=10)
        a1c_max_entry.grid(row=2, column=1, sticky="w", pady=5)
        tk.Label(filters, text="Smoker:", bg=self.BG, fg=self.FG).grid(row=2, column=2, sticky="w", padx=(16, 6), pady=5)
        smoker_var = ttk.Combobox(filters, values=["Any", "Yes", "No"], width=13, state="readonly")
        smoker_var.grid(row=2, column=3, sticky="w", pady=5)
        smoker_var.current(0)

        results = tk.Frame(page, bg=self.BG)
        results.pack(fill="both", expand=True)

        def render_results(patients):
            for widget in results.winfo_children():
                widget.destroy()
            if not patients:
                tk.Label(results, text="No eligible patients found", bg=self.BG, fg=self.FG,
                         font=("Helvetica", 11)).pack(anchor="w", pady=10)
                return
            table_frame = tk.Frame(results, bg=self.BG)
            table_frame.pack(fill="both", expand=True)
            tree = ttk.Treeview(table_frame, columns=("patient_id", "age", "gender", "bmi", "a1c", "smoker"),
                                show="headings", height=12)
            headings = [("patient_id", "Patient ID"), ("age", "Age"), ("gender", "Gender"),
                        ("bmi", "BMI"), ("a1c", "A1C"), ("smoker", "Smoker Status")]
            for column, text in headings:
                tree.heading(column, text=text)
            tree.column("patient_id", width=120, anchor="w")
            tree.column("age", width=70, anchor="center")
            tree.column("gender", width=130, anchor="w")
            tree.column("bmi", width=90, anchor="center")
            tree.column("a1c", width=90, anchor="center")
            tree.column("smoker", width=120, anchor="center")
            scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            for patient in patients:
                tree.insert("", "end", values=(
                    patient.patient_id,
                    patient.age,
                    patient.gender,
                    "" if patient.bmi is None else patient.bmi,
                    "" if patient.a1c is None else patient.a1c,
                    "Yes" if patient.smoking else "No",
                ))

        def search():
            try:
                age_min = int(age_min_entry.get().strip()) if age_min_entry.get().strip() else None
                age_max = int(age_max_entry.get().strip()) if age_max_entry.get().strip() else None
                bmi_max = float(bmi_max_entry.get().strip()) if bmi_max_entry.get().strip() else None
                a1c_max = float(a1c_max_entry.get().strip()) if a1c_max_entry.get().strip() else None
            except ValueError:
                status_label.config(text="Please enter valid numeric values for the selected filters.", fg="#c0392b")
                return

            gender_filter = gender_var.get()
            smoker_filter = smoker_var.get()
            eligible = []
            for patient in self.data.patients:
                if age_min is not None and patient.age < age_min:
                    continue
                if age_max is not None and patient.age > age_max:
                    continue
                if gender_filter != "Any" and patient.gender != gender_filter:
                    continue
                if bmi_max is not None and (patient.bmi is None or patient.bmi > bmi_max):
                    continue
                if a1c_max is not None and (patient.a1c is None or patient.a1c > a1c_max):
                    continue
                if smoker_filter != "Any" and patient.smoking != (smoker_filter == "Yes"):
                    continue
                eligible.append(patient)

            render_results(eligible)
            self.logger.log_action(self.current_user, self.current_role, "eligible_patients", "success")
            status_label.config(text=f"Found {len(eligible)} eligible patient(s).", fg="#1e7e34")

        ttk.Button(page, text="Search", width=15, style="TButton", command=search).pack(anchor="w", pady=5)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _style_widget(self, widget):
        """Recursively apply the color scheme to a widget and all children."""
        try:
            wtype = widget.winfo_class()
            if wtype in ("Frame", "Toplevel", "Labelframe"):
                widget.configure(bg=self.BG)
            elif wtype == "Label":
                widget.configure(bg=self.BG, fg=self.FG)
            elif wtype == "Entry":
                widget.configure(bg=self.ENTRY_BG, fg=self.ENTRY_FG,
                                 insertbackground=self.ENTRY_FG)
            elif wtype == "Button":
                widget.configure(bg=self.BTN_BG, fg=self.BTN_FG)
            elif wtype == "Radiobutton":
                widget.configure(bg=self.BG, fg=self.FG,
                                 selectcolor=self.ENTRY_BG)
        except Exception:
            pass
        for child in widget.winfo_children():
            self._style_widget(child)

    def _clear_root(self):
        """Remove all widgets from the root window."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def run(self):
        """Start the Tkinter main event loop."""
        self.root.mainloop()
