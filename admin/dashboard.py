import tkinter as tk
from tkinter import messagebox
import tkinter.ttk as ttk
import datetime

# Import ti db.py di root folder
try:
    from db import execute_query
except ImportError:
    def execute_query(q, fetch=False): return []

# ─── THEME COLORS (1:1 JEUNG GAMBAR 1.PNG) ───────────────────────────────────
CLR_PRIMARY    = "#01593C"  # Dark Green Sidebar
CLR_HOVER      = "#01442E"  # Darker Green for Hover
CLR_ACCENT     = "#027351"  # Emerald Green
CLR_BG         = "#F8F9FA"  # Light Grey Background
CLR_WHITE      = "#FFFFFF"
CLR_TEXT_MAIN  = "#1C1E21"
CLR_TEXT_SOFT  = "#606770"
CLR_DANGER     = "#E74C3C"

class AdminDashboard(tk.Toplevel):
    def __init__(self, master, admin_data: dict):
        super().__init__(master)
        self.master = master
        self.admin_data = admin_data
        self.active_frame = None
        self.sidebar_btns = {}

        self.title("Admin Dashboard — SMKN 13 Bandung")
        self.geometry("1200x750")
        self.configure(bg=CLR_BG)
        
        # Center window on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (1200 // 2)
        y = (self.winfo_screenheight() // 2) - (750 // 2)
        self.geometry(f"1200x750+{x}+{y}")

        self._init_styles()
        self._build_sidebar()
        
        # Container keur eusi konten (di katuhu)
        self.content_area = tk.Frame(self, bg=CLR_BG)
        self.content_area.pack(side="left", fill="both", expand=True)

        self._navigate("home")
        self.grab_set()

    def _init_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=45, font=("Segoe UI", 10), 
                        background=CLR_WHITE, fieldbackground=CLR_WHITE, borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), 
                        background="#F1F3F5", foreground=CLR_TEXT_MAIN, relief="flat")
        style.map("Treeview", background=[('selected', '#E8F5E9')], foreground=[('selected', CLR_PRIMARY)])

    def _build_sidebar(self):
        self.sidebar = tk.Frame(self, bg=CLR_PRIMARY, width=260)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Brand Logo Section
        brand_f = tk.Frame(self.sidebar, bg=CLR_PRIMARY, pady=40)
        brand_f.pack(fill="x")
        tk.Label(brand_f, text="Admin Panel", font=("Segoe UI", 18, "bold"),
                 bg=CLR_PRIMARY, fg=CLR_WHITE).pack(anchor="w", padx=30)
        tk.Label(brand_f, text="Growth Mode • Active", font=("Segoe UI", 9),
                 bg=CLR_PRIMARY, fg="#A0C4B8").pack(anchor="w", padx=30)

        # Navigation Buttons
        menus = [
            ("📊  Dashboard", "home"),
            ("📦  Inventory", "barang"),
            ("📑  Transactions", "konfirmasi"),
        ]

        for label, key in menus:
            btn = tk.Button(
                self.sidebar, text=label, font=("Segoe UI", 10),
                anchor="w", bg=CLR_PRIMARY, fg="#D1D1D1",
                relief="flat", bd=0, padx=30, pady=15,
                cursor="hand2", activebackground=CLR_HOVER,
                activeforeground=CLR_WHITE,
                command=lambda k=key: self._navigate(k)
            )
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=CLR_HOVER) if b['bg'] != CLR_HOVER else None)
            btn.bind("<Leave>", lambda e, b=btn, k=key: b.config(bg=CLR_PRIMARY) if self.active_key != k else None)
            self.sidebar_btns[key] = btn

        # Logout at bottom
        tk.Button(self.sidebar, text="🚪  Logout", font=("Segoe UI", 10),
                  bg=CLR_PRIMARY, fg="#FF8A80", relief="flat", bd=0,
                  anchor="w", padx=30, pady=20, 
                  command=self._logout).pack(side="bottom", fill="x")

    def _navigate(self, key: str):
        self.active_key = key
        # Reset colors
        for k, btn in self.sidebar_btns.items():
            if k == key:
                btn.config(bg=CLR_HOVER, fg=CLR_WHITE)
            else:
                btn.config(bg=CLR_PRIMARY, fg="#D1D1D1")

        if self.active_frame:
            self.active_frame.destroy()

        # Routing logic
        if key == "home":
            self.active_frame = HomeDashboard(self.content_area, self)
            self.active_frame.pack(fill="both", expand=True)
        elif key == "barang":
            from admin.barang import BarangPanel
            self.active_frame = BarangPanel(self.content_area, self)
            self.active_frame.pack(fill="both", expand=True)
        elif key == "konfirmasi":
            from admin.konfirmasi import KonfirmasiPanel
            self.active_frame = KonfirmasiPanel(self.content_area, self)
            self.active_frame.pack(fill="both", expand=True)

    def _logout(self):
        if messagebox.askyesno("Logout", "Yakin bade kaluar?", parent=self):
            self.destroy()
            self.master.deiconify()

class HomeDashboard(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=CLR_BG)
        self.dashboard = dashboard
        self._build_content()

    def _build_content(self):
        # Header Area
        header = tk.Frame(self, bg=CLR_BG, padx=40, pady=35)
        header.pack(fill="x")
        
        tk.Label(header, text="Current Order Overview", font=("Segoe UI", 22, "bold"),
                 bg=CLR_BG, fg=CLR_TEXT_MAIN).pack(side="left")
        
        # Badge-style date
        date_now = datetime.datetime.now().strftime("%A, %d %b %Y")
        tk.Label(header, text=date_now, font=("Segoe UI", 9, "bold"),
                 bg="#E9ECEF", fg=CLR_TEXT_SOFT, padx=15, pady=5).pack(side="right")

        # Stats Card Container
        stats_frame = tk.Frame(self, bg=CLR_BG, padx=35)
        stats_frame.pack(fill="x")

        def fetch_val(q):
            try:
                res = execute_query(q, fetch=True)
                if not res: return 0
                return res[0][0] if isinstance(res[0], (list, tuple)) else list(res[0].values())[0]
            except: return 0

        card_configs = [
            ("Total Products", "SELECT COUNT(*) FROM barang", "#1A73E8"),
            ("Pending Orders", "SELECT COUNT(*) FROM pesanan WHERE status='pending'", "#F2994A"),
            ("Completed", "SELECT COUNT(*) FROM pesanan WHERE status='diterima'", "#27AE60")
        ]

        for i, (title, query, color) in enumerate(card_configs):
            card = tk.Frame(stats_frame, bg=CLR_WHITE, highlightthickness=1, 
                            highlightbackground="#E0E0E0", width=250, height=120)
            card.grid(row=0, column=i, padx=10, sticky="nsew")
            card.pack_propagate(False)
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=title, font=("Segoe UI", 10), bg=CLR_WHITE, fg=CLR_TEXT_SOFT).pack(pady=(25, 0))
            tk.Label(card, text=fetch_val(query), font=("Segoe UI", 24, "bold"), 
                     bg=CLR_WHITE, fg=color).pack()

        # Recent Transactions Section
        table_container = tk.Frame(self, bg=CLR_WHITE, highlightthickness=1, 
                                   highlightbackground="#E0E0E0", padx=30, pady=30)
        table_container.pack(fill="both", expand=True, padx=45, pady=40)

        tk.Label(table_container, text="Recent Transactions History", font=("Segoe UI", 12, "bold"),
                 bg=CLR_WHITE, fg=CLR_TEXT_MAIN).pack(anchor="w", pady=(0, 20))

        cols = ("ID", "Date", "Total Amount", "Status")
        tv = ttk.Treeview(table_container, columns=cols, show="headings")
        
        for col in cols:
            tv.heading(col, text=col)
            tv.column(col, anchor="center", width=180)
        
        tv.pack(fill="both", expand=True)

        # Data Injector
        try:
            rows = execute_query("SELECT id_pesanan, tanggal, total_harga, status FROM pesanan ORDER BY tanggal DESC LIMIT 8", fetch=True)
            for r in rows:
                d_id = r["id_pesanan"] if isinstance(r, dict) else r[0]
                d_tgl = r["tanggal"] if isinstance(r, dict) else r[1]
                d_val = r["total_harga"] if isinstance(r, dict) else r[2]
                d_st  = r["status"] if isinstance(r, dict) else r[3]
                
                status_color = "#F2994A" if d_st.lower() == 'pending' else "#27AE60"
                tv.insert("", "end", values=(f"#{d_id}", d_tgl, f"Rp {d_val:,.0f}", d_st.upper()))
        except:
            pass