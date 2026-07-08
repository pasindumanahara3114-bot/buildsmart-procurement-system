import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta
import hashlib
import webbrowser
import os

# Define color palette for professional QS presentation
BG_COLOR = "#f4f6f9"
PRIMARY_COLOR = "#1e293b"  # Sleek dark slate
ACCENT_COLOR = "#0284c7"   # Professional blue
TEXT_COLOR = "#0f172a"
WHITE = "#ffffff"

# =========================================================================
# DATABASE CONNECTION CONFIGURATION (MODULE 1)
# =========================================================================
DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = "1234"
DB_DATABASE = "buildsmart_procurement"

class ProcurementApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Automated Material Procurement & Supplier Comparison System")
        self.root.geometry("1200x820")
        self.root.configure(bg=BG_COLOR)
        
        # Database Connection Configuration loaded from global variables
        self.db_config = {
            "host": DB_HOST,
            "user": DB_USER,
            "password": DB_PASSWORD,
            "database": DB_DATABASE
        }
        
        # Mapping dictionaries
        self.project_mapping = {}      # {"Project Name": project_id}
        self.req_mapping = {}          # {"Request ID - Material Name": request_id}
        self.supplier_mapping = {}     # {"Supplier Name": supplier_id}
        
        # Session state variables
        self.current_user = None
        self.current_role = None
        self.active_quotes = []
        
        self.setup_styles()
        
        # Step 1: Open Login Screen First
        self.show_login_screen()
        
    def setup_styles(self):
        """Configure widget styling for a modern look."""
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure Notebook (Tabs)
        style.configure("TNotebook", background=BG_COLOR, borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[15, 6])
        style.map("TNotebook.Tab",
                  background=[("selected", PRIMARY_COLOR), ("!selected", WHITE)],
                  foreground=[("selected", WHITE), ("!selected", PRIMARY_COLOR)])
        
        # Configure Buttons
        style.configure("TButton", font=("Segoe UI", 10), padding=6, background=ACCENT_COLOR, foreground=WHITE)
        style.map("TButton", background=[("active", "#0369a1")])
        
        # Configure Labels and Entries
        style.configure("TLabel", background=WHITE, foreground=TEXT_COLOR, font=("Segoe UI", 10))
        style.configure("Header.TLabel", background=PRIMARY_COLOR, foreground=WHITE, font=("Segoe UI", 14, "bold"))
        
        # Configure Treeview (Database tables visualization)
        style.configure("Treeview", font=("Segoe UI", 9), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e2e8f0", foreground=TEXT_COLOR)

    # =========================================================================
    # LOGIN & ROLE-BASED ACCESS SCREEN (MODULE 6)
    # =========================================================================

    def show_login_screen(self):
        """Displays a secure login screen inside the main window."""
        # Create container frame
        self.login_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.login_frame.place(relx=0.5, rely=0.5, anchor="center", width=420, height=450)
        
        card = tk.Frame(self.login_frame, bg=WHITE, bd=1, relief="solid", padx=30, pady=30)
        card.pack(fill="both", expand=True)
        
        # System Brand Header
        tk.Label(card, text="BUILDSMART PROCURE", font=("Segoe UI", 16, "bold"), fg=PRIMARY_COLOR, bg=WHITE).pack(pady=(0, 5))
        tk.Label(card, text="Material Comparison & PO System", font=("Segoe UI", 10), fg="#6b7280", bg=WHITE).pack(pady=(0, 20))
        
        # Username Entry
        tk.Label(card, text="Username:", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=WHITE).pack(anchor="w", pady=4)
        self.username_var = tk.StringVar()
        entry_user = ttk.Entry(card, textvariable=self.username_var, font=("Segoe UI", 10), width=35)
        entry_user.pack(pady=4)
        
        # Password Entry
        tk.Label(card, text="Password:", font=("Segoe UI", 10), fg=TEXT_COLOR, bg=WHITE).pack(anchor="w", pady=4)
        self.password_var = tk.StringVar()
        entry_pass = ttk.Entry(card, textvariable=self.password_var, show="*", font=("Segoe UI", 10), width=35)
        entry_pass.pack(pady=4)
        
        # Login Button
        btn_login = ttk.Button(card, text="SECURE LOGIN", command=self.handle_login, width=33)
        btn_login.pack(pady=20)
        
        # Demo Logins Help panel (for project presentation)
        help_frame = tk.LabelFrame(card, text=" Demo Credentials (Username / Pass) ", bg="#f8fafc", font=("Segoe UI", 8, "bold"), fg="#475569")
        help_frame.pack(fill="x", pady=(10, 0))
        
        demo_text = (
            "• Admin: admin / admin123\n"
            "• Quantity Surveyor: qs_john / qs123\n"
            "• Procurement Officer: procure_lisa / procure123\n"
            "• Project Manager: pm_robert / pm123\n"
            "• Supplier: supplier_steel / steel123"
        )
        tk.Label(help_frame, text=demo_text, justify="left", font=("Consolas", 8), bg="#f8fafc", fg="#475569").pack(padx=10, pady=5)

    def handle_login(self):
        """Verifies username and password using secure SHA-256 matching."""
        username = self.username_var.get().strip()
        plain_password = self.password_var.get()
        
        if not username or not plain_password:
            messagebox.showerror("Login Failed", "Username and Password fields cannot be blank.")
            return
            
        # Hash password in python to match stored database hash
        password_hash = hashlib.sha256(plain_password.encode()).hexdigest()
        
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            
            # Secure parameterized query prevents SQL injection
            sql = "SELECT password_hash, role FROM users WHERE username = %s;"
            cursor.execute(sql, (username,))
            row = cursor.fetchone()
            
            if row:
                stored_hash, role = row
                if stored_hash == password_hash:
                    # Successful login
                    self.current_user = username
                    self.current_role = role
                    
                    messagebox.showinfo("Access Granted", f"Welcome, {username}!\nRole: {role}")
                    
                    # Remove Login screen
                    self.login_frame.destroy()
                    
                    # Open Dashboard with permissions
                    self.build_main_dashboard()
                else:
                    messagebox.showerror("Access Denied", "Incorrect Password.")
            else:
                messagebox.showerror("Access Denied", "User does not exist.")
                
        except Error as e:
            messagebox.showerror("Database Connection Error", f"Cannot authenticate user: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def build_main_dashboard(self):
        """Builds tabs and restricts accessibility based on User Role."""
        # Top banner showing login info
        info_banner = tk.Frame(self.root, bg=PRIMARY_COLOR, height=35)
        info_banner.pack(fill="x")
        
        lbl_user_info = tk.Label(
            info_banner, 
            text=f"Logged in as: {self.current_user} ({self.current_role})", 
            font=("Segoe UI", 9, "bold"), 
            fg="#93c5fd", 
            bg=PRIMARY_COLOR
        )
        lbl_user_info.pack(side="left", padx=15, pady=6)
        
        btn_logout = tk.Button(
            info_banner,
            text="LOGOUT",
            command=self.handle_logout,
            font=("Segoe UI", 8, "bold"),
            bg="#dc2626",
            fg=WHITE,
            bd=0,
            cursor="hand2",
            padx=10
        )
        btn_logout.pack(side="right", padx=15, pady=5)

        self.create_tabs()
        
        # Load database references
        self.load_projects_list()
        self.load_requests_dropdown()
        self.load_suppliers_dropdown()
        self.load_comparison_requests()
        
        # Enforce Permissions based on roles
        self.enforce_role_permissions()

    def create_tabs(self):
        """Initializes the notebook and adds the three functional tabs."""
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab_request = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_quotations = tk.Frame(self.notebook, bg=BG_COLOR)
        self.tab_comparison = tk.Frame(self.notebook, bg=BG_COLOR)
        
        self.notebook.add(self.tab_request, text="Material Requests")
        self.notebook.add(self.tab_quotations, text="Supplier Quotations")
        self.notebook.add(self.tab_comparison, text="Supplier Comparison & PO")
        
        self.setup_material_request_tab()
        self.setup_supplier_quotation_tab()
        self.setup_comparison_tab()

    def enforce_role_permissions(self):
        """Locks tabs that are outside the logged-in user's workflow scope."""
        # By default, all tabs are active. We selectively disable based on role.
        # Tab index 0: Material Request, 1: Supplier Quotations, 2: Supplier Comparison & PO
        
        if self.current_role == "Quantity Surveyor":
            # QS can only submit Requisitions
            self.notebook.tab(1, state="disabled")
            self.notebook.tab(2, state="disabled")
            self.notebook.select(0)
            
        elif self.current_role == "Procurement Officer" or self.current_role == "Supplier":
            # Procurement Officers and Suppliers submit and manage quotations
            self.notebook.tab(0, state="disabled")
            self.notebook.tab(2, state="disabled")
            self.notebook.select(1)
            
        elif self.current_role == "Project Manager":
            # PMs view the comparison matrix and approve POs
            self.notebook.tab(0, state="disabled")
            self.notebook.tab(1, state="disabled")
            self.notebook.select(2)
            
        elif self.current_role == "Administrator":
            # Admin has full access to all tabs
            self.notebook.select(0)

    def handle_logout(self):
        """Clears sessions, destroys dashboard layout, and re-displays Login screen."""
        confirm = messagebox.askyesno("Confirm Logout", "Are you sure you want to log out?")
        if not confirm:
            return
            
        # Clean up dashboard elements
        for widget in self.root.winfo_children():
            widget.destroy()
            
        self.current_user = None
        self.current_role = None
        
        # Reopen Login Screen
        self.show_login_screen()

    # =========================================================================
    # TAB 1: MATERIAL REQUEST SYSTEM
    # =========================================================================
    
    def setup_material_request_tab(self):
        title_frame = tk.Frame(self.tab_request, bg=PRIMARY_COLOR, height=50)
        title_frame.pack(fill="x")
        title_label = ttk.Label(title_frame, text="  Material Requisition Entry (Quantity Surveyor)", style="Header.TLabel")
        title_label.pack(side="left", pady=10)
        
        form_frame = tk.Frame(self.tab_request, bg=WHITE, bd=1, relief="solid")
        form_frame.pack(fill="x", padx=15, pady=15)
        
        self.req_id_var = tk.StringVar()
        self.project_var = tk.StringVar()
        self.mat_name_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.specification_var = tk.StringVar()
        self.unit_var = tk.StringVar()
        self.qty_var = tk.StringVar()
        self.date_var = tk.StringVar(value=datetime.today().strftime('%Y-%m-%d'))
        self.priority_var = tk.StringVar(value="Medium")
        self.requested_by_var = tk.StringVar()
        self.remarks_var = tk.StringVar()
        
        # Form Grid Layout
        ttk.Label(form_frame, text="Material ID (Auto):").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.entry_id = ttk.Entry(form_frame, textvariable=self.req_id_var, state="readonly", width=25)
        self.entry_id.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Project Name * :").grid(row=0, column=2, padx=10, pady=8, sticky="e")
        self.combo_project = ttk.Combobox(form_frame, textvariable=self.project_var, state="readonly", width=23)
        self.combo_project.grid(row=0, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Material Name * :").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.mat_name_var, width=25).grid(row=1, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Category :").grid(row=1, column=2, padx=10, pady=8, sticky="e")
        self.combo_cat = ttk.Combobox(form_frame, textvariable=self.category_var, values=["Civil", "Structural", "Electrical", "Plumbing", "Finishes"], width=23)
        self.combo_cat.grid(row=1, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Unit * :").grid(row=2, column=0, padx=10, pady=8, sticky="e")
        self.combo_unit = ttk.Combobox(form_frame, textvariable=self.unit_var, values=["Bags", "Tons", "Cubes", "Meters", "Nos", "Liters"], width=23)
        self.combo_unit.grid(row=2, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Required Qty * :").grid(row=2, column=2, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.qty_var, width=25).grid(row=2, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Required Date * :").grid(row=3, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.date_var, width=25).grid(row=3, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Priority * :").grid(row=3, column=2, padx=10, pady=8, sticky="e")
        self.combo_priority = ttk.Combobox(form_frame, textvariable=self.priority_var, values=["Low", "Medium", "High"], state="readonly", width=23)
        self.combo_priority.grid(row=3, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Requested By * :").grid(row=4, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.requested_by_var, width=25).grid(row=4, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Specification :").grid(row=4, column=2, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.specification_var, width=25).grid(row=4, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Remarks :").grid(row=5, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.remarks_var, width=25).grid(row=5, column=1, padx=10, pady=8, columnspan=3, sticky="we")

        # Action Buttons Frame
        btn_frame = tk.Frame(self.tab_request, bg=BG_COLOR)
        btn_frame.pack(fill="x", padx=15, pady=5)
        
        ttk.Button(btn_frame, text="New / Clear", command=self.clear_request_form).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Save Request", command=self.save_request).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update Request", command=self.update_request).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete Request", command=self.delete_request).pack(side="left", padx=5)
        
        # Search Container
        search_label = ttk.Label(btn_frame, text="Search Request ID:", background=BG_COLOR)
        search_label.pack(side="left", padx=(100, 5))
        self.search_var = tk.StringVar()
        self.entry_search = ttk.Entry(btn_frame, textvariable=self.search_var, width=10)
        self.entry_search.pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Search", command=self.search_request).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Refresh Table", command=self.load_requests_table).pack(side="left", padx=5)

        # Table Grid (Treeview)
        table_frame = tk.Frame(self.tab_request, bg=WHITE)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        columns = ("material_id", "project_name", "material_name", "category", "unit", "qty", "req_date", "priority", "requested_by", "status")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree.heading("material_id", text="ID")
        self.tree.heading("project_name", text="Project Name")
        self.tree.heading("material_name", text="Material Name")
        self.tree.heading("category", text="Category")
        self.tree.heading("unit", text="Unit")
        self.tree.heading("qty", text="Qty Required")
        self.tree.heading("req_date", text="Req. Date")
        self.tree.heading("priority", text="Priority")
        self.tree.heading("requested_by", text="Requested By")
        self.tree.heading("status", text="Status")
        
        self.tree.column("material_id", width=40, anchor="center")
        self.tree.column("project_name", width=150, anchor="w")
        self.tree.column("material_name", width=130, anchor="w")
        self.tree.column("category", width=80, anchor="center")
        self.tree.column("unit", width=60, anchor="center")
        self.tree.column("qty", width=90, anchor="center")
        self.tree.column("req_date", width=80, anchor="center")
        self.tree.column("priority", width=70, anchor="center")
        self.tree.column("requested_by", width=100, anchor="w")
        self.tree.column("status", width=80, anchor="center")
        
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        
        self.tree.bind("<Double-1>", self.on_table_row_select)

    # =========================================================================
    # TAB 2: SUPPLIER QUOTATION ENTRY
    # =========================================================================
    
    def setup_supplier_quotation_tab(self):
        """Designs the Supplier Quotation Interface."""
        title_frame = tk.Frame(self.tab_quotations, bg=PRIMARY_COLOR, height=50)
        title_frame.pack(fill="x")
        title_label = ttk.Label(title_frame, text="  Supplier Quotation Entry (Procurement Officer / Supplier)", style="Header.TLabel")
        title_label.pack(side="left", pady=10)
        
        form_frame = tk.Frame(self.tab_quotations, bg=WHITE, bd=1, relief="solid")
        form_frame.pack(fill="x", padx=15, pady=15)
        
        self.quote_id_var = tk.StringVar()
        self.quote_req_var = tk.StringVar()
        self.quote_supplier_var = tk.StringVar()
        self.supplier_type_var = tk.StringVar()
        self.supplier_rating_var = tk.StringVar()
        self.unit_price_var = tk.StringVar()
        self.quote_qty_var = tk.StringVar()
        self.delivery_days_var = tk.StringVar()
        self.warranty_var = tk.StringVar(value="0")
        self.availability_var = tk.StringVar(value="In Stock")
        self.shipping_cost_var = tk.StringVar(value="0.00")
        self.custom_duty_var = tk.StringVar(value="0.00")
        self.discount_var = tk.StringVar(value="0.00")
        self.tax_var = tk.StringVar(value="0.00")
        self.total_calculated_cost_var = tk.StringVar(value="0.00")
        
        # Form Layout
        ttk.Label(form_frame, text="Material Request * :").grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.combo_quote_req = ttk.Combobox(form_frame, textvariable=self.quote_req_var, state="readonly", width=25)
        self.combo_quote_req.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        self.combo_quote_req.bind("<<ComboboxSelected>>", self.on_quote_request_selected)
        
        ttk.Label(form_frame, text="Supplier Name * :").grid(row=0, column=2, padx=10, pady=8, sticky="e")
        self.combo_quote_supplier = ttk.Combobox(form_frame, textvariable=self.quote_supplier_var, state="readonly", width=25)
        self.combo_quote_supplier.grid(row=0, column=3, padx=10, pady=8, sticky="w")
        self.combo_quote_supplier.bind("<<ComboboxSelected>>", self.on_supplier_selected)
        
        ttk.Label(form_frame, text="Supplier Type:").grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.entry_sup_type = ttk.Entry(form_frame, textvariable=self.supplier_type_var, state="readonly", width=27)
        self.entry_sup_type.grid(row=1, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Global Rating:").grid(row=1, column=2, padx=10, pady=8, sticky="e")
        self.entry_sup_rating = ttk.Entry(form_frame, textvariable=self.supplier_rating_var, state="readonly", width=27)
        self.entry_sup_rating.grid(row=1, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Unit Price * :").grid(row=2, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.unit_price_var, width=27).grid(row=2, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Quantity Quoted * :").grid(row=2, column=2, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.quote_qty_var, width=27).grid(row=2, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Delivery (Days) * :").grid(row=3, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.delivery_days_var, width=27).grid(row=3, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Warranty (Months):").grid(row=3, column=2, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.warranty_var, width=27).grid(row=3, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Availability:").grid(row=4, column=0, padx=10, pady=8, sticky="e")
        self.combo_avail = ttk.Combobox(form_frame, textvariable=self.availability_var, values=["In Stock", "Out of Stock", "2-Week Lead Time", "4-Week Lead Time"], state="readonly", width=25)
        self.combo_avail.grid(row=4, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Discount Amount (-):").grid(row=4, column=2, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.discount_var, width=27).grid(row=4, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Shipping Cost (+):").grid(row=5, column=0, padx=10, pady=8, sticky="e")
        self.entry_shipping = ttk.Entry(form_frame, textvariable=self.shipping_cost_var, width=27)
        self.entry_shipping.grid(row=5, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Customs Duty (+):").grid(row=5, column=2, padx=10, pady=8, sticky="e")
        self.entry_custom_duty = ttk.Entry(form_frame, textvariable=self.custom_duty_var, width=27)
        self.entry_custom_duty.grid(row=5, column=3, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Tax Amount (+):").grid(row=6, column=0, padx=10, pady=8, sticky="e")
        ttk.Entry(form_frame, textvariable=self.tax_var, width=27).grid(row=6, column=1, padx=10, pady=8, sticky="w")
        
        ttk.Label(form_frame, text="Total Cost (DDP) * :").grid(row=6, column=2, padx=10, pady=8, sticky="e")
        self.entry_total_calculated = ttk.Entry(form_frame, textvariable=self.total_calculated_cost_var, state="readonly", font=("Segoe UI", 10, "bold"), foreground=ACCENT_COLOR, width=27)
        self.entry_total_calculated.grid(row=6, column=3, padx=10, pady=8, sticky="w")
        
        # Action Buttons
        btn_frame = tk.Frame(self.tab_quotations, bg=BG_COLOR)
        btn_frame.pack(fill="x", padx=15, pady=5)
        
        ttk.Button(btn_frame, text="Clear Form", command=self.clear_quotation_form).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Calculate Total", command=self.calculate_total_cost_action).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Add Quotation", command=self.save_quotation).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update Quotation", command=self.update_quotation).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete Quotation", command=self.delete_quotation).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="Refresh Table", command=self.load_quotations_table).pack(side="right", padx=5)

        # Table Grid
        table_frame = tk.Frame(self.tab_quotations, bg=WHITE)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        columns = ("quotation_id", "material_id", "material_name", "supplier_name", "supplier_type", "unit_price", "qty", "delivery_days", "total_calculated")
        self.tree_quotes = ttk.Treeview(table_frame, columns=columns, show="headings")
        
        self.tree_quotes.heading("quotation_id", text="Quote ID")
        self.tree_quotes.heading("material_id", text="Req. ID")
        self.tree_quotes.heading("material_name", text="Material Name")
        self.tree_quotes.heading("supplier_name", text="Supplier Name")
        self.tree_quotes.heading("supplier_type", text="Type")
        self.tree_quotes.heading("unit_price", text="Unit Price")
        self.tree_quotes.heading("qty", text="Qty")
        self.tree_quotes.heading("delivery_days", text="Delivery (Days)")
        self.tree_quotes.heading("total_calculated", text="Total Cost (DDP)")
        
        self.tree_quotes.column("quotation_id", width=60, anchor="center")
        self.tree_quotes.column("material_id", width=60, anchor="center")
        self.tree_quotes.column("material_name", width=150, anchor="w")
        self.tree_quotes.column("supplier_name", width=150, anchor="w")
        self.tree_quotes.column("supplier_type", width=85, anchor="center")
        self.tree_quotes.column("unit_price", width=95, anchor="e")
        self.tree_quotes.column("qty", width=65, anchor="center")
        self.tree_quotes.column("delivery_days", width=100, anchor="center")
        self.tree_quotes.column("total_calculated", width=120, anchor="e")
        
        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree_quotes.yview)
        self.tree_quotes.configure(yscrollcommand=scroll.set)
        self.tree_quotes.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        
        self.tree_quotes.bind("<Double-1>", self.on_quotation_row_select)

    # =========================================================================
    # TAB 3: SUPPLIER COMPARISON, AUTOMATED RANKING & PO GENERATION
    # =========================================================================
    
    def setup_comparison_tab(self):
        """Designs the comparison matrix, ranking cards, and PO generator interface."""
        title_frame = tk.Frame(self.tab_comparison, bg=PRIMARY_COLOR, height=50)
        title_frame.pack(fill="x")
        title_label = ttk.Label(title_frame, text="  Supplier Quotation Comparison Matrix & PO Generator", style="Header.TLabel")
        title_label.pack(side="left", pady=10)
        
        main_container = tk.Frame(self.tab_comparison, bg=BG_COLOR)
        main_container.pack(fill="both", expand=True, padx=10, pady=10)
        
        left_panel = tk.Frame(main_container, bg=BG_COLOR)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        right_panel = tk.Frame(main_container, bg=BG_COLOR, width=400)
        right_panel.pack(side="right", fill="both", expand=False)
        right_panel.pack_propagate(False)
        
        # --- LEFT PANEL: SELECTOR & TREEVIEW MATRIX ---
        selector_card = tk.Frame(left_panel, bg=WHITE, bd=1, relief="solid")
        selector_card.pack(fill="x", pady=(0, 10))
        
        ttk.Label(selector_card, text="Select Requisition to Compare:").pack(side="left", padx=10, pady=12)
        self.compare_req_var = tk.StringVar()
        self.combo_compare_req = ttk.Combobox(selector_card, textvariable=self.compare_req_var, state="readonly", width=35)
        self.combo_compare_req.pack(side="left", padx=5, pady=12)
        self.combo_compare_req.bind("<<ComboboxSelected>>", self.on_compare_request_selected)
        
        btn_compare_now = ttk.Button(selector_card, text="Compare & Rank Suppliers", command=self.on_compare_button_click)
        btn_compare_now.pack(side="left", padx=5, pady=12)
        
        ttk.Label(selector_card, text="Sort By:").pack(side="left", padx=(15, 5), pady=12)
        self.sort_criterion_var = tk.StringVar(value="Total Cost")
        self.combo_sort = ttk.Combobox(selector_card, textvariable=self.sort_criterion_var, values=["Total Cost", "Delivery Time", "Supplier Rating"], state="readonly", width=15)
        self.combo_sort.pack(side="left", padx=5, pady=12)
        self.combo_sort.bind("<<ComboboxSelected>>", self.on_sort_changed)
        
        matrix_card = tk.Frame(left_panel, bg=WHITE, bd=1, relief="solid")
        matrix_card.pack(fill="both", expand=True)
        
        columns = ("rank", "supplier_name", "supplier_type", "total_cost", "delivery_days", "rating", "warranty", "availability")
        self.tree_matrix = ttk.Treeview(matrix_card, columns=columns, show="headings")
        
        self.tree_matrix.heading("rank", text="Rank")
        self.tree_matrix.heading("supplier_name", text="Supplier Name")
        self.tree_matrix.heading("supplier_type", text="Type")
        self.tree_matrix.heading("total_cost", text="Total Landed Cost (DDP)")
        self.tree_matrix.heading("delivery_days", text="Delivery (Days)")
        self.tree_matrix.heading("rating", text="Rating")
        self.tree_matrix.heading("warranty", text="Warranty (Mo)")
        self.tree_matrix.heading("availability", text="Availability")
        
        self.tree_matrix.column("rank", width=50, anchor="center")
        self.tree_matrix.column("supplier_name", width=150, anchor="w")
        self.tree_matrix.column("supplier_type", width=80, anchor="center")
        self.tree_matrix.column("total_cost", width=150, anchor="e")
        self.tree_matrix.column("delivery_days", width=100, anchor="center")
        self.tree_matrix.column("rating", width=60, anchor="center")
        self.tree_matrix.column("warranty", width=90, anchor="center")
        self.tree_matrix.column("availability", width=100, anchor="center")
        
        scroll = ttk.Scrollbar(matrix_card, orient="vertical", command=self.tree_matrix.yview)
        self.tree_matrix.configure(yscrollcommand=scroll.set)
        self.tree_matrix.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        
        # --- RIGHT PANEL: HIGHLIGHTS & MANAGER APPROVAL PO GENERATOR ---
        scrollable_container = tk.Canvas(right_panel, bg=BG_COLOR, highlightthickness=0)
        scrollable_container.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=scrollable_container.yview)
        scrollable_container.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        
        right_content_frame = tk.Frame(scrollable_container, bg=BG_COLOR)
        scrollable_container.create_window((0, 0), window=right_content_frame, anchor="nw", width=380)
        
        def configure_scroll(event):
            scrollable_container.configure(scrollregion=scrollable_container.bbox("all"))
        right_content_frame.bind("<Configure>", configure_scroll)
        
        # 1. Rankings Highlight Frame
        ranking_card = tk.LabelFrame(right_content_frame, text=" Supplier Rankings ", bg=WHITE, font=("Segoe UI", 10, "bold"), fg=PRIMARY_COLOR)
        ranking_card.pack(fill="x", padx=10, pady=5)
        
        self.lbl_best_cost = ttk.Label(ranking_card, text="Lowest Cost: No data", font=("Segoe UI", 9), foreground="#16a34a", background=WHITE)
        self.lbl_best_cost.pack(anchor="w", padx=10, pady=4)
        
        self.lbl_best_delivery = ttk.Label(ranking_card, text="Fastest: No data", font=("Segoe UI", 9), foreground="#ea580c", background=WHITE)
        self.lbl_best_delivery.pack(anchor="w", padx=10, pady=4)
        
        self.lbl_best_rating = ttk.Label(ranking_card, text="Highest Rated: No data", font=("Segoe UI", 9), foreground="#854d0e", background=WHITE)
        self.lbl_best_rating.pack(anchor="w", padx=10, pady=4)
        
        # 2. Recommended Summary Box
        rec_frame = tk.LabelFrame(right_content_frame, text=" 🤖 Analysis & Recommendation ", bg=WHITE, font=("Segoe UI", 10, "bold"), fg=ACCENT_COLOR)
        rec_frame.pack(fill="x", padx=10, pady=5)
        self.txt_recommendation = tk.Text(rec_frame, wrap="word", font=("Segoe UI", 9), height=5, bg="#f0f9ff", bd=0)
        self.txt_recommendation.pack(fill="x", padx=10, pady=10)
        self.txt_recommendation.insert("1.0", "Select a requisition to analyze.")
        self.txt_recommendation.configure(state="disabled")
        
        # 3. Manager Approval & Auto PO Generation Frame
        approval_card = tk.LabelFrame(right_content_frame, text=" Manager Approval & PO Generator ", bg=WHITE, font=("Segoe UI", 10, "bold"), fg=PRIMARY_COLOR)
        approval_card.pack(fill="x", padx=10, pady=5)
        
        # Variables for Approval & PO
        self.po_supplier_var = tk.StringVar()
        self.po_approved_by_var = tk.StringVar()
        self.po_payment_terms_var = tk.StringVar(value="Net 30 Days")
        self.po_delivery_due_var = tk.StringVar()
        self.po_total_cost_var = tk.StringVar()
        
        # Inputs Layout (Grid)
        ttk.Label(approval_card, text="Approve Supplier:").grid(row=0, column=0, padx=10, pady=6, sticky="e")
        self.combo_po_supplier = ttk.Combobox(approval_card, textvariable=self.po_supplier_var, state="readonly", width=22)
        self.combo_po_supplier.grid(row=0, column=1, padx=10, pady=6, sticky="w")
        self.combo_po_supplier.bind("<<ComboboxSelected>>", self.on_po_supplier_selected)
        
        ttk.Label(approval_card, text="Approved By * :").grid(row=1, column=0, padx=10, pady=6, sticky="e")
        ttk.Entry(approval_card, textvariable=self.po_approved_by_var, width=24).grid(row=1, column=1, padx=10, pady=6, sticky="w")
        
        ttk.Label(approval_card, text="Payment Terms:").grid(row=2, column=0, padx=10, pady=6, sticky="e")
        ttk.Entry(approval_card, textvariable=self.po_payment_terms_var, width=24).grid(row=2, column=1, padx=10, pady=6, sticky="w")
        
        ttk.Label(approval_card, text="Delivery Due:").grid(row=3, column=0, padx=10, pady=6, sticky="e")
        ttk.Entry(approval_card, textvariable=self.po_delivery_due_var, width=24).grid(row=3, column=1, padx=10, pady=6, sticky="w")
        
        ttk.Label(approval_card, text="Grand Total (Landed):").grid(row=4, column=0, padx=10, pady=6, sticky="e")
        ttk.Entry(approval_card, textvariable=self.po_total_cost_var, state="readonly", width=24).grid(row=4, column=1, padx=10, pady=6, sticky="w")
        
        btn_po = ttk.Button(approval_card, text="Approve & Generate PO Report", command=self.generate_purchase_order_action)
        btn_po.grid(row=5, column=0, columnspan=2, padx=10, pady=15)

    # =========================================================================
    # CORE COMPARISON, RANKING & PO GENERATION LOGIC (TAB 3)
    # =========================================================================

    def load_comparison_requests(self):
        """Loads all requests that have quotations in the DB."""
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            query = """
                SELECT DISTINCT mr.material_id, mr.material_name 
                FROM material_requests mr
                JOIN supplier_quotations sq ON mr.material_id = sq.material_id;
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            
            compare_list = []
            for mid, name in rows:
                compare_list.append(f"{mid} - {name}")
                
            self.combo_compare_req['values'] = compare_list
            
        except Error as e:
            print(f"Error loading comparison requests: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def on_compare_button_click(self):
        """Triggers the comparison and ranking logic."""
        self.on_compare_request_selected(None)

    def on_compare_request_selected(self, event):
        selected_display = self.compare_req_var.get()
        if not selected_display:
            return
            
        material_id = int(selected_display.split(" - ")[0])
        
        # Load quotes from DB
        self.load_quotations_for_comparison(material_id)
        
        # Dynamically calculate rankings and update Treeview
        self.update_comparison_display()
        
        # Populate the "Approved Supplier" dropdown list with the bidders
        bidders = [q["supplier_name"] for q in self.active_quotes]
        self.combo_po_supplier['values'] = bidders
        
        # Pre-select the lowest cost supplier automatically as a smart default!
        if self.active_quotes:
            best_cost_quote = min(self.active_quotes, key=lambda x: x['total_cost'])
            self.po_supplier_var.set(best_cost_quote["supplier_name"])
            self.on_po_supplier_selected(None)

    def load_quotations_for_comparison(self, material_id):
        self.active_quotes = []
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            
            query = """
                SELECT sq.quotation_id, s.supplier_name, s.supplier_type, sq.unit_price, 
                       sq.delivery_time_days, s.global_rating, sq.total_calculated_cost, 
                       sq.warranty_months, sq.availability_status, s.supplier_id
                FROM supplier_quotations sq
                JOIN suppliers s ON sq.supplier_id = s.supplier_id
                WHERE sq.material_id = %s;
            """
            cursor.execute(query, (material_id,))
            rows = cursor.fetchall()
            
            for row in rows:
                self.active_quotes.append({
                    "quotation_id": row[0],
                    "supplier_name": row[1],
                    "supplier_type": row[2],
                    "unit_price": float(row[3]),
                    "delivery_time_days": int(row[4]),
                    "global_rating": float(row[5]),
                    "total_cost": float(row[6]),
                    "warranty_months": int(row[7]),
                    "availability_status": row[8],
                    "supplier_id": row[9]
                })
                
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to retrieve quotes: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def update_comparison_display(self):
        if not self.active_quotes:
            for item in self.tree_matrix.get_children():
                self.tree_matrix.delete(item)
            self.lbl_best_cost.config(text="Lowest Cost: No data")
            self.lbl_best_delivery.config(text="Fastest: No data")
            self.lbl_best_rating.config(text="Highest Rated: No data")
            return
            
        criterion = self.sort_criterion_var.get()
        if criterion == "Total Cost":
            sorted_quotes = sorted(self.active_quotes, key=lambda x: x['total_cost'])
        elif criterion == "Delivery Time":
            sorted_quotes = sorted(self.active_quotes, key=lambda x: x['delivery_time_days'])
        elif criterion == "Supplier Rating":
            sorted_quotes = sorted(self.active_quotes, key=lambda x: x['global_rating'], reverse=True)
        else:
            sorted_quotes = self.active_quotes
            
        for item in self.tree_matrix.get_children():
            self.tree_matrix.delete(item)
            
        for index, q in enumerate(sorted_quotes, start=1):
            rank_str = f"{index} (Best)" if index == 1 else f"{index}"
            self.tree_matrix.insert("", "end", values=(
                rank_str,
                q["supplier_name"],
                q["supplier_type"],
                f"Rs. {q['total_cost']:,.2f}",
                f"{q['delivery_time_days']} Days",
                f"{q['global_rating']} / 5.0",
                f"{q['warranty_months']} Mon",
                q["availability_status"]
            ))
            
        # Extract Rankings & Highlights [Feature 4]
        best_cost_quote = min(self.active_quotes, key=lambda x: x['total_cost'])
        self.lbl_best_cost.config(text=f"Lowest Cost: {best_cost_quote['supplier_name']} - Rs. {best_cost_quote['total_cost']:,.2f}")
        
        best_delivery_quote = min(self.active_quotes, key=lambda x: x['delivery_time_days'])
        self.lbl_best_delivery.config(text=f"Fastest: {best_delivery_quote['supplier_name']} - {best_delivery_quote['delivery_time_days']} Days")
        
        best_rating_quote = max(self.active_quotes, key=lambda x: x['global_rating'])
        self.lbl_best_rating.config(text=f"Highest Rated: {best_rating_quote['supplier_name']} - {best_rating_quote['global_rating']} / 5.0")
        
        # Recommendations
        rec_text = f"ANALYSIS REPORT:\n"
        rec_text += f"• Best Economic Choice: {best_cost_quote['supplier_name']} (Total Cost: Rs. {best_cost_quote['total_cost']:,.2f}).\n"
        rec_text += f"• Best Schedule Choice: {best_delivery_quote['supplier_name']} (Delivers in {best_delivery_quote['delivery_time_days']} days).\n\n"
        
        if best_cost_quote['supplier_name'] == best_delivery_quote['supplier_name']:
            rec_text += f"RECOMMENDATION:\nWe strongly recommend selecting {best_cost_quote['supplier_name']} because they offer BOTH the lowest landed cost and the fastest delivery speed."
        else:
            rec_text += f"RECOMMENDATION:\nWe recommend selecting {best_cost_quote['supplier_name']} for optimal cost savings (Rs. {best_cost_quote['total_cost']:,.2f}).\n"
            rec_text += f"CRITICAL PATH NOTE: If delivery speed is urgent, select {best_delivery_quote['supplier_name']} to save {best_cost_quote['delivery_time_days'] - best_delivery_quote['delivery_time_days']} days, but at a premium cost difference of Rs. {best_delivery_quote['total_cost'] - best_cost_quote['total_cost']:,.2f}."
            
        self.txt_recommendation.configure(state="normal")
        self.txt_recommendation.delete("1.0", "end")
        self.txt_recommendation.insert("1.0", rec_text)
        self.txt_recommendation.configure(state="disabled")

    def on_sort_changed(self, event):
        self.update_comparison_display()

    def on_po_supplier_selected(self, event):
        selected_sup_name = self.po_supplier_var.get()
        if not selected_sup_name:
            return
        selected_quote = next((q for q in self.active_quotes if q["supplier_name"] == selected_sup_name), None)
        if selected_quote:
            self.po_total_cost_var.set(f"Rs. {selected_quote['total_cost']:,.2f}")
            delivery_days = selected_quote["delivery_time_days"]
            due_date = datetime.today() + timedelta(days=delivery_days)
            self.po_delivery_due_var.set(due_date.strftime('%Y-%m-%d'))

    def generate_purchase_order_action(self):
        selected_display = self.compare_req_var.get()
        if not selected_display:
            messagebox.showerror("Selection Error", "Please select a Requisition to Approve first.")
            return
        material_id = int(selected_display.split(" - ")[0])
        supplier_name = self.po_supplier_var.get()
        if not supplier_name:
            messagebox.showerror("Selection Error", "Please select a Supplier to Approve.")
            return
        approved_by = self.po_approved_by_var.get().strip()
        if not approved_by:
            messagebox.showerror("Validation Error", "Please specify who is approving this PO.")
            return
        due_date_str = self.po_delivery_due_var.get().strip()
        try:
            datetime.strptime(due_date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Validation Error", "Delivery Due Date must be in YYYY-MM-DD format.")
            return
            
        selected_quote = next((q for q in self.active_quotes if q["supplier_name"] == supplier_name), None)
        if not selected_quote:
            return
            
        po_number = f"PO-{datetime.today().strftime('%Y%m%d')}-{material_id}{selected_quote['supplier_id']}"
        
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            connection.start_transaction()
            
            po_sql = """
                INSERT INTO purchase_orders 
                (po_number, material_id, supplier_id, quotation_id, delivery_due_date, approved_by, payment_terms, grand_total) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
            """
            po_val = (
                po_number,
                material_id,
                selected_quote["supplier_id"],
                selected_quote["quotation_id"],
                due_date_str,
                approved_by,
                self.po_payment_terms_var.get().strip(),
                selected_quote["total_cost"]
            )
            cursor.execute(po_sql, po_val)
            
            req_sql = "UPDATE material_requests SET status = 'Approved' WHERE material_id = %s;"
            cursor.execute(req_sql, (material_id,))
            
            connection.commit()
            messagebox.showinfo("Success", f"Requisition Approved!\nPO Generated Successfully: {po_number}")
            
            # Export PO report and open browser
            self.export_po_html_report(po_number, material_id, selected_quote, approved_by, due_date_str)
            
            # Reset lists
            self.load_requests_table()
            self.load_requests_dropdown()
            self.load_comparison_requests()
            self.clear_request_form()
            
        except Error as e:
            if 'connection' in locals() and connection.is_connected():
                connection.rollback()
            messagebox.showerror("Database Transaction Error", f"Approval failed: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def export_po_html_report(self, po_number, material_id, quote, approved_by, due_date_str):
        req_details = {}
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            query = """
                SELECT mr.material_name, mr.category, mr.specification, mr.unit, 
                       mr.required_quantity, p.project_name 
                FROM material_requests mr
                LEFT JOIN projects p ON mr.project_id = p.project_id
                WHERE mr.material_id = %s;
            """
            cursor.execute(query, (material_id,))
            row = cursor.fetchone()
            if row:
                req_details = {
                    "mat_name": row[0],
                    "category": row[1],
                    "specification": row[2],
                    "unit": row[3],
                    "qty": row[4],
                    "project": row[5]
                }
        except Error as e:
            print(f"Error fetching PO details: {e}")
            return
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()
                
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Purchase Order {po_number}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            color: #1f2937;
            background-color: #ffffff;
            margin: 0;
            padding: 40px;
        }}
        .po-container {{
            max-width: 800px;
            margin: 0 auto;
            border: 1px solid #e5e7eb;
            padding: 30px;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        }}
        .po-header {{
            display: flex;
            justify-content: space-between;
            border-bottom: 2px solid #1e293b;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .po-header h1 {{
            color: #1e293b;
            margin: 0;
            font-size: 28px;
            letter-spacing: -0.5px;
        }}
        .company-details {{
            text-align: right;
            font-size: 13px;
            color: #4b5563;
        }}
        .po-meta {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }}
        .meta-card {{
            background-color: #f9fafb;
            border: 1px solid #f3f4f6;
            padding: 15px;
            border-radius: 4px;
        }}
        .meta-card h3 {{
            margin-top: 0;
            margin-bottom: 8px;
            color: #4b5563;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .meta-card p {{
            margin: 4px 0;
            font-size: 14px;
        }}
        table.po-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
        }}
        table.po-table th {{
            background-color: #1e293b;
            color: #ffffff;
            font-size: 13px;
            font-weight: 600;
            text-align: left;
            padding: 10px;
        }}
        table.po-table td {{
            border-bottom: 1px solid #e5e7eb;
            padding: 12px 10px;
            font-size: 14px;
        }}
        .total-box {{
            float: right;
            width: 300px;
            margin-bottom: 30px;
        }}
        .total-row {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            font-size: 14px;
        }}
        .grand-total {{
            font-weight: bold;
            font-size: 16px;
            border-top: 2px solid #1e293b;
            padding-top: 10px;
            color: #0284c7;
        }}
        .po-footer {{
            clear: both;
            border-top: 1px solid #e5e7eb;
            padding-top: 20px;
            margin-top: 40px;
            font-size: 12px;
            color: #6b7280;
        }}
        .po-signature {{
            display: flex;
            justify-content: space-between;
            margin-top: 50px;
        }}
        .sig-line {{
            width: 200px;
            border-top: 1px solid #1f2937;
            text-align: center;
            padding-top: 5px;
            font-size: 13px;
        }}
        @media print {{
            body {{ padding: 0; }}
            .po-container {{ border: none; box-shadow: none; padding: 0; }}
        }}
    </style>
</head>
<body>
    <div class="po-container">
        <div class="po-header">
            <div>
                <h1>BUILDSMART CONSTRUCTIONS</h1>
                <p style="margin: 4px 0; color:#6b7280; font-size:14px;">Material Procurement Department</p>
            </div>
            <div class="company-details">
                <p><strong>PO Number:</strong> {po_number}</p>
                <p><strong>Date:</strong> {datetime.today().strftime('%Y-%m-%d')}</p>
                <p><strong>Project:</strong> {req_details.get('project', 'N/A')}</p>
            </div>
        </div>
        
        <div class="po-meta">
            <div class="meta-card">
                <h3>Supplier Details</h3>
                <p><strong>{quote['supplier_name']}</strong></p>
                <p>Type: {quote['supplier_type']} Supplier</p>
                <p>Availability: {quote['availability_status']}</p>
                <p>Warranty: {quote['warranty_months']} Months</p>
            </div>
            <div class="meta-card">
                <h3>Delivery & Payment Terms</h3>
                <p><strong>Delivery Due Date:</strong> {due_date_str}</p>
                <p><strong>Payment Terms:</strong> {self.po_payment_terms_var.get()}</p>
                <p><strong>Approval Authority:</strong> {approved_by}</p>
                <p><strong>Status:</strong> Approved & Issued</p>
            </div>
        </div>
        
        <table class="po-table">
            <thead>
                <tr>
                    <th>Material ID</th>
                    <th>Material Name & Specification</th>
                    <th>Unit</th>
                    <th>Quantity</th>
                    <th style="text-align: right;">Unit Price</th>
                    <th style="text-align: right;">Total Landed Cost</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="text-align: center;">{material_id}</td>
                    <td>
                        <strong>{req_details.get('mat_name', 'N/A')}</strong><br>
                        <span style="font-size: 12px; color: #6b7280;">{req_details.get('specification', 'N/A')}</span>
                    </td>
                    <td>{req_details.get('unit', 'N/A')}</td>
                    <td style="text-align: center;">{req_details.get('qty', 'N/A')}</td>
                    <td style="text-align: right;">Rs. {quote['unit_price']:,.2f}</td>
                    <td style="text-align: right;">Rs. {quote['total_cost']:,.2f}</td>
                </tr>
            </tbody>
        </table>
        
        <div class="total-box">
            <div class="total-row">
                <span>Subtotal (Qty x Price):</span>
                <span>Rs. {(req_details.get('qty', 0) * quote['unit_price']):,.2f}</span>
            </div>
            <div class="total-row">
                <span>International Duties & Shipping:</span>
                <span>Rs. {(quote.get('shipping_cost', 0) + quote.get('custom_duty', 0)):,.2f}</span>
            </div>
            <div class="total-row">
                <span>Tax Amount:</span>
                <span>Rs. {quote.get('tax_amount', 0):,.2f}</span>
            </div>
            <div class="total-row">
                <span>Discounts:</span>
                <span>- Rs. {quote.get('discount', 0):,.2f}</span>
            </div>
            <div class="total-row grand-total">
                <span>GRAND TOTAL (DDP):</span>
                <span>Rs. {quote['total_cost']:,.2f}</span>
            </div>
        </div>
        
        <div class="po-signature">
            <div>
                <p>Prepared By</p>
                <div class="sig-line" style="margin-top: 40px;">Quantity Surveyor</div>
            </div>
            <div>
                <p>Approved By</p>
                <div class="sig-line" style="margin-top: 40px;">{approved_by} (Project Manager)</div>
            </div>
        </div>
        
        <div class="po-footer">
            <p><strong>Terms and Conditions:</strong></p>
            <p>1. The material must be delivered strictly on or before the specified delivery due date: {due_date_str}.</p>
            <p>2. Payment will be processed within the agreed terms: {self.po_payment_terms_var.get()}.</p>
            <p>3. Goods found defective or not conforming to specification will be returned at supplier's expense.</p>
        </div>
    </div>
</body>
</html>
"""
        file_path = os.path.abspath(f"d:\\tashen\\{po_number}.html")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(html_content)
            
        print(f"PO report written to {file_path}")
        webbrowser.open(f"file:///{file_path}")

    # =========================================================================
    # TAB 2 WIDGET HANDLERS
    # =========================================================================

    def load_quotations_table(self):
        for item in self.tree_quotes.get_children():
            self.tree_quotes.delete(item)
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            query = """
                SELECT sq.quotation_id, sq.material_id, mr.material_name, s.supplier_name, 
                       s.supplier_type, sq.unit_price, sq.delivery_time_days, 
                       sq.total_calculated_cost 
                FROM supplier_quotations sq
                JOIN material_requests mr ON sq.material_id = mr.material_id
                JOIN suppliers s ON sq.supplier_id = s.supplier_id
                ORDER BY sq.quotation_id DESC;
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            for row in rows:
                row_list = list(row)
                row_list[5] = f"{row_list[5]:,.2f}"
                row_list[7] = f"{row_list[7]:,.2f}"
                self.tree_quotes.insert("", "end", values=row_list)
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def on_quote_request_selected(self, event):
        selected_display = self.quote_req_var.get()
        material_id = self.req_mapping.get(selected_display)
        if not material_id:
            return
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT required_quantity FROM material_requests WHERE material_id = %s;", (material_id,))
            row = cursor.fetchone()
            if row:
                self.quote_qty_var.set(str(row[0]))
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def on_supplier_selected(self, event):
        supplier_name = self.combo_quote_supplier.get()
        supplier_id = self.supplier_mapping.get(supplier_name)
        if not supplier_id:
            return
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT supplier_type, global_rating, compliance_status FROM suppliers WHERE supplier_id = %s;", (supplier_id,))
            row = cursor.fetchone()
            if row:
                stype, rating, compliance = row
                if compliance == "Blacklisted":
                    messagebox.showerror("Compliance Block", f"WARNING: {supplier_name} is Blacklisted.")
                    self.quote_supplier_var.set("")
                    self.supplier_type_var.set("")
                    self.supplier_rating_var.set("")
                    return
                self.supplier_type_var.set(stype)
                self.supplier_rating_var.set(str(rating))
                
                if stype == "Local":
                    self.shipping_cost_var.set("0.00")
                    self.custom_duty_var.set("0.00")
                    self.entry_shipping.configure(state="disabled")
                    self.entry_custom_duty.configure(state="disabled")
                else:
                    self.entry_shipping.configure(state="normal")
                    self.entry_custom_duty.configure(state="normal")
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def calculate_total_cost(self):
        try:
            qty = int(self.quote_qty_var.get())
            unit_price = float(self.unit_price_var.get())
            discount = float(self.discount_var.get() or 0.0)
            tax = float(self.tax_var.get() or 0.0)
            base = qty * unit_price
            if self.supplier_type_var.get() == "Overseas":
                shipping = float(self.shipping_cost_var.get() or 0.0)
                duty = float(self.custom_duty_var.get() or 0.0)
                total = base + shipping + duty + tax - discount
            else:
                total = base + tax - discount
            return round(total, 2)
        except ValueError:
            return None

    def calculate_total_cost_action(self):
        total = self.calculate_total_cost()
        if total is not None:
            self.total_calculated_cost_var.set(f"{total:.2f}")
        else:
            messagebox.showerror("Calculation Error", "Please enter valid numbers.")

    def validate_quotation_inputs(self):
        if not self.quote_req_var.get():
            messagebox.showerror("Validation Error", "Please select a Material Request.")
            return False
        if not self.quote_supplier_var.get():
            messagebox.showerror("Validation Error", "Please select a Supplier.")
            return False
        try:
            qty = int(self.quote_qty_var.get())
            if qty <= 0:
                messagebox.showerror("Validation Error", "Quantity must be greater than 0.")
                return False
        except ValueError:
            messagebox.showerror("Validation Error", "Quantity must be a valid whole number.")
            return False
        try:
            price = float(self.unit_price_var.get())
            if price < 0:
                messagebox.showerror("Validation Error", "Unit Price cannot be negative.")
                return False
        except ValueError:
            messagebox.showerror("Validation Error", "Unit Price must be a number.")
            return False
        try:
            days = int(self.delivery_days_var.get())
            if days <= 0:
                messagebox.showerror("Validation Error", "Delivery days must be greater than 0.")
                return False
        except ValueError:
            messagebox.showerror("Validation Error", "Delivery days must be a whole number.")
            return False
        return True

    def save_quotation(self):
        if not self.validate_quotation_inputs():
            return
        total_cost = self.calculate_total_cost()
        if total_cost is None:
            return
        self.total_calculated_cost_var.set(f"{total_cost:.2f}")
        material_id = self.req_mapping.get(self.quote_req_var.get())
        supplier_id = self.supplier_mapping.get(self.quote_supplier_var.get())
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            sql = """
                INSERT INTO supplier_quotations 
                (material_id, supplier_id, unit_price, delivery_time_days, shipping_cost, 
                 custom_duty, discount, tax_amount, total_calculated_cost, warranty_months, availability_status) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
            """
            val = (
                material_id,
                supplier_id,
                float(self.unit_price_var.get()),
                int(self.delivery_days_var.get()),
                float(self.shipping_cost_var.get() or 0.0),
                float(self.custom_duty_var.get() or 0.0),
                float(self.discount_var.get() or 0.0),
                float(self.tax_var.get() or 0.0),
                total_cost,
                int(self.warranty_var.get() or 0),
                self.availability_var.get()
            )
            cursor.execute(sql, val)
            connection.commit()
            
            messagebox.showinfo("Success", "Supplier Quotation added successfully!")
            self.clear_quotation_form()
            self.load_quotations_table()
            self.load_comparison_requests()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to save: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def update_quotation(self):
        quote_id = self.quote_id_var.get()
        if not quote_id:
            messagebox.showwarning("Warning", "Select a quotation first.")
            return
        if not self.validate_quotation_inputs():
            return
        total_cost = self.calculate_total_cost()
        material_id = self.req_mapping.get(self.quote_req_var.get())
        supplier_id = self.supplier_mapping.get(self.quote_supplier_var.get())
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            sql = """
                UPDATE supplier_quotations 
                SET material_id = %s, supplier_id = %s, unit_price = %s, delivery_time_days = %s, 
                    shipping_cost = %s, custom_duty = %s, discount = %s, tax_amount = %s, 
                    total_calculated_cost = %s, warranty_months = %s, availability_status = %s 
                WHERE quotation_id = %s;
            """
            val = (
                material_id,
                supplier_id,
                float(self.unit_price_var.get()),
                int(self.delivery_days_var.get()),
                float(self.shipping_cost_var.get() or 0.0),
                float(self.custom_duty_var.get() or 0.0),
                float(self.discount_var.get() or 0.0),
                float(self.tax_var.get() or 0.0),
                total_cost,
                int(self.warranty_var.get() or 0),
                self.availability_var.get(),
                int(quote_id)
            )
            cursor.execute(sql, val)
            connection.commit()
            messagebox.showinfo("Success", f"Quotation ID {quote_id} updated!")
            self.clear_quotation_form()
            self.load_quotations_table()
            self.load_comparison_requests()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to update: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def delete_quotation(self):
        quote_id = self.quote_id_var.get()
        if not quote_id:
            messagebox.showwarning("Warning", "Select a quotation first.")
            return
        confirm = messagebox.askyesno("Confirm Delete", f"Delete Quotation ID {quote_id}?")
        if not confirm:
            return
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("DELETE FROM supplier_quotations WHERE quotation_id = %s;", (int(quote_id),))
            connection.commit()
            messagebox.showinfo("Success", "Deleted successfully.")
            self.clear_quotation_form()
            self.load_quotations_table()
            self.load_comparison_requests()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to delete: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def clear_quotation_form(self):
        self.quote_id_var.set("")
        self.quote_req_var.set("")
        self.quote_supplier_var.set("")
        self.supplier_type_var.set("")
        self.supplier_rating_var.set("")
        self.unit_price_var.set("")
        self.quote_qty_var.set("")
        self.delivery_days_var.set("")
        self.warranty_var.set("0")
        self.availability_var.set("In Stock")
        self.shipping_cost_var.set("0.00")
        self.custom_duty_var.set("0.00")
        self.discount_var.set("0.00")
        self.tax_var.set("0.00")
        self.total_calculated_cost_var.set("0.00")
        self.entry_shipping.configure(state="normal")
        self.entry_custom_duty.configure(state="normal")

    def on_quotation_row_select(self, event):
        selected_item = self.tree_quotes.focus()
        if not selected_item:
            return
        values = self.tree_quotes.item(selected_item)['values']
        if not values:
            return
        quote_id = values[0]
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            query = """
                SELECT sq.quotation_id, sq.material_id, mr.material_name, s.supplier_name, 
                       s.supplier_type, s.global_rating, sq.unit_price, sq.quantity, 
                       sq.delivery_time_days, sq.shipping_cost, sq.custom_duty, 
                       sq.discount, sq.tax_amount, sq.total_calculated_cost, 
                       sq.warranty_months, sq.availability_status
                FROM supplier_quotations sq
                JOIN material_requests mr ON sq.material_id = mr.material_id
                JOIN suppliers s ON sq.supplier_id = s.supplier_id
                WHERE sq.quotation_id = %s;
            """
            cursor.execute(query, (int(quote_id),))
            row = cursor.fetchone()
            if row:
                self.quote_id_var.set(str(row[0]))
                self.quote_req_var.set(f"{row[1]} - {row[2]}")
                self.quote_supplier_var.set(row[3])
                self.supplier_type_var.set(row[4])
                self.supplier_rating_var.set(str(row[5]))
                self.unit_price_var.set(str(row[6]))
                self.quote_qty_var.set(str(row[7]))
                self.delivery_days_var.set(str(row[8]))
                
                stype = row[4]
                if stype == "Local":
                    self.entry_shipping.configure(state="disabled")
                    self.entry_custom_duty.configure(state="disabled")
                else:
                    self.entry_shipping.configure(state="normal")
                    self.entry_custom_duty.configure(state="normal")
                    
                self.shipping_cost_var.set(str(row[9]))
                self.custom_duty_var.set(str(row[10]))
                self.discount_var.set(str(row[11]))
                self.tax_var.set(str(row[12]))
                self.total_calculated_cost_var.set(str(row[13]))
                self.warranty_var.set(str(row[14]))
                self.availability_var.set(row[15] if row[15] else "In Stock")
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    # =========================================================================
    # REUSABLE DATABASE HELPERS (RE-CALLED WHEN TAB SWITCHES)
    # =========================================================================

    def load_projects_list(self):
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT project_id, project_name FROM projects;")
            rows = cursor.fetchall()
            
            project_names = []
            self.project_mapping = {}
            for pid, name in rows:
                project_names.append(name)
                self.project_mapping[name] = pid
            self.combo_project['values'] = project_names
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def load_requests_dropdown(self):
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT material_id, material_name FROM material_requests WHERE status = 'Pending';")
            rows = cursor.fetchall()
            
            req_names = []
            self.req_mapping = {}
            for mid, name in rows:
                display_str = f"{mid} - {name}"
                req_names.append(display_str)
                self.req_mapping[display_str] = mid
            self.combo_quote_req['values'] = req_names
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def load_suppliers_dropdown(self):
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("SELECT supplier_id, supplier_name FROM suppliers;")
            rows = cursor.fetchall()
            
            sup_names = []
            self.supplier_mapping = {}
            for sid, name in rows:
                sup_names.append(name)
                self.supplier_mapping[name] = sid
            self.combo_quote_supplier['values'] = sup_names
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def load_requests_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            query = """
                SELECT mr.material_id, p.project_name, mr.material_name, mr.category, 
                       mr.unit, mr.required_quantity, mr.required_date, mr.priority, 
                       mr.requested_by, mr.status 
                FROM material_requests mr
                LEFT JOIN projects p ON mr.project_id = p.project_id
                ORDER BY mr.material_id DESC;
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", "end", values=row)
        except Error as e:
            print(f"Error: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def validate_inputs(self):
        if not self.project_var.get():
            messagebox.showerror("Validation Error", "Please select a Project Name.")
            return False
        if not self.mat_name_var.get().strip():
            messagebox.showerror("Validation Error", "Material Name cannot be blank.")
            return False
        if not self.unit_var.get().strip():
            messagebox.showerror("Validation Error", "Please specify a Unit.")
            return False
        if not self.requested_by_var.get().strip():
            messagebox.showerror("Validation Error", "Please specify who is requesting the material.")
            return False
        try:
            qty = int(self.qty_var.get())
            if qty <= 0:
                messagebox.showerror("Validation Error", "Quantity must be greater than 0.")
                return False
        except ValueError:
            messagebox.showerror("Validation Error", "Quantity must be a valid whole number.")
            return False
        try:
            date_str = self.date_var.get().strip()
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Validation Error", "Required Date must be in YYYY-MM-DD format.")
            return False
        return True

    def save_request(self):
        if not self.validate_inputs():
            return
        project_name = self.project_var.get()
        project_id = self.project_mapping.get(project_name)
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            sql = """
                INSERT INTO material_requests 
                (project_id, material_name, category, specification, unit, required_quantity, required_date, priority, requested_by, remarks, status) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending');
            """
            val = (
                project_id,
                self.mat_name_var.get().strip(),
                self.category_var.get().strip(),
                self.specification_var.get().strip(),
                self.unit_var.get().strip(),
                int(self.qty_var.get()),
                self.date_var.get().strip(),
                self.priority_var.get(),
                self.requested_by_var.get().strip(),
                self.remarks_var.get().strip()
            )
            cursor.execute(sql, val)
            connection.commit()
            
            messagebox.showinfo("Success", "Material Request saved successfully!")
            self.clear_request_form()
            self.load_requests_table()
            self.load_requests_dropdown()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to save: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def update_request(self):
        req_id = self.req_id_var.get()
        if not req_id:
            messagebox.showwarning("Warning", "Select a request from the table first.")
            return
        if not self.validate_inputs():
            return
        project_name = self.project_var.get()
        project_id = self.project_mapping.get(project_name)
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            sql = """
                UPDATE material_requests 
                SET project_id = %s, material_name = %s, category = %s, specification = %s, 
                    unit = %s, required_quantity = %s, required_date = %s, priority = %s, 
                    requested_by = %s, remarks = %s 
                WHERE material_id = %s;
            """
            val = (
                project_id,
                self.mat_name_var.get().strip(),
                self.category_var.get().strip(),
                self.specification_var.get().strip(),
                self.unit_var.get().strip(),
                int(self.qty_var.get()),
                self.date_var.get().strip(),
                self.priority_var.get(),
                self.requested_by_var.get().strip(),
                self.remarks_var.get().strip(),
                int(req_id)
            )
            cursor.execute(sql, val)
            connection.commit()
            messagebox.showinfo("Success", f"Request ID {req_id} updated successfully!")
            self.clear_request_form()
            self.load_requests_table()
            self.load_requests_dropdown()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to update: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def delete_request(self):
        req_id = self.req_id_var.get()
        if not req_id:
            messagebox.showwarning("Warning", "Select a request to delete.")
            return
        confirm = messagebox.askyesno("Confirm Delete", f"Delete Request ID {req_id}?")
        if not confirm:
            return
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            cursor.execute("DELETE FROM material_requests WHERE material_id = %s;", (int(req_id),))
            connection.commit()
            
            messagebox.showinfo("Success", f"Request ID {req_id} deleted.")
            self.clear_request_form()
            self.load_requests_table()
            self.load_requests_dropdown()
            self.load_quotations_table()
            self.load_comparison_requests()
        except Error as e:
            messagebox.showerror("Database Error", f"Failed to delete: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def search_request(self):
        search_id = self.search_var.get().strip()
        if not search_id:
            return
        try:
            req_id_int = int(search_id)
        except ValueError:
            messagebox.showerror("Input Error", "Request ID must be a number.")
            return
        try:
            connection = mysql.connector.connect(**self.db_config)
            cursor = connection.cursor()
            query = """
                SELECT mr.material_id, p.project_name, mr.material_name, mr.category, 
                       mr.specification, mr.unit, mr.required_quantity, mr.required_date, 
                       mr.priority, mr.requested_by, mr.remarks
                FROM material_requests mr
                LEFT JOIN projects p ON mr.project_id = p.project_id
                WHERE mr.material_id = %s;
            """
            cursor.execute(query, (req_id_int,))
            row = cursor.fetchone()
            if row:
                self.req_id_var.set(str(row[0]))
                self.project_var.set(row[1] if row[1] else "")
                self.mat_name_var.set(row[2])
                self.category_var.set(row[3] if row[3] else "")
                self.specification_var.set(row[4] if row[4] else "")
                self.unit_var.set(row[5])
                self.qty_var.set(str(row[6]))
                self.date_var.set(str(row[7]) if row[7] else "")
                self.priority_var.set(row[8])
                self.requested_by_var.set(row[9] if row[9] else "")
                self.remarks_var.set(row[10] if row[10] else "")
                
                for item in self.tree.get_children():
                    if int(self.tree.item(item)['values'][0]) == req_id_int:
                        self.tree.selection_set(item)
                        self.tree.see(item)
                        break
            else:
                messagebox.showinfo("Not Found", f"No request with ID: {search_id}")
        except Error as e:
            messagebox.showerror("Database Error", f"Search failed: {e}")
        finally:
            if 'connection' in locals() and connection.is_connected():
                cursor.close()
                connection.close()

    def clear_request_form(self):
        self.req_id_var.set("")
        self.project_var.set("")
        self.mat_name_var.set("")
        self.category_var.set("")
        self.specification_var.set("")
        self.unit_var.set("")
        self.qty_var.set("")
        self.date_var.set(datetime.today().strftime('%Y-%m-%d'))
        self.priority_var.set("Medium")
        self.requested_by_var.set("")
        self.remarks_var.set("")
        self.search_var.set("")

    def on_table_row_select(self, event):
        selected_item = self.tree.focus()
        if not selected_item:
            return
        values = self.tree.item(selected_item)['values']
        if not values:
            return
        selected_id = values[0]
        self.search_var.set(str(selected_id))
        self.search_request()

if __name__ == "__main__":
    root = tk.Tk()
    app = ProcurementApp(root)
    root.mainloop()
