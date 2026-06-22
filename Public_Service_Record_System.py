"""
Structured Digital Solution for Public Service - GUI-Based Application
PROG103 - Principle of Structured Programming
Limkokwing University of Creative Technology, Sierra Leone

MIT License
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import os
import datetime
import random

# ─────────────────────────────────────────────
# DATABASE MODULE
# ─────────────────────────────────────────────

DB_PATH = os.path.join(os.path.dirname(__file__), "records.db")

def init_database():
    """Initialize the SQLite database and create tables if they don't exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            gender TEXT NOT NULL,
            status TEXT NOT NULL,
            contact TEXT NOT NULL,
            created_date DATE NOT NULL
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM records")
    count = cursor.fetchone()[0]
    if count == 0:
        seed_records(cursor)
    conn.commit()
    conn.close()


def seed_records(cursor):
    """Seed the database with at least 20 sample records."""
    names = [
        ("Aminata Koroma", "Female"), ("Mohamed Sesay", "Male"),
        ("Fatmata Bangura", "Female"), ("Ibrahim Kamara", "Male"),
        ("Mariama Conteh", "Female"), ("Alpha Jalloh", "Male"),
        ("Isatu Turay", "Female"), ("Emmanuel Koroma", "Male"),
        ("Hawa Mansaray", "Female"), ("Abu Bakarr Sesay", "Male"),
        ("Adama Fofanah", "Male"), ("Saida Barrie", "Female"),
        ("Sorie Kargbo", "Male"), ("Zainab Kamara", "Female"),
        ("Momoh Conteh", "Male"), ("Kadiatou Jalloh", "Female"),
        ("Foday Bangura", "Male"), ("Fanta Koroma", "Female"),
        ("Lansana Mansaray", "Male"), ("Ramatu Sesay", "Female"),
        ("Brima Turay", "Male"), ("Salimatu Koroma", "Female"),
        ("Yankuba Fofanah", "Male"), ("Mariatu Kamara", "Female"),
    ]
    statuses = ["Active", "Inactive", "Pending"]
    contacts = [
        "+232 76 123456", "+232 77 234567", "+232 78 345678",
        "+232 79 456789", "+232 30 567890", "+232 31 678901",
    ]

    base_date = datetime.date(2024, 1, 1)
    for i, (name, gender) in enumerate(names):
        days_offset = random.randint(0, 500)
        record_date = base_date + datetime.timedelta(days=days_offset)
        status = statuses[i % 3]
        contact = contacts[i % len(contacts)]
        cursor.execute(
            "INSERT INTO records (full_name, gender, status, contact, created_date) VALUES (?,?,?,?,?)",
            (name, gender, status, contact, record_date.strftime("%Y-%m-%d"))
        )


def get_all_records():
    """Retrieve all records from the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, full_name, gender, status, contact, created_date FROM records ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return rows


def search_records(search_term, gender_filter, status_filter, date_filter):
    """
    Search and filter records based on given criteria.
    Uses decision structures and data processing logic.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    query = "SELECT id, full_name, gender, status, contact, created_date FROM records WHERE 1=1"
    params = []

    # Search by name or ID
    if search_term:
        if search_term.isdigit():
            query += " AND id = ?"
            params.append(int(search_term))
        else:
            query += " AND (full_name LIKE ? OR status LIKE ?)"
            params.extend([f"%{search_term}%", f"%{search_term}%"])

    # Gender filter
    if gender_filter and gender_filter != "All":
        query += " AND gender = ?"
        params.append(gender_filter)

    # Status filter
    if status_filter and status_filter != "All":
        query += " AND status = ?"
        params.append(status_filter)

    # Date filter using decision structure
    if date_filter and date_filter != "All":
        today = datetime.date.today()
        if date_filter == "Daily":
            query += " AND created_date = ?"
            params.append(today.strftime("%Y-%m-%d"))
        elif date_filter == "Weekly":
            week_start = today - datetime.timedelta(days=today.weekday())
            query += " AND created_date >= ?"
            params.append(week_start.strftime("%Y-%m-%d"))
        elif date_filter == "Monthly":
            month_start = today.replace(day=1)
            query += " AND created_date >= ?"
            params.append(month_start.strftime("%Y-%m-%d"))
        elif date_filter == "Yearly":
            year_start = today.replace(month=1, day=1)
            query += " AND created_date >= ?"
            params.append(year_start.strftime("%Y-%m-%d"))

    query += " ORDER BY id"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return rows


def get_records_for_report(period, ref_date=None):
    """Retrieve records filtered by period for PDF report generation."""
    if ref_date is None:
        ref_date = datetime.date.today()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if period == "weekly":
        week_start = ref_date - datetime.timedelta(days=ref_date.weekday())
        week_end = week_start + datetime.timedelta(days=6)
        cursor.execute(
            "SELECT * FROM records WHERE created_date BETWEEN ? AND ? ORDER BY created_date",
            (week_start.strftime("%Y-%m-%d"), week_end.strftime("%Y-%m-%d"))
        )
        date_label = f"{week_start} to {week_end}"
    elif period == "monthly":
        month_start = ref_date.replace(day=1)
        if ref_date.month == 12:
            month_end = ref_date.replace(year=ref_date.year + 1, month=1, day=1) - datetime.timedelta(days=1)
        else:
            month_end = ref_date.replace(month=ref_date.month + 1, day=1) - datetime.timedelta(days=1)
        cursor.execute(
            "SELECT * FROM records WHERE created_date BETWEEN ? AND ? ORDER BY created_date",
            (month_start.strftime("%Y-%m-%d"), month_end.strftime("%Y-%m-%d"))
        )
        date_label = f"{month_start.strftime('%B %Y')}"
    else:  # yearly
        year_start = ref_date.replace(month=1, day=1)
        year_end = ref_date.replace(month=12, day=31)
        cursor.execute(
            "SELECT * FROM records WHERE created_date BETWEEN ? AND ? ORDER BY created_date",
            (year_start.strftime("%Y-%m-%d"), year_end.strftime("%Y-%m-%d"))
        )
        date_label = str(ref_date.year)

    rows = cursor.fetchall()
    conn.close()
    return rows, date_label


def add_record(full_name, gender, status, contact, created_date):
    """Add a new record to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO records (full_name, gender, status, contact, created_date) VALUES (?,?,?,?,?)",
        (full_name, gender, status, contact, created_date)
    )
    conn.commit()
    conn.close()


def get_statistics():
    """Calculate statistics for the dashboard charts."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Status counts
    cursor.execute("SELECT status, COUNT(*) FROM records GROUP BY status")
    status_data = dict(cursor.fetchall())

    # Gender counts
    cursor.execute("SELECT gender, COUNT(*) FROM records GROUP BY gender")
    gender_data = dict(cursor.fetchall())

    # Monthly trend (last 12 months)
    monthly_data = {}
    today = datetime.date.today()
    for i in range(11, -1, -1):
        month_date = today.replace(day=1)
        if month_date.month - i <= 0:
            year = month_date.year - 1
            month = 12 + (month_date.month - i)
        else:
            year = month_date.year
            month = month_date.month - i
        label = f"{year}-{month:02d}"
        cursor.execute(
            "SELECT COUNT(*) FROM records WHERE strftime('%Y-%m', created_date) = ?",
            (label,)
        )
        monthly_data[label] = cursor.fetchone()[0]

    conn.close()
    return status_data, gender_data, monthly_data


# ─────────────────────────────────────────────
# PDF REPORT MODULE
# ─────────────────────────────────────────────

def generate_pdf_report(period):
    """Generate a PDF report for the selected period."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER

        rows, date_label = get_records_for_report(period)
        filename = os.path.join(os.path.dirname(__file__), f"report_{period}_{datetime.date.today()}.pdf")

        doc = SimpleDocTemplate(filename, pagesize=A4,
                                leftMargin=2*cm, rightMargin=2*cm,
                                topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("title", parent=styles["Heading1"],
                                     alignment=TA_CENTER, textColor=colors.HexColor("#1a3c5e"))
        sub_style = ParagraphStyle("sub", parent=styles["Normal"],
                                   alignment=TA_CENTER, fontSize=11)

        elements = []
        elements.append(Paragraph("Public Service Records Management System", title_style))
        elements.append(Paragraph(f"{period.capitalize()} Report — {date_label}", sub_style))
        elements.append(Spacer(1, 0.5*cm))
        elements.append(Paragraph(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", sub_style))
        elements.append(Spacer(1, 0.5*cm))

        # Summary
        total = len(rows)
        active = sum(1 for r in rows if r[3] == "Active")
        inactive = sum(1 for r in rows if r[3] == "Inactive")
        pending = sum(1 for r in rows if r[3] == "Pending")

        summary_data = [
            ["Total Records", "Active", "Inactive", "Pending"],
            [str(total), str(active), str(inactive), str(pending)],
        ]
        summary_table = Table(summary_data, colWidths=[4*cm]*4)
        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3c5e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#e8f0fe")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#e8f0fe"), colors.white]),
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.5*cm))

        # Records table
        elements.append(Paragraph("Records Detail", styles["Heading2"]))
        elements.append(Spacer(1, 0.3*cm))
        if rows:
            table_data = [["ID", "Full Name", "Gender", "Status", "Contact", "Date Created"]]
            for row in rows:
                table_data.append([str(row[0]), row[1], row[2], row[3], row[4], str(row[5])])

            col_widths = [1.2*cm, 4.5*cm, 2*cm, 2*cm, 3.5*cm, 3*cm]
            rec_table = Table(table_data, colWidths=col_widths, repeatRows=1)
            rec_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a3c5e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f7ff")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
            ]))
            elements.append(rec_table)
        else:
            elements.append(Paragraph("No records found for this period.", styles["Normal"]))

        elements.append(Spacer(1, 1*cm))
        elements.append(Paragraph("Limkokwing University of Creative Technology — Sierra Leone", sub_style))
        elements.append(Paragraph("PROG103 — Principle of Structured Programming", sub_style))

        doc.build(elements)
        return filename
    except ImportError:
        return None


# ─────────────────────────────────────────────
# GUI MODULE
# ─────────────────────────────────────────────

# Application constants
APP_TITLE = "Public Service Records System"
PRIMARY_COLOR = "#1a3c5e"
ACCENT_COLOR  = "#2e86de"
BG_COLOR      = "#f0f4f8"
CARD_COLOR    = "#ffffff"
TEXT_COLOR    = "#2d3748"
SUCCESS_COLOR = "#27ae60"
WARNING_COLOR = "#e67e22"
DANGER_COLOR  = "#e74c3c"


class LoginPage(tk.Frame):
    """Login page with credential validation."""

    # Predefined credentials
    VALID_USERS = {
        "admin": "admin123",
        "user": "pass123",
    }

    def __init__(self, master, on_login_success):
        super().__init__(master, bg=PRIMARY_COLOR)
        self.on_login_success = on_login_success
        self._build_ui()

    def _build_ui(self):
        # Center container
        container = tk.Frame(self, bg=CARD_COLOR, padx=40, pady=40,
                             relief="flat", highlightthickness=0)
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="🏛", font=("Arial", 48), bg=CARD_COLOR).grid(row=0, column=0, columnspan=2)
        tk.Label(container, text=APP_TITLE, font=("Arial", 18, "bold"),
                 bg=CARD_COLOR, fg=PRIMARY_COLOR).grid(row=1, column=0, columnspan=2, pady=(4, 2))
        tk.Label(container, text="Limkokwing University — Sierra Leone",
                 font=("Arial", 10), bg=CARD_COLOR, fg="#666").grid(row=2, column=0, columnspan=2, pady=(0, 20))

        tk.Label(container, text="Username", font=("Arial", 11, "bold"),
                 bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=3, column=0, sticky="w")
        self.username_var = tk.StringVar()
        username_entry = tk.Entry(container, textvariable=self.username_var, font=("Arial", 12),
                                  width=24, relief="solid", bd=1)
        username_entry.grid(row=4, column=0, columnspan=2, pady=(4, 12), ipady=6)

        tk.Label(container, text="Password", font=("Arial", 11, "bold"),
                 bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=5, column=0, sticky="w")
        self.password_var = tk.StringVar()
        self.pass_entry = tk.Entry(container, textvariable=self.password_var, show="●",
                                   font=("Arial", 12), width=24, relief="solid", bd=1)
        self.pass_entry.grid(row=6, column=0, columnspan=2, pady=(4, 4), ipady=6)

        self.show_pass_var = tk.BooleanVar()
        tk.Checkbutton(container, text="Show Password", variable=self.show_pass_var,
                       command=self._toggle_password, bg=CARD_COLOR,
                       fg="#555", font=("Arial", 9)).grid(row=7, column=0, sticky="w")

        self.error_label = tk.Label(container, text="", font=("Arial", 10),
                                    bg=CARD_COLOR, fg=DANGER_COLOR)
        self.error_label.grid(row=8, column=0, columnspan=2)

        login_btn = tk.Button(container, text="LOGIN", font=("Arial", 12, "bold"),
                              bg=PRIMARY_COLOR, fg="white", relief="flat",
                              padx=20, pady=10, cursor="hand2", command=self._validate_login)
        login_btn.grid(row=9, column=0, columnspan=2, pady=(12, 8), sticky="ew")

        tk.Label(container, text="Demo: admin / admin123", font=("Arial", 9),
                 bg=CARD_COLOR, fg="#888").grid(row=10, column=0, columnspan=2)

        self.pass_entry.bind("<Return>", lambda e: self._validate_login())

    def _toggle_password(self):
        self.pass_entry.config(show="" if self.show_pass_var.get() else "●")

    def _validate_login(self):
        """Validate user credentials using decision structures."""
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        if not username or not password:
            self.error_label.config(text="⚠ Please enter username and password.")
            return

        if username in self.VALID_USERS and self.VALID_USERS[username] == password:
            self.on_login_success(username)
        else:
            self.error_label.config(text="✗ Invalid username or password.")
            self.password_var.set("")


class Dashboard(tk.Frame):
    """Main dashboard with records, charts, and report generation."""

    def __init__(self, master, username):
        super().__init__(master, bg=BG_COLOR)
        self.username = username
        self._build_ui()
        self._load_records()

    def _build_ui(self):
        """Build the full dashboard UI."""
        # ── Top bar ──
        top_bar = tk.Frame(self, bg=PRIMARY_COLOR, height=56)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        tk.Label(top_bar, text=f"  🏛  {APP_TITLE}", font=("Arial", 15, "bold"),
                 bg=PRIMARY_COLOR, fg="white").pack(side="left", padx=10)
        tk.Label(top_bar, text=f"👤 {self.username}  ",
                 font=("Arial", 11), bg=PRIMARY_COLOR, fg="#a0c4e8").pack(side="right")

        # ── Notebook tabs ──
        style = ttk.Style()
        style.theme_use("default")
        style.configure("TNotebook", background=BG_COLOR, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Arial", 10, "bold"),
                        padding=[16, 8], background="#d0dce8", foreground=PRIMARY_COLOR)
        style.map("TNotebook.Tab", background=[("selected", PRIMARY_COLOR)],
                  foreground=[("selected", "white")])

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_records   = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_dashboard = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_add       = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_reports   = tk.Frame(self.notebook, bg=BG_COLOR)

        self.notebook.add(self.tab_records,   text="📋 Records")
        self.notebook.add(self.tab_dashboard, text="📊 Dashboard")
        self.notebook.add(self.tab_add,       text="➕ Add Record")
        self.notebook.add(self.tab_reports,   text="📄 PDF Reports")

        self._build_records_tab()
        self._build_dashboard_tab()
        self._build_add_record_tab()
        self._build_reports_tab()

    # ── Records Tab ──────────────────────────────────────────────

    def _build_records_tab(self):
        tab = self.tab_records

        # Filter bar
        filter_frame = tk.LabelFrame(tab, text=" Search & Filter ", font=("Arial", 10, "bold"),
                                     bg=CARD_COLOR, fg=PRIMARY_COLOR, padx=10, pady=8)
        filter_frame.pack(fill="x", padx=10, pady=(10, 5))

        tk.Label(filter_frame, text="Search:", bg=CARD_COLOR, font=("Arial", 10)).grid(row=0, column=0, sticky="w")
        self.search_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=self.search_var, font=("Arial", 10),
                 width=22, relief="solid", bd=1).grid(row=0, column=1, padx=6, ipady=4)

        tk.Label(filter_frame, text="Gender:", bg=CARD_COLOR, font=("Arial", 10)).grid(row=0, column=2, padx=(10, 0))
        self.gender_var = tk.StringVar(value="All")
        ttk.Combobox(filter_frame, textvariable=self.gender_var, values=["All", "Male", "Female", "Other"],
                     width=10, state="readonly").grid(row=0, column=3, padx=6)

        tk.Label(filter_frame, text="Status:", bg=CARD_COLOR, font=("Arial", 10)).grid(row=0, column=4, padx=(10, 0))
        self.status_var = tk.StringVar(value="All")
        ttk.Combobox(filter_frame, textvariable=self.status_var,
                     values=["All", "Active", "Inactive", "Pending"],
                     width=10, state="readonly").grid(row=0, column=5, padx=6)

        tk.Label(filter_frame, text="Date:", bg=CARD_COLOR, font=("Arial", 10)).grid(row=0, column=6, padx=(10, 0))
        self.date_var = tk.StringVar(value="All")
        ttk.Combobox(filter_frame, textvariable=self.date_var,
                     values=["All", "Daily", "Weekly", "Monthly", "Yearly"],
                     width=10, state="readonly").grid(row=0, column=7, padx=6)

        tk.Button(filter_frame, text="🔍 Search", font=("Arial", 10, "bold"),
                  bg=ACCENT_COLOR, fg="white", relief="flat", padx=10, cursor="hand2",
                  command=self._apply_filters).grid(row=0, column=8, padx=(10, 0))
        tk.Button(filter_frame, text="↺ Reset", font=("Arial", 10),
                  bg="#95a5a6", fg="white", relief="flat", padx=10, cursor="hand2",
                  command=self._reset_filters).grid(row=0, column=9, padx=4)

        # Record count label
        self.record_count_var = tk.StringVar(value="")
        tk.Label(tab, textvariable=self.record_count_var, font=("Arial", 10),
                 bg=BG_COLOR, fg=PRIMARY_COLOR).pack(anchor="w", padx=14)

        # Treeview
        tree_frame = tk.Frame(tab, bg=BG_COLOR)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        columns = ("ID", "Full Name", "Gender", "Status", "Contact", "Date Created")
        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 10), rowheight=26)
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"),
                        background=PRIMARY_COLOR, foreground="white")

        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        col_widths = [50, 200, 80, 90, 150, 120]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")

        self.tree.tag_configure("Active",   background="#e8f8f0")
        self.tree.tag_configure("Inactive", background="#fdf0f0")
        self.tree.tag_configure("Pending",  background="#fef9e7")

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _load_records(self, rows=None):
        """Load or reload records into the treeview."""
        if rows is None:
            rows = get_all_records()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            tag = row[3] if row[3] in ("Active", "Inactive", "Pending") else ""
            self.tree.insert("", "end", values=row, tags=(tag,))
        self.record_count_var.set(f"  Showing {len(rows)} record(s)")

    def _apply_filters(self):
        """Apply search and filter criteria."""
        rows = search_records(
            self.search_var.get().strip(),
            self.gender_var.get(),
            self.status_var.get(),
            self.date_var.get()
        )
        self._load_records(rows)

    def _reset_filters(self):
        """Reset all filters and reload all records."""
        self.search_var.set("")
        self.gender_var.set("All")
        self.status_var.set("All")
        self.date_var.set("All")
        self._load_records()

    # ── Dashboard / Charts Tab ────────────────────────────────────

    def _build_dashboard_tab(self):
        tab = self.tab_dashboard
        try:
            import matplotlib
            matplotlib.use("TkAgg")
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            import matplotlib.patches as mpatches

            status_data, gender_data, monthly_data = get_statistics()

            fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
            fig.patch.set_facecolor(BG_COLOR)
            palette = ["#1a3c5e", "#2e86de", "#27ae60", "#e67e22", "#e74c3c", "#8e44ad"]

            # Bar chart — Status
            ax1 = axes[0]
            labels1 = list(status_data.keys()) or ["No Data"]
            values1 = list(status_data.values()) or [0]
            bars = ax1.bar(labels1, values1, color=palette[:len(labels1)], width=0.5)
            ax1.set_title("Records by Status", fontsize=12, fontweight="bold", color=PRIMARY_COLOR)
            ax1.set_facecolor("#f9fbff")
            ax1.spines["top"].set_visible(False)
            ax1.spines["right"].set_visible(False)
            for bar, val in zip(bars, values1):
                ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.2,
                         str(val), ha="center", va="bottom", fontsize=10, fontweight="bold")

            # Pie chart — Gender
            ax2 = axes[1]
            g_labels = list(gender_data.keys()) or ["No Data"]
            g_values = list(gender_data.values()) or [1]
            wedge_props = dict(width=0.55, edgecolor="white", linewidth=2)
            ax2.pie(g_values, labels=g_labels, autopct="%1.0f%%",
                    colors=palette[:len(g_labels)], startangle=90, wedgeprops=wedge_props)
            ax2.set_title("Gender Distribution", fontsize=12, fontweight="bold", color=PRIMARY_COLOR)

            # Line chart — Monthly trend
            ax3 = axes[2]
            months = list(monthly_data.keys())
            short_months = [m[-5:] for m in months]  # MM-DD label
            counts = list(monthly_data.values())
            ax3.plot(short_months, counts, color=ACCENT_COLOR, linewidth=2.5,
                     marker="o", markersize=6, markerfacecolor=PRIMARY_COLOR)
            ax3.fill_between(range(len(short_months)), counts,
                             alpha=0.15, color=ACCENT_COLOR)
            ax3.set_xticks(range(len(short_months)))
            ax3.set_xticklabels(short_months, rotation=45, fontsize=7)
            ax3.set_title("Monthly Registrations (12 mo)", fontsize=12,
                          fontweight="bold", color=PRIMARY_COLOR)
            ax3.set_facecolor("#f9fbff")
            ax3.spines["top"].set_visible(False)
            ax3.spines["right"].set_visible(False)

            fig.tight_layout(pad=2.0)

            canvas = FigureCanvasTkAgg(fig, master=tab)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

            # Stats cards
            stats_frame = tk.Frame(tab, bg=BG_COLOR)
            stats_frame.pack(fill="x", padx=10, pady=(0, 10))
            total = sum(status_data.values()) if status_data else 0
            card_data = [
                ("Total Records", total, PRIMARY_COLOR),
                ("Active", status_data.get("Active", 0), SUCCESS_COLOR),
                ("Inactive", status_data.get("Inactive", 0), DANGER_COLOR),
                ("Pending", status_data.get("Pending", 0), WARNING_COLOR),
            ]
            for label, value, color in card_data:
                card = tk.Frame(stats_frame, bg=color, padx=20, pady=14,
                                relief="flat", highlightthickness=0)
                card.pack(side="left", expand=True, fill="x", padx=5)
                tk.Label(card, text=str(value), font=("Arial", 22, "bold"),
                         bg=color, fg="white").pack()
                tk.Label(card, text=label, font=("Arial", 10),
                         bg=color, fg="white").pack()

        except ImportError:
            tk.Label(tab, text="⚠ matplotlib not installed.\nRun: pip install matplotlib",
                     font=("Arial", 14), bg=BG_COLOR, fg=DANGER_COLOR).pack(expand=True)

    # ── Add Record Tab ────────────────────────────────────────────

    def _build_add_record_tab(self):
        tab = self.tab_add
        form = tk.LabelFrame(tab, text=" New Record ", font=("Arial", 11, "bold"),
                             bg=CARD_COLOR, fg=PRIMARY_COLOR, padx=30, pady=20)
        form.place(relx=0.5, rely=0.5, anchor="center")

        fields = [
            ("Full Name *", "entry"),
            ("Gender *", "combo", ["Male", "Female", "Other"]),
            ("Status *", "combo", ["Active", "Inactive", "Pending"]),
            ("Contact", "entry"),
            ("Date (YYYY-MM-DD) *", "entry"),
        ]
        self.add_vars = {}
        for i, field_def in enumerate(fields):
            label = field_def[0]
            ftype = field_def[1]
            tk.Label(form, text=label, font=("Arial", 10, "bold"),
                     bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=i, column=0, sticky="w", pady=6, padx=(0, 20))
            var = tk.StringVar()
            if ftype == "entry":
                tk.Entry(form, textvariable=var, font=("Arial", 11),
                         width=28, relief="solid", bd=1).grid(row=i, column=1, ipady=5)
            else:
                ttk.Combobox(form, textvariable=var, values=field_def[2],
                             width=26, state="readonly").grid(row=i, column=1)
            self.add_vars[label] = var

        # Set default date
        self.add_vars["Date (YYYY-MM-DD) *"].set(datetime.date.today().strftime("%Y-%m-%d"))

        self.add_msg = tk.Label(form, text="", font=("Arial", 10), bg=CARD_COLOR)
        self.add_msg.grid(row=len(fields), column=0, columnspan=2, pady=8)

        tk.Button(form, text="💾  Save Record", font=("Arial", 11, "bold"),
                  bg=SUCCESS_COLOR, fg="white", relief="flat", padx=20, pady=8,
                  cursor="hand2", command=self._save_record).grid(row=len(fields)+1, column=0, columnspan=2)

    def _save_record(self):
        """Validate and save a new record using decision structures."""
        full_name = self.add_vars["Full Name *"].get().strip()
        gender    = self.add_vars["Gender *"].get()
        status    = self.add_vars["Status *"].get()
        contact   = self.add_vars["Contact"].get().strip()
        date_str  = self.add_vars["Date (YYYY-MM-DD) *"].get().strip()

        # Input validation
        if not full_name:
            self.add_msg.config(text="⚠ Full name is required.", fg=DANGER_COLOR); return
        if not gender:
            self.add_msg.config(text="⚠ Please select a gender.", fg=DANGER_COLOR); return
        if not status:
            self.add_msg.config(text="⚠ Please select a status.", fg=DANGER_COLOR); return
        try:
            datetime.date.fromisoformat(date_str)
        except ValueError:
            self.add_msg.config(text="⚠ Invalid date format (YYYY-MM-DD).", fg=DANGER_COLOR); return

        add_record(full_name, gender, status, contact or "N/A", date_str)
        self.add_msg.config(text="✓ Record saved successfully!", fg=SUCCESS_COLOR)
        self._load_records()

    # ── Reports Tab ───────────────────────────────────────────────

    def _build_reports_tab(self):
        tab = self.tab_reports
        container = tk.Frame(tab, bg=BG_COLOR)
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="📄 PDF Report Generation", font=("Arial", 16, "bold"),
                 bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=(0, 6))
        tk.Label(container, text="Select a report type to generate a downloadable PDF",
                 font=("Arial", 11), bg=BG_COLOR, fg="#555").pack(pady=(0, 20))

        btn_frame = tk.Frame(container, bg=BG_COLOR)
        btn_frame.pack()

        for period, label, color in [
            ("weekly",  "📅 Weekly Report",  "#2980b9"),
            ("monthly", "🗓 Monthly Report", "#8e44ad"),
            ("yearly",  "📆 Yearly Report",  "#16a085"),
        ]:
            tk.Button(btn_frame, text=label, font=("Arial", 12, "bold"),
                      bg=color, fg="white", relief="flat", padx=30, pady=14,
                      cursor="hand2", width=20,
                      command=lambda p=period: self._generate_report(p)).pack(pady=8)

        self.report_msg = tk.Label(container, text="", font=("Arial", 11),
                                   bg=BG_COLOR, fg=SUCCESS_COLOR, wraplength=400)
        self.report_msg.pack(pady=12)

    def _generate_report(self, period):
        """Generate and save a PDF report."""
        self.report_msg.config(text="⏳ Generating report...", fg=WARNING_COLOR)
        self.update()
        filepath = generate_pdf_report(period)
        if filepath:
            self.report_msg.config(
                text=f"✓ Report saved:\n{filepath}", fg=SUCCESS_COLOR)
        else:
            self.report_msg.config(
                text="⚠ Could not generate PDF.\nRun: pip install reportlab",
                fg=DANGER_COLOR)


# ─────────────────────────────────────────────
# MAIN APPLICATION
# ─────────────────────────────────────────────

class App(tk.Tk):
    """Main application controller."""

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1100x680")
        self.minsize(900, 600)
        self.configure(bg=BG_COLOR)
        self._show_login()

    def _show_login(self):
        self._clear()
        login = LoginPage(self, on_login_success=self._show_dashboard)
        login.pack(fill="both", expand=True)

    def _show_dashboard(self, username):
        self._clear()
        dash = Dashboard(self, username)
        dash.pack(fill="both", expand=True)

    def _clear(self):
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    init_database()
    app = App()
    app.mainloop()
