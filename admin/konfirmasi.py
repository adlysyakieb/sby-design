import tkinter as tk
from tkinter import ttk, messagebox
from db import execute_query, get_connection

# --- PRESTIGE PALETTE ---
BG_COLOR      = "#F8FAFC"  # Light Slate
SIDEBAR_COLOR = "#064E3B"  # Deep Emerald
ACCENT_GREEN  = "#10B981"  # Emerald
ACCENT_RED    = "#EF4444"  # Rose Red
TEXT_DARK     = "#0F172A"  # Slate 900
TEXT_MUTED    = "#64748B"  # Slate 500
WHITE         = "#FFFFFF"
BORDER_COLOR  = "#E2E8F0"

class KonfirmasiPanel(tk.Frame):
    def __init__(self, parent, dashboard):
        super().__init__(parent, bg=BG_COLOR)
        self.dashboard    = dashboard
        self.selected_id  = None
        self._filter_val  = "semua"
        self._build_ui()
        self._refresh_data()

    def _build_ui(self):
        # --- HEADER AREA ---
        header = tk.Frame(self, bg=BG_COLOR, pady=20, padx=30)
        header.pack(fill="x")
        
        title_wrapper = tk.Frame(header, bg=BG_COLOR)
        title_wrapper.pack(side="left")
        
        tk.Label(title_wrapper, text="Daftar Transaksi", font=("Segoe UI", 20, "bold"),
                 bg=BG_COLOR, fg=TEXT_DARK).pack(anchor="w")
        tk.Label(title_wrapper, text="Kelola dan pantau aktivitas pesanan masuk hari ini.",
                 font=("Segoe UI", 10), bg=BG_COLOR, fg=TEXT_MUTED).pack(anchor="w")

        # --- TOP STATS CARDS (Kyk di gambar) ---
        stats_frame = tk.Frame(self, bg=BG_COLOR, padx=30)
        stats_frame.pack(fill="x", pady=(0, 20))

        self.cards = {}
        # Card data: Label, Icon, Color
        card_data = [
            ("TOTAL PESANAN", "📦", TEXT_DARK, "total"),
            ("PENDING", "⏳", "#F59E0B", "pending"),
            ("DITERIMA", "✅", ACCENT_GREEN, "diterima"),
            ("DITOLAK", "❌", ACCENT_RED, "ditolak")
        ]

        for i, (label, icon, col, key) in enumerate(card_data):
            f = tk.Frame(stats_frame, bg=WHITE, highlightbackground=BORDER_COLOR, 
                         highlightthickness=1, padx=20, pady=15)
            f.pack(side="left", expand=True, fill="both", padx=(0, 15) if i < 3 else 0)
            
            tk.Label(f, text=f"{icon} {label}", font=("Segoe UI", 8, "bold"), 
                     bg=WHITE, fg=TEXT_MUTED).pack(anchor="w")
            
            val_lbl = tk.Label(f, text="0", font=("Segoe UI", 16, "bold"), bg=WHITE, fg=col)
            val_lbl.pack(anchor="w", pady=(5, 0))
            self.cards[key] = val_lbl

        # --- MAIN CONTENT (Table & Detail) ---
        content_wrapper = tk.Frame(self, bg=BG_COLOR, padx=30)
        content_wrapper.pack(fill="both", expand=True)

        # Container Tabel (Kiri)
        table_container = tk.Frame(content_wrapper, bg=WHITE, highlightbackground=BORDER_COLOR, highlightthickness=1)
        table_container.pack(side="left", fill="both", expand=True, padx=(0, 20))

        # Filter Buttons inside Table Container
        filter_bar = tk.Frame(table_container, bg=WHITE, padx=15, pady=15)
        filter_bar.pack(fill="x")
        
        self.btn_filters = {}
        for text, val in [("Semua", "semua"), ("Pending", "pending"), ("Diterima", "diterima")]:
            btn = tk.Button(filter_bar, text=text, font=("Segoe UI", 9), bg=WHITE, 
                            relief="flat", cursor="hand2", padx=15,
                            command=lambda v=val: self._set_filter(v))
            btn.pack(side="left", padx=5)
            self.btn_filters[val] = btn
        
        self._set_filter("semua")

        # Treeview Styling
        style = ttk.Style()
        style.configure("Modern.Treeview", font=("Segoe UI", 10), rowheight=45, 
                        background=WHITE, fieldbackground=WHITE, borderwidth=0)
        style.configure("Modern.Treeview.Heading", font=("Segoe UI", 10, "bold"), 
                        background="#F8FAFC", foreground=TEXT_DARK, relief="flat")
        style.map("Modern.Treeview", background=[('selected', '#F1F5F9')], foreground=[('selected', TEXT_DARK)])

        cols = ("id", "tgl", "total", "status")
        self.tree = ttk.Treeview(table_container, columns=cols, show="headings", style="Modern.Treeview")
        
        headers = {"id": "ORDER ID", "tgl": "TANGGAL", "total": "TOTAL AMOUNT", "status": "STATUS"}
        for c, h in headers.items():
            self.tree.heading(c, text=h)
            self.tree.column(c, anchor="center" if c != "total" else "e", width=100)

        self.tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self._on_select)

        # --- DETAIL PANEL (Kanan kyk di gambar Summary) ---
        self.detail_panel = tk.Frame(content_wrapper, bg=WHITE, width=300, 
                                     highlightbackground=BORDER_COLOR, highlightthickness=1)
        self.detail_panel.pack(side="right", fill="y")
        self.detail_panel.pack_propagate(False)

        tk.Label(self.detail_panel, text="Ringkasan Pesanan", font=("Segoe UI", 14, "bold"), 
                 bg=WHITE, fg=TEXT_DARK).pack(pady=20, padx=20, anchor="w")

        self.item_list_frame = tk.Frame(self.detail_panel, bg=WHITE)
        self.item_list_frame.pack(fill="both", expand=True, padx=20)

        # Action Buttons di bawah detail
        self.btn_frame = tk.Frame(self.detail_panel, bg=WHITE, pady=20, padx=20)
        self.btn_frame.pack(fill="x")

        self.btn_approve = tk.Button(self.btn_frame, text="Terima Pesanan", bg=ACCENT_GREEN, fg=WHITE,
                                     font=("Segoe UI", 10, "bold"), relief="flat", height=2, cursor="hand2",
                                     command=self._terima_pesanan, state="disabled")
        self.btn_approve.pack(fill="x", pady=5)

        self.btn_reject = tk.Button(self.btn_frame, text="Tolak", bg=WHITE, fg=ACCENT_RED,
                                    font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2",
                                    command=self._tolak_pesanan, state="disabled")
        self.btn_reject.pack(fill="x")

    def _set_filter(self, val):
        self._filter_val = val
        for k, btn in self.btn_filters.items():
            if k == val:
                btn.config(bg=SIDEBAR_COLOR, fg=WHITE)
            else:
                btn.config(bg="#F1F5F9", fg=TEXT_MUTED)
        if hasattr(self, 'tree'): self._refresh_data()

    def _refresh_data(self):
        # Update Stats
        all_p = execute_query("SELECT status FROM pesanan", fetch=True)
        self.cards["total"].config(text=len(all_p))
        self.cards["pending"].config(text=len([x for x in all_p if x['status'] == 'pending']))
        self.cards["diterima"].config(text=len([x for x in all_p if x['status'] == 'diterima']))
        self.cards["ditolak"].config(text=len([x for x in all_p if x['status'] == 'ditolak']))

        # Load Table
        for item in self.tree.get_children(): self.tree.delete(item)
        query = "SELECT * FROM pesanan ORDER BY tanggal DESC"
        if self._filter_val != "semua":
            query = f"SELECT * FROM pesanan WHERE status='{self._filter_val}' ORDER BY tanggal DESC"
        
        rows = execute_query(query, fetch=True)
        for r in rows:
            self.tree.insert("", "end", iid=r['id_pesanan'], 
                             values=(f"#{r['id_pesanan']}", r['tanggal'].strftime('%d %b %Y'), 
                                     f"Rp {r['total_harga']:,.0f}", r['status'].upper()))

    def _on_select(self, _):
        sel = self.tree.selection()
        if not sel: return
        self.selected_id = sel[0]
        
        # Load Detail Items
        for w in self.item_list_frame.winfo_children(): w.destroy()
        
        items = execute_query("""SELECT b.nama_barang, dp.jumlah, dp.subtotal 
                                 FROM detail_pesanan dp JOIN barang b ON dp.id_barang = b.id_barang 
                                 WHERE dp.id_pesanan = %s""", (self.selected_id,), fetch=True)
        
        for item in items:
            row = tk.Frame(self.item_list_frame, bg=WHITE, pady=5)
            row.pack(fill="x")
            tk.Label(row, text=f"{item['jumlah']}x {item['nama_barang']}", bg=WHITE, fg=TEXT_DARK, font=("Segoe UI", 9)).pack(side="left")
            tk.Label(row, text=f"Rp {item['subtotal']:,.0f}", bg=WHITE, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(side="right")

        # Button State
        status = self.tree.item(self.selected_id)['values'][3].lower()
        if status == "pending":
            self.btn_approve.config(state="normal", bg=ACCENT_GREEN)
            self.btn_reject.config(state="normal")
        else:
            self.btn_approve.config(state="disabled", bg="#CBD5E1")
            self.btn_reject.config(state="disabled")

    def _terima_pesanan(self):
        if not messagebox.askyesno("Konfirmasi", "Terima pesanan ini? Stok akan otomatis terpotong."): return
        try:
            conn = get_connection(); cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT id_barang, jumlah FROM detail_pesanan WHERE id_pesanan=%s", (self.selected_id,))
            for d in cursor.fetchall():
                cursor.execute("UPDATE barang SET stok = stok - %s WHERE id_barang=%s", (d['jumlah'], d['id_barang']))
            cursor.execute("UPDATE pesanan SET status='diterima' WHERE id_pesanan=%s", (self.selected_id,))
            conn.commit(); conn.close()
            self._refresh_data()
            messagebox.showinfo("Sukses", "Pesanan berhasil diterima!")
        except Exception as e: messagebox.showerror("Error", str(e))

    def _tolak_pesanan(self):
        if not messagebox.askyesno("Konfirmasi", "Tolak pesanan ini?"): return
        execute_query("UPDATE pesanan SET status='ditolak' WHERE id_pesanan=%s", (self.selected_id,))
        self._refresh_data()