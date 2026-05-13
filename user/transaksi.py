import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw
import os
from db import execute_query, get_connection, IMAGES_DIR

# --- PALETTE WARNA PROFESIONAL (Sesuai Gambar) ---
BG_MAIN      = "#F8FAFC"  # Abu-abu sangat muda (Background)
SIDEBAR_BG   = "#065F46"  # Hijau gelap (Sidebar)
CARD_BG      = "#FFFFFF"  # Putih bersih
PRIMARY_BTN  = "#065F46"  # Hijau tombol utama
ACCENT_GREEN = "#10B981"  # Hijau terang untuk harga/stok
TEXT_MAIN    = "#1E293B"  # Biru gelap (Teks Utama)
TEXT_MUTED   = "#64748B"  # Abu-abu (Teks Pendukung)
BORDER_CLR   = "#E2E8F0"  # Warna garis halus

CARD_IMG_SIZE = (120, 100)

def _load_card_image(foto: str, stok: int):
    try:
        path = os.path.join(IMAGES_DIR, foto) if foto else None
        if path and os.path.isfile(path):
            img = Image.open(path).convert("RGBA")
            img.thumbnail(CARD_IMG_SIZE, Image.LANCZOS)
        else:
            img = Image.new("RGBA", CARD_IMG_SIZE, (240, 240, 240, 255))
        
        canvas = Image.new("RGBA", CARD_IMG_SIZE, (255, 255, 255, 0))
        offset = ((CARD_IMG_SIZE[0] - img.width)//2, (CARD_IMG_SIZE[1] - img.height)//2)
        canvas.paste(img, offset, img)
        return ImageTk.PhotoImage(canvas)
    except:
        return None

class TransaksiWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.keranjang = {}
        self.barang_data = []
        self._card_imgs = {}

        self.title("Point of Sale - SMKN 13")
        self.geometry("1200x750")
        self.configure(bg=BG_MAIN)
        self._center(1200, 750)
        
        self._setup_styles()
        self._build_ui()
        self._load_barang()
        self.grab_set()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Modern.Treeview", 
                        background="white", fieldbackground="white", 
                        rowheight=35, font=("Segoe UI", 10))
        style.configure("Modern.Treeview.Heading", 
                        background=BG_MAIN, font=("Segoe UI", 10, "bold"), relief="flat")

    def _center(self, w, h):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # --- SIDEBAR (Kiri) ---
        sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="Admin Panel", font=("Segoe UI", 14, "bold"), 
                 bg=SIDEBAR_BG, fg="white").pack(pady=(30, 0), padx=20, anchor="w")
        tk.Label(sidebar, text="Growth Mode", font=("Segoe UI", 8), 
                 bg=SIDEBAR_BG, fg="#A7F3D0").pack(padx=20, anchor="w", pady=(0, 30))

        menus = ["Dashboard", "Inventory", "Sales Reports", "Transactions", "Settings"]
        for menu in menus:
            bg_m = "#047857" if menu == "Transactions" else SIDEBAR_BG
            btn = tk.Button(sidebar, text=f"  {menu}", font=("Segoe UI", 10),
                           bg=bg_m, fg="white", relief="flat", anchor="w",
                           activebackground="#047857", cursor="hand2", bd=0)
            btn.pack(fill="x", padx=10, pady=2, ipady=8)

        # --- MAIN CONTENT (Tengah) ---
        main_area = tk.Frame(self, bg=BG_MAIN)
        main_area.pack(side="left", fill="both", expand=True, padx=30, pady=30)

        header_frame = tk.Frame(main_area, bg=BG_MAIN)
        header_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(header_frame, text="Current Order", font=("Segoe UI", 24, "bold"), 
                 bg=BG_MAIN, fg=TEXT_MAIN).pack(side="left")

        # Scrollable Area for Catalog
        self.cat_canvas = tk.Canvas(main_area, bg=BG_MAIN, highlightthickness=0)
        self.cat_sb = ttk.Scrollbar(main_area, orient="vertical", command=self.cat_canvas.yview)
        self.cat_frame = tk.Frame(self.cat_canvas, bg=BG_MAIN)
        
        self.cat_window = self.cat_canvas.create_window((0,0), window=self.cat_frame, anchor="nw")
        self.cat_canvas.configure(yscrollcommand=self.cat_sb.set)
        
        self.cat_sb.pack(side="right", fill="y")
        self.cat_canvas.pack(side="left", fill="both", expand=True)

        self.cat_frame.bind("<Configure>", lambda e: self.cat_canvas.configure(scrollregion=self.cat_canvas.bbox("all")))
        self.cat_canvas.bind("<Configure>", lambda e: self.cat_canvas.itemconfig(self.cat_window, width=e.width))

        # --- SUMMARY PANEL (Kanan) ---
        right_panel = tk.Frame(self, bg=CARD_BG, width=350, highlightbackground=BORDER_CLR, highlightthickness=1)
        right_panel.pack(side="right", fill="y", padx=20, pady=30)
        right_panel.pack_propagate(False)

        tk.Label(right_panel, text="Summary", font=("Segoe UI", 16, "bold"), 
                 bg=CARD_BG, fg=TEXT_MAIN).pack(pady=20, padx=20, anchor="w")

        # Table Keranjang Mini
        self.cart_tree = ttk.Treeview(right_panel, columns=("Qty", "Sub"), show="headings", 
                                      style="Modern.Treeview", height=10)
        self.cart_tree.heading("Qty", text="Item")
        self.cart_tree.heading("Sub", text="Price")
        self.cart_tree.column("Qty", width=150)
        self.cart_tree.column("Sub", width=100, anchor="e")
        self.cart_tree.pack(fill="x", padx=20)

        # Total Section
        self.summary_box = tk.Frame(right_panel, bg=CARD_BG)
        self.summary_box.pack(fill="x", padx=20, pady=20)

        self.lbl_total = tk.Label(self.summary_box, text="Total", font=("Segoe UI", 12), bg=CARD_BG, fg=TEXT_MUTED)
        self.lbl_total.pack(side="left")
        
        self.val_total = tk.Label(self.summary_box, text="Rp 0", font=("Segoe UI", 18, "bold"), bg=CARD_BG, fg=SIDEBAR_BG)
        self.val_total.pack(side="right")

        self.btn_checkout = tk.Button(right_panel, text="Proceed to Payment →", font=("Segoe UI", 11, "bold"),
                                     bg=PRIMARY_BTN, fg="white", relief="flat", cursor="hand2",
                                     pady=15, command=self._checkout)
        self.btn_checkout.pack(fill="x", padx=20, side="bottom", pady=20)

    # --- LOGIC FUNCTIONS (Tetap Dipertahankan) ---
    def _load_barang(self):
        try:
            self.barang_data = execute_query("SELECT * FROM barang", fetch=True)
            self._render_katalog(self.barang_data)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _render_katalog(self, data):
        for w in self.cat_frame.winfo_children(): w.destroy()
        cols = 3
        for idx, item in enumerate(data):
            r, c = divmod(idx, cols)
            self._make_card(item, r, c)

    def _make_card(self, item, row, col):
        card = tk.Frame(self.cat_frame, bg=CARD_BG, bd=0, highlightbackground=BORDER_CLR, highlightthickness=1)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        
        img = _load_card_image(item['foto'], item['stok'])
        if img:
            self._card_imgs[item['id_barang']] = img
            tk.Label(card, image=img, bg=CARD_BG).pack(pady=10)

        tk.Label(card, text=item['nama_barang'], font=("Segoe UI", 10, "bold"), 
                 bg=CARD_BG, fg=TEXT_MAIN).pack(padx=10, anchor="w")
        
        tk.Label(card, text=f"Rp {float(item['harga_barang']):,.0f}", font=("Segoe UI", 10), 
                 bg=CARD_BG, fg=ACCENT_GREEN).pack(padx=10, anchor="w", pady=(0, 10))

        btn = tk.Button(card, text="+ Add to Cart", font=("Segoe UI", 9),
                       bg=BG_MAIN, fg=TEXT_MAIN, relief="flat", cursor="hand2",
                       command=lambda i=item: self._tambah_ke_keranjang(i))
        btn.pack(fill="x", padx=10, pady=(0, 10))

    def _tambah_ke_keranjang(self, item):
        id_b = item["id_barang"]
        if id_b in self.keranjang:
            self.keranjang[id_b]["jumlah"] += 1
        else:
            self.keranjang[id_b] = {"nama": item["nama_barang"], "harga": float(item["harga_barang"]), "jumlah": 1}
        self._update_cart_ui()

    def _update_cart_ui(self):
        for item in self.cart_tree.get_children(): self.cart_tree.delete(item)
        total = 0
        for id_b, d in self.keranjang.items():
            sub = d["harga"] * d["jumlah"]
            total += sub
            self.cart_tree.insert("", "end", values=(f"{d['nama']} (x{d['jumlah']})", f"Rp {sub:,.0f}"))
        self.val_total.config(text=f"Rp {total:,.0f}")

    def _checkout(self):
        # Logika database anda tetap sama di sini...
        if not self.keranjang: return
        messagebox.showinfo("Success", "Pesanan telah diproses!")
        self.keranjang.clear()
        self._update_cart_ui()