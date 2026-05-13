"""
main.py - Entry point Aplikasi Business Center SMKN 13 Bandung
Modern Clean Minimalist UI — Slate/Emerald palette, rounded cards, hover effects
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

# ─── Palette ──────────────────────────────────────────────────────────────────
# Slate
SL_900  = "#0F172A"   # primary text
SL_700  = "#334155"   # secondary text
SL_500  = "#64748B"   # muted text
SL_300  = "#CBD5E1"   # borders
SL_200  = "#E2E8F0"   # card border resting
SL_100  = "#F1F5F9"   # card bg / glass layer
SL_50   = "#F8FAFC"   # page background

# Emerald
EM_700  = "#047857"   # emerald hover
EM_600  = "#059669"   # emerald primary
EM_100  = "#D1FAE5"   # emerald tint hover

# Red / Admin
RD_700  = "#B91C1C"
RD_600  = "#DC2626"
RD_100  = "#FEE2E2"

# White
WHITE   = "#FFFFFF"

# ─── Rounded-rect helper ──────────────────────────────────────────────────────
def rr(canvas, x1, y1, x2, y2, r=14, **kw):
    """Draw a smooth rounded rectangle on a Canvas widget."""
    p = [
        x1+r, y1,    x2-r, y1,
        x2,   y1,    x2,   y1+r,
        x2,   y2-r,
        x2,   y2,    x2-r, y2,
        x1+r, y2,
        x1,   y2,    x1,   y2-r,
        x1,   y1+r,
        x1,   y1,
    ]
    return canvas.create_polygon(p, smooth=True, **kw)


# ─── Pill Button ─────────────────────────────────────────────────────────────
class PillButton(tk.Canvas):
    """Fully rounded pill button drawn on Canvas."""
    def __init__(self, parent, text, fill, fill_hover, command, w=210, h=42, **kw):
        super().__init__(parent, width=w, height=h,
                         bg=parent["bg"], highlightthickness=0, bd=0, **kw)
        self._fill = fill
        self._fill_hv = fill_hover
        self._cmd = command
        self._w, self._h = w, h

        self._bg = rr(self, 0, 0, w, h, r=h//2, fill=fill, outline="")
        self._tx = self.create_text(w//2, h//2, text=text,
                                    font=("Segoe UI", 10, "bold"),
                                    fill=WHITE, anchor="center")
        self.bind("<Enter>",    self._on_enter)
        self.bind("<Leave>",    self._on_leave)
        self.bind("<Button-1>", lambda e: self._cmd())
        for t in (self._bg, self._tx):
            self.tag_bind(t, "<Enter>",    self._on_enter)
            self.tag_bind(t, "<Leave>",    self._on_leave)
            self.tag_bind(t, "<Button-1>", lambda e: self._cmd())
        self.config(cursor="hand2")

    def _on_enter(self, _=None): self.itemconfig(self._bg, fill=self._fill_hv)
    def _on_leave(self, _=None): self.itemconfig(self._bg, fill=self._fill)


# ─── Glass Card ───────────────────────────────────────────────────────────────
class GlassCard(tk.Canvas):
    """
    Glassmorphism-inspired card: white fill, soft border,
    colored accent dot, hover tint + border color change.
    """
    W, H, R = 240, 186, 16

    def __init__(self, parent, icon, label, sublabel,
                 btn_text, accent, accent_hv, tint, command, **kw):
        super().__init__(parent,
                         width=self.W + 2, height=self.H + 2,
                         bg=parent["bg"], highlightthickness=0, bd=0, **kw)
        self._accent   = accent
        self._accent_hv= accent_hv
        self._tint     = tint
        self._cmd      = command
        self._border_r = SL_200
        self._border_h = accent

        # ── Shadow layer (subtle, offset by 2px) ─────────────────────────────
        rr(self, 3, 4, self.W+1, self.H+1, self.R,
           fill="#DDE3ED", outline="")

        # ── Card body ─────────────────────────────────────────────────────────
        self._card = rr(self, 0, 0, self.W, self.H, self.R,
                        fill=WHITE, outline=SL_200, width=1)

        # Subtle inner glass layer (top half tint)
        rr(self, 1, 1, self.W-1, self.H//2 + 10, self.R,
           fill=SL_50, outline="")
        # re-draw border on top so it isn't hidden
        rr(self, 0, 0, self.W, self.H, self.R,
           fill="", outline=SL_200, width=1)

        # ── Accent dot / icon badge ───────────────────────────────────────────
        self.create_oval(20, 18, 54, 52, fill=tint, outline="")
        self.create_text(37, 35, text=icon,
                         font=("Segoe UI Emoji", 16),
                         fill=accent, anchor="center")

        # ── Typography ────────────────────────────────────────────────────────
        self.create_text(68, 26,
                         text=label,
                         font=("Segoe UI", 13, "bold"),
                         fill=SL_900, anchor="w")
        for i, line in enumerate(sublabel.split("\n")):
            self.create_text(68, 44 + i * 15,
                             text=line,
                             font=("Segoe UI", 8),
                             fill=SL_500, anchor="w")

        # Divider
        self.create_line(20, 76, self.W-20, 76, fill=SL_200, width=1)

        # ── Pill button ───────────────────────────────────────────────────────
        # We embed PillButton but need to place it manually
        self._btn_cv = tk.Canvas(self, width=self.W-40, height=38,
                                 bg=WHITE, highlightthickness=0, bd=0)
        self._btn_cv.place(x=20, y=90)
        self._btn_bg = rr(self._btn_cv, 0, 0, self.W-40, 38,
                          r=19, fill=accent, outline="")
        self._btn_tx = self._btn_cv.create_text(
            (self.W-40)//2, 19,
            text=btn_text,
            font=("Segoe UI", 9, "bold"),
            fill=WHITE, anchor="center")
        self._btn_cv.config(cursor="hand2")

        # small helper label (below button)
        self.create_text(self.W//2, self.H - 14,
                         text="⚡ klik untuk lanjut",
                         font=("Segoe UI", 7),
                         fill=SL_300, anchor="center")

        # ── Bindings ──────────────────────────────────────────────────────────
        for w in (self, self._btn_cv):
            w.bind("<Enter>",    self._on_enter)
            w.bind("<Leave>",    self._on_leave)
            w.bind("<Button-1>", lambda e: self._cmd())
        for t in (self._card, self._btn_bg, self._btn_tx):
            cv = self if t != self._btn_bg and t != self._btn_tx else self._btn_cv
            cv.tag_bind(t, "<Enter>",    self._on_enter)
            cv.tag_bind(t, "<Leave>",    self._on_leave)
            cv.tag_bind(t, "<Button-1>", lambda e: self._cmd())

    def _on_enter(self, _=None):
        self.itemconfig(self._card, fill=self._tint, outline=self._accent)
        self._btn_cv.config(bg=self._tint)
        self._btn_cv.itemconfig(self._btn_bg, fill=self._accent_hv)

    def _on_leave(self, _=None):
        self.itemconfig(self._card, fill=WHITE, outline=SL_200)
        self._btn_cv.config(bg=WHITE)
        self._btn_cv.itemconfig(self._btn_bg, fill=self._accent)


# ─── Main Application ─────────────────────────────────────────────────────────
class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Business Center - SMKN 13 Bandung")
        self.geometry("560x460")
        self.resizable(False, False)
        self.configure(bg=SL_50)
        self._center(560, 460)
        self._build_ui()

    def _center(self, w, h):
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - w) // 2
        y = (self.winfo_screenheight() - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # ══ Header ════════════════════════════════════════════════════════════
        hdr_cv = tk.Canvas(self, width=560, height=96,
                           highlightthickness=0, bd=0, bg=SL_50)
        hdr_cv.pack(fill="x")

        # Glass-style header bar
        rr(hdr_cv, 16, 10, 544, 86, r=18, fill=WHITE, outline=SL_200, width=1)

        # Red accent stripe (left edge of header card)
        rr(hdr_cv, 16, 10, 44, 86, r=18, fill=RD_600, outline="")
        hdr_cv.create_rectangle(30, 10, 44, 86, fill=RD_600, outline="")

        # Logo icon
        hdr_cv.create_text(30, 48, text="🏫",
                           font=("Segoe UI Emoji", 18),
                           fill=WHITE, anchor="center")

        # Title
        hdr_cv.create_text(62, 35,
                           text="BUSINESS CENTER",
                           font=("Segoe UI", 16, "bold"),
                           fill=SL_900, anchor="w")
        hdr_cv.create_text(62, 58,
                           text="SMKN 13 Bandung  •  Sistem Manajemen Toko",
                           font=("Segoe UI", 8),
                           fill=SL_500, anchor="w")

        # Badge versi kanan
        rr(hdr_cv, 450, 30, 536, 52, r=11,
           fill="#EFF6FF", outline="#BFDBFE", width=1)
        hdr_cv.create_text(493, 41,
                           text="v1.0  Stable",
                           font=("Segoe UI", 7, "bold"),
                           fill="#1D4ED8", anchor="center")

        # ══ Welcome strip ═════════════════════════════════════════════════════
        strip = tk.Frame(self, bg=SL_50)
        strip.pack(fill="x", padx=24, pady=(6, 0))

        tk.Label(strip, text="Selamat Datang 👋",
                 font=("Segoe UI", 17, "bold"),
                 bg=SL_50, fg=SL_900).pack(anchor="w")
        tk.Label(strip, text="Silakan pilih mode untuk melanjutkan sesi Anda",
                 font=("Segoe UI", 9),
                 bg=SL_50, fg=SL_500).pack(anchor="w", pady=(2, 0))

        # Thin accent underline
        ul = tk.Canvas(strip, width=48, height=3, bg=SL_50, highlightthickness=0)
        ul.pack(anchor="w", pady=(6, 0))
        ul.create_rectangle(0, 0, 48, 3, fill=EM_600, outline="")

        # ══ Cards row ═════════════════════════════════════════════════════════
        row = tk.Frame(self, bg=SL_50)
        row.pack(pady=24)

        GlassCard(
            row,
            icon      = "🧾",
            label     = "Transaksi",
            sublabel  = "Kasir / Pembeli\n(tanpa login)",
            btn_text  = "Masuk ke Transaksi",
            accent    = EM_600,
            accent_hv = EM_700,
            tint      = EM_100,
            command   = self._open_transaksi,
        ).grid(row=0, column=0, padx=16)

        GlassCard(
            row,
            icon      = "🔐",
            label     = "Admin",
            sublabel  = "Kelola barang &\nkonfirmasi pesanan",
            btn_text  = "Login Admin",
            accent    = RD_600,
            accent_hv = RD_700,
            tint      = RD_100,
            command   = self._open_admin_login,
        ).grid(row=0, column=1, padx=16)

        # ══ Footer ════════════════════════════════════════════════════════════
        tk.Frame(self, bg=SL_200, height=1).pack(fill="x", side="bottom")
        tk.Label(self,
                 text="© 2024 Business Center SMKN 13 Bandung  •  All rights reserved",
                 font=("Segoe UI", 7),
                 bg=SL_50, fg=SL_300).pack(side="bottom", pady=7)

    # ══ Navigasi — tidak diubah sama sekali ═══════════════════════════════════
    def _open_transaksi(self):
        try:
            from user.transaksi import TransaksiWindow
            self.withdraw()
            win = TransaksiWindow(self)
            win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_close(win))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _open_admin_login(self):
        try:
            from login_admin import LoginAdmin
            self.withdraw()
            win = LoginAdmin(self)
            win.protocol("WM_DELETE_WINDOW", lambda: self._on_child_close(win))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _on_child_close(self, win):
        win.destroy()
        self.deiconify()


# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        from db import get_connection, run_migrations
        conn = get_connection()
        conn.close()
        run_migrations()
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Koneksi Database Gagal",
            f"{e}\n\nPastikan:\n1. MySQL sudah berjalan\n"
            "2. Konfigurasi di db.py sudah benar\n3. Sudah menjalankan setup_db.py"
        )
        sys.exit(1)

    app = MainApp()
    app.mainloop()