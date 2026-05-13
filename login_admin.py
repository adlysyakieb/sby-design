import tkinter as tk
from tkinter import messagebox
import hashlib
from db import execute_query

# --- PALETTE WARNA MODERN (Emerald & Slate) ---
BG_MAIN      = "#F8FAFC"  # Background luar
CARD_BG      = "#FFFFFF"  # Background kartu login
PRIMARY_EMER = "#065F46"  # Hijau Emerald (Sidebar/Tombol)
PRIMARY_HOV  = "#047857"  # Hijau saat hover
TEXT_MAIN    = "#1E293B"  # Teks judul
TEXT_MUTED   = "#64748B"  # Teks sub-judul/label
BORDER_CLR   = "#E2E8F0"  # Garis input
LIGHT_GRAY   = "#F1F5F9"  # Background input

def hash_password(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

class LoginAdmin(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.title("Login Admin — Business Center")
        self.geometry("450x550")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self._center(450, 550)
        self._build_ui()
        self.grab_set()

    def _center(self, w, h):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # Container Utama (Margin)
        container = tk.Frame(self, bg=BG_MAIN)
        container.pack(expand=True, fill="both", padx=40, pady=40)

        # Header Area
        header_frame = tk.Frame(container, bg=BG_MAIN)
        header_frame.pack(fill="x", pady=(0, 30))

        tk.Label(header_frame, text="Welcome Back", font=("Segoe UI", 24, "bold"),
                 bg=BG_MAIN, fg=TEXT_MAIN).pack(anchor="w")
        tk.Label(header_frame, text="Login to manage your business center", font=("Segoe UI", 10),
                 bg=BG_MAIN, fg=TEXT_MUTED).pack(anchor="w")

        # --- Login Card ---
        card = tk.Frame(container, bg=CARD_BG, padx=30, pady=30, 
                        highlightbackground=BORDER_CLR, highlightthickness=1)
        card.pack(fill="both", expand=True)

        # Username Input
        tk.Label(card, text="USERNAME", font=("Segoe UI", 8, "bold"),
                 bg=CARD_BG, fg=TEXT_MUTED).pack(fill="x", pady=(0, 5))
        
        self.entry_user = tk.Entry(card, font=("Segoe UI", 11), relief="flat",
                                   bg=LIGHT_GRAY, fg=TEXT_MAIN, insertbackground=PRIMARY_EMER)
        self.entry_user.pack(fill="x", ipady=10, pady=(0, 20))
        self.entry_user.focus()

        # Password Input
        tk.Label(card, text="PASSWORD", font=("Segoe UI", 8, "bold"),
                 bg=CARD_BG, fg=TEXT_MUTED).pack(fill="x", pady=(0, 5))

        pw_frame = tk.Frame(card, bg=LIGHT_GRAY)
        pw_frame.pack(fill="x", pady=(0, 30))

        self.entry_pass = tk.Entry(pw_frame, font=("Segoe UI", 11), relief="flat",
                                   bg=LIGHT_GRAY, fg=TEXT_MAIN, show="●", 
                                   insertbackground=PRIMARY_EMER)
        self.entry_pass.pack(side="left", fill="x", expand=True, ipady=10, padx=(10, 0))

        self.show_pw = False
        self.btn_eye = tk.Button(pw_frame, text="👁", font=("Segoe UI", 12),
                                  bg=LIGHT_GRAY, relief="flat", activebackground=LIGHT_GRAY,
                                  command=self._toggle_pw, cursor="hand2", bd=0)
        self.btn_eye.pack(side="right", padx=10)

        # Tombol Login
        self.btn_login = tk.Button(
            card, text="Sign In", font=("Segoe UI", 11, "bold"),
            bg=PRIMARY_EMER, fg="white", relief="flat", bd=0,
            pady=12, cursor="hand2", activebackground=PRIMARY_HOV,
            activeforeground="white", command=self._login
        )
        self.btn_login.pack(fill="x")

        # Tombol Kembali
        tk.Button(container, text="← Back to Catalog", font=("Segoe UI", 10),
                  bg=BG_MAIN, fg=TEXT_MUTED, relief="flat", bd=0,
                  cursor="hand2", command=self.destroy).pack(pady=(20, 0))

        # Bindings
        self.bind("<Return>", lambda e: self._login())
        self.btn_login.bind("<Enter>", lambda e: self.btn_login.config(bg=PRIMARY_HOV))
        self.btn_login.bind("<Leave>", lambda e: self.btn_login.config(bg=PRIMARY_EMER))

    def _toggle_pw(self):
        self.show_pw = not self.show_pw
        self.entry_pass.config(show="" if self.show_pw else "●")

    def _login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not username or not password:
            messagebox.showwarning("Peringatan", "Username dan password wajib diisi!", parent=self)
            return

        try:
            rows = execute_query(
                "SELECT id_user, username, role FROM users WHERE username=%s AND password=%s",
                (username, hash_password(password)),
                fetch=True
            )
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {str(e)}", parent=self)
            return

        if rows:
            admin_data = rows[0]
            self.destroy()
            from admin.dashboard import AdminDashboard
            dash = AdminDashboard(self.master, admin_data)
            dash.protocol("WM_DELETE_WINDOW", lambda: self._on_dashboard_close(dash))
        else:
            messagebox.showerror("Gagal", "Username atau password salah!", parent=self)
            self.entry_pass.delete(0, "end")

    def _on_dashboard_close(self, dash):
        dash.destroy()
        self.master.deiconify()