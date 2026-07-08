import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

# --- SETTINGS & THEME ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Color Palette
COLOR_BG = "#121212"        # Deep Black
COLOR_SIDEBAR = "#1f1f1f"   # Dark Grey
COLOR_ACCENT = "#1f6aa5"    # Blue
COLOR_TEXT = "#FFFFFF"      # White

class Database:
    def __init__(self):
        self.conn = sqlite3.connect("school_management.db")
        self.cursor = self.conn.cursor()
        self.initialize_db()

    def initialize_db(self):
        # Create Tables
        self.cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT, gender TEXT, class_name TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS teachers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT, subject TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS classes (id INTEGER PRIMARY KEY, class_name TEXT, teacher_name TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS fees (id INTEGER PRIMARY KEY, student_name TEXT, amount REAL, status TEXT, date TEXT)")
        
        # Updated Credentials: Username 'bhargavi', Password '040906'
        # We use INSERT OR REPLACE to ensure the existing admin account is updated if it exists
        self.cursor.execute("INSERT OR REPLACE INTO users (id, username, password) VALUES (1, 'bhargavi', '040906')")
        self.conn.commit()

    def query(self, sql, params=()):
        self.cursor.execute(sql, params)
        self.conn.commit()
        return self.cursor

class SchoolManagementApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("School Management System")
        self.geometry("1200x700")
        self.db = Database()
        
        # Grid Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.show_login()

    def clear_screen(self):
        for widget in self.winfo_children():
            widget.destroy()

    # --- LOGIN SCREEN ---
    def show_login(self):
        self.clear_screen()
        
        login_frame = ctk.CTkFrame(self, width=400, height=500, corner_radius=15, fg_color=COLOR_SIDEBAR)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(login_frame, text="SYSTEM LOGIN", font=("Segoe UI", 28, "bold"), text_color=COLOR_ACCENT).pack(pady=(50, 10))
        ctk.CTkLabel(login_frame, text="Please enter your credentials", font=("Segoe UI", 12), text_color="grey").pack(pady=(0, 30))

        self.user_ent = ctk.CTkEntry(login_frame, placeholder_text="Username", width=280, height=45)
        self.user_ent.pack(pady=10)
        
        self.pass_ent = ctk.CTkEntry(login_frame, placeholder_text="Password", show="*", width=280, height=45)
        self.pass_ent.pack(pady=10)

        ctk.CTkButton(login_frame, text="LOGIN", command=self.auth, width=280, height=50, font=("Segoe UI", 14, "bold")).pack(pady=40)

    def auth(self):
        u, p = self.user_ent.get(), self.pass_ent.get()
        res = self.db.query("SELECT * FROM users WHERE username=? AND password=?", (u, p)).fetchone()
        if res:
            self.setup_main_interface()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    # --- MAIN INTERFACE ---
    def setup_main_interface(self):
        self.clear_screen()
        
        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=COLOR_SIDEBAR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="SCHOOL\nMANAGER", font=("Segoe UI", 22, "bold"), text_color=COLOR_ACCENT).pack(pady=40)

        buttons = [
            ("Dashboard", "🏠", self.view_dashboard),
            ("Students", "🎓", lambda: self.view_module("students")),
            ("Teachers", "👨‍🏫", lambda: self.view_module("teachers")),
            ("Classes", "🏫", lambda: self.view_module("classes")),
            ("Fees", "💰", lambda: self.view_module("fees")),
        ]

        for text, icon, cmd in buttons:
            btn = ctk.CTkButton(self.sidebar, text=f"{icon}  {text}", command=cmd, 
                                height=50, fg_color="transparent", anchor="w", 
                                font=("Segoe UI", 14), hover_color="#333333")
            btn.pack(fill="x", padx=15, pady=5)

        ctk.CTkButton(self.sidebar, text="Logout", fg_color="transparent", text_color="#ff4444", 
                     command=self.show_login).pack(side="bottom", pady=20)

        # Content Area
        self.content_area = ctk.CTkFrame(self, corner_radius=0, fg_color=COLOR_BG)
        self.content_area.grid(row=0, column=1, sticky="nsew")
        
        self.view_dashboard()

    # --- DASHBOARD ---
    def view_dashboard(self):
        for w in self.content_area.winfo_children(): w.destroy()
        
        ctk.CTkLabel(self.content_area, text="System Overview", font=("Segoe UI", 30, "bold")).pack(anchor="w", padx=40, pady=(40, 30))
        
        container = ctk.CTkFrame(self.content_area, fg_color="transparent")
        container.pack(fill="x", padx=40)

        modules = [("Students", "students"), ("Teachers", "teachers"), ("Classes", "classes"), ("Fee Records", "fees")]
        
        for i, (name, table) in enumerate(modules):
            count = self.db.query(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
            card = ctk.CTkFrame(container, width=200, height=120, corner_radius=15, fg_color=COLOR_SIDEBAR)
            card.grid(row=0, column=i, padx=10)
            card.grid_propagate(False)
            
            ctk.CTkLabel(card, text=name, font=("Segoe UI", 14), text_color="grey").pack(pady=(15, 5))
            ctk.CTkLabel(card, text=str(count), font=("Segoe UI", 32, "bold"), text_color=COLOR_ACCENT).pack()

    # --- MODULE VIEW ---
    def view_module(self, module):
        for w in self.content_area.winfo_children(): w.destroy()
        
        header = ctk.CTkFrame(self.content_area, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=(40, 20))
        
        ctk.CTkLabel(header, text=f"{module.capitalize()} Registry", font=("Segoe UI", 26, "bold")).pack(side="left")
        
        # Search
        self.search_val = ctk.CTkEntry(header, placeholder_text=f"Search {module}...", width=250)
        self.search_val.pack(side="right", padx=10)
        ctk.CTkButton(header, text="Search", width=80, command=lambda: self.load_data(module)).pack(side="right")

        # Treeview Styling
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2b2b2b", foreground="white", fieldbackground="#2b2b2b", rowheight=35, borderwidth=0)
        style.configure("Treeview.Heading", background="#333333", foreground="white", relief="flat", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[('selected', COLOR_ACCENT)])

        cols = {
            "students": ("ID", "Name", "Email", "Phone", "Gender", "Class"),
            "teachers": ("ID", "Name", "Email", "Phone", "Subject"),
            "classes": ("ID", "Class Name", "Lead Teacher"),
            "fees": ("ID", "Student", "Amount", "Status", "Date")
        }[module]

        self.tree = ttk.Treeview(self.content_area, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=100)
        self.tree.pack(fill="both", expand=True, padx=40, pady=10)

        # Action Buttons
        btn_frame = ctk.CTkFrame(self.content_area, fg_color="transparent")
        btn_frame.pack(fill="x", padx=40, pady=20)
        
        ctk.CTkButton(btn_frame, text="+ Add Entry", fg_color="#2d8a4e", hover_color="#1e5c33", command=lambda: self.open_form(module)).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="✎ Edit", fg_color="#1f538d", command=lambda: self.open_form(module, edit=True)).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="🗑 Delete", fg_color="#c44b1c", hover_color="#8a3414", command=lambda: self.delete_data(module)).pack(side="left", padx=5)
        
        self.load_data(module)

    def load_data(self, module):
        for i in self.tree.get_children(): self.tree.delete(i)
        search = self.search_val.get()
        
        query_str = f"SELECT * FROM {module}"
        params = ()
        if search:
            col_name = "class_name" if module == "classes" else "student_name" if module == "fees" else "name"
            query_str += f" WHERE {col_name} LIKE ?"
            params = (f"%{search}%",)
            
        rows = self.db.query(query_str, params).fetchall()
        for row in rows:
            self.tree.insert("", "end", values=row)

    def delete_data(self, module):
        sel = self.tree.selection()
        if not sel: return
        idx = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this record?"):
            self.db.query(f"DELETE FROM {module} WHERE id=?", (idx,))
            self.load_data(module)

    def open_form(self, module, edit=False):
        form = ctk.CTkToplevel(self)
        form.title(f"{'Edit' if edit else 'Add'} {module}")
        form.geometry("400x550")
        form.attributes("-topmost", True)
        
        fields = {
            "students": ["Name", "Email", "Phone", "Gender", "Class"],
            "teachers": ["Name", "Email", "Phone", "Subject"],
            "classes": ["Class Name", "Teacher"],
            "fees": ["Student Name", "Amount", "Status", "Date"]
        }[module]

        entries = {}
        curr_id = None
        
        if edit:
            sel = self.tree.selection()
            if not sel: return form.destroy()
            data = self.tree.item(sel[0])['values']
            curr_id = data[0]

        for i, f in enumerate(fields):
            ctk.CTkLabel(form, text=f).pack(pady=(15, 0))
            e = ctk.CTkEntry(form, width=300)
            e.pack(pady=5)
            if edit: e.insert(0, data[i+1])
            entries[f] = e

        def save():
            vals = [e.get() for e in entries.values()]
            if "" in vals: return messagebox.showerror("Error", "All fields are required")
            
            if edit:
                cols = {
                    "students": "name=?, email=?, phone=?, gender=?, class_name=?",
                    "teachers": "name=?, email=?, phone=?, subject=?",
                    "classes": "class_name=?, teacher_name=?",
                    "fees": "student_name=?, amount=?, status=?, date=?"
                }[module]
                self.db.query(f"UPDATE {module} SET {cols} WHERE id=?", (*vals, curr_id))
            else:
                qs = ",".join(["?"] * len(vals))
                cols = {
                    "students": "name, email, phone, gender, class_name",
                    "teachers": "name, email, phone, subject",
                    "classes": "class_name, teacher_name",
                    "fees": "student_name, amount, status, date"
                }[module]
                self.db.query(f"INSERT INTO {module} ({cols}) VALUES ({qs})", tuple(vals))
            
            form.destroy()
            self.load_data(module)

        ctk.CTkButton(form, text="Save Record", command=save, width=300, height=40).pack(pady=30)

if __name__ == "__main__":
    app = SchoolManagementApp()
    app.mainloop()