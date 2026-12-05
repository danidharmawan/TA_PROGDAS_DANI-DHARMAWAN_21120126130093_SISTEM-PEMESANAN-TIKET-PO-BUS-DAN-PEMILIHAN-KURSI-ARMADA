"""
FILE: components.py — Komponen GUI Kustom Tkinter (RoundedCard, CalendarPopup, QR, NavBar, AssetManager)
"""

import calendar  # Mengimpor modul kalender bawaan Python untuk matriks tanggal bulanan
from datetime import date  # Mengimpor class date untuk mendapatkan tanggal hari ini
import hashlib  # Mengimpor hashlib untuk membangkitkan hash SHA-256 pada Kode QR
import math  # Mengimpor math untuk pembulatan skala gambar cadangan
import os  # Mengimpor os untuk pengelolaan path folder aset
import re  # Mengimpor re untuk memecah token nama file aset saat pencocokan fleksibel
import tkinter as tk  # Mengimpor library GUI utama Tkinter

try:  # Mencoba mengimpor Pillow untuk penskalaan gambar anti-aliasing berkualitas tinggi
    from PIL import Image, ImageTk  # Mengimpor Image dan ImageTk dari Pillow
    HAS_PIL = True  # Menandai bahwa library Pillow tersedia
except ImportError:  # Menangani kondisi jika Pillow belum terinstal di komputer
    HAS_PIL = False  # Menandai bahwa aplikasi akan memakai fallback tk.PhotoImage

NAMA_BULAN_ID = [  # Daftar nama bulan dalam Bahasa Indonesia (indeks 1 sampai 12)
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",  # Bulan 1 sampai 6
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",  # Bulan 7 sampai 12
]  # Menutup daftar nama bulan


def pasang_efek_hover(widget: tk.Widget, bg_normal: str, bg_hover: str, fg_normal: str = None, fg_hover: str = None):  # Fungsi efek perubahan warna tombol saat disentuh kursor
    def _on_enter(event):  # Event handler saat kursor masuk ke area tombol
        if str(widget.cget("state")) != "disabled":  # Mengecek tombol tidak dalam keadaan nonaktif
            widget.configure(bg=bg_hover)  # Mengubah warna latar ke warna hover
            if fg_hover:  # Mengecek jika warna teks hover ditentukan
                widget.configure(fg=fg_hover)  # Mengubah warna teks tombol

    def _on_leave(event):  # Event handler saat kursor keluar dari area tombol
        if str(widget.cget("state")) != "disabled":  # Mengecek tombol tidak dalam keadaan nonaktif
            widget.configure(bg=bg_normal)  # Mengembalikan warna latar ke warna normal
            if fg_normal:  # Mengecek jika warna teks normal ditentukan
                widget.configure(fg=fg_normal)  # Mengembalikan warna teks tombol

    widget.bind("<Enter>", _on_enter, add="+")  # Mengikat event kursor masuk pada widget
    widget.bind("<Leave>", _on_leave, add="+")  # Mengikat event kursor keluar pada widget


def aktifkan_scroll_mouse(canvas: tk.Canvas):  # Fungsi mengaktifkan gulir roda mouse pada area Canvas
    def _on_mousewheel(event):  # Handler roda mouse untuk Windows/macOS
        if canvas.winfo_exists():  # Memastikan widget Canvas masih aktif di layar
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")  # Menggulir Canvas secara vertikal

    def _on_linux_up(event):  # Handler scroll ke atas untuk sistem Linux
        if canvas.winfo_exists():  # Memastikan widget Canvas masih ada
            canvas.yview_scroll(-1, "units")  # Menggulir 1 unit ke atas

    def _on_linux_down(event):  # Handler scroll ke bawah untuk sistem Linux
        if canvas.winfo_exists():  # Memastikan widget Canvas masih ada
            canvas.yview_scroll(1, "units")  # Menggulir 1 unit ke bawah

    def _bind_events(event):  # Mengaktifkan binding scroll saat kursor berada di atas Canvas
        canvas.bind_all("<MouseWheel>", _on_mousewheel)  # Mengikat event roda mouse Windows/macOS
        canvas.bind_all("<Button-4>", _on_linux_up)  # Mengikat event scroll atas Linux
        canvas.bind_all("<Button-5>", _on_linux_down)  # Mengikat event scroll bawah Linux

    def _unbind_events(event):  # Melepas binding scroll saat kursor meninggalkan Canvas
        canvas.unbind_all("<MouseWheel>")  # Melepas event roda mouse Windows/macOS
        canvas.unbind_all("<Button-4>")  # Melepas event scroll atas Linux
        canvas.unbind_all("<Button-5>")  # Melepas event scroll bawah Linux

    canvas.bind("<Enter>", _bind_events)  # Pasang listener saat kursor masuk Canvas
    canvas.bind("<Leave>", _unbind_events)  # Lepas listener saat kursor keluar Canvas


def _rounded_rect_points(x1: float, y1: float, x2: float, y2: float, r: float) -> list[float]:  # Menghitung koordinat poligon halus sudut membulat
    r = min(r, max(0.0, (x2 - x1) / 2), max(0.0, (y2 - y1) / 2))  # Membatasi radius sudut agar tidak melebihi setengah sisi kotak
    return [  # Mengembalikan daftar titik koordinat untuk create_polygon(smooth=True)
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,  # Sisi atas dan sudut kanan atas
        x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,  # Sisi kanan dan sudut kanan bawah
        x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,  # Sisi bawah dan sudut kiri bawah
        x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,  # Sisi kiri dan sudut kiri atas
    ]  # Menutup daftar titik koordinat


class RoundedCard(tk.Canvas):  # Komponen kartu modern bersudut membulat dengan bayangan lembut
    def __init__(  # Konstruktor RoundedCard
        self, parent, bg_outer: str = "#eef2f6", bg_card: str = "#ffffff",  # Parameter induk dan warna latar
        border_color: str = "#e2e8f0", shadow_color: str = "#dbe3ed",  # Warna garis tepi dan bayangan kartu
        accent_color: str = None, radius: int = 14, padx: int = 20, pady: int = 14,  # Warna aksen kiri, radius sudut, dan padding
        width: int = 0, fill_height: bool = False, **kwargs,  # Lebar tetap opsional dan mode tinggi penuh layar
    ):  # Menutup parameter konstruktor
        super().__init__(parent, bg=bg_outer, highlightthickness=0, bd=0, **kwargs)  # Memanggil konstruktor tk.Canvas tanpa bingkai bawaan
        self.bg_card = bg_card  # Menyimpan warna isi kartu
        self.border_color = border_color  # Menyimpan warna garis tepi kartu
        self.shadow_color = shadow_color  # Menyimpan warna bayangan bawah kartu
        self.accent_color = accent_color  # Menyimpan warna strip aksen kiri
        self.radius = radius  # Menyimpan radius lengkungan sudut
        self.pad_x = padx  # Menyimpan padding horizontal
        self.pad_y = pady  # Menyimpan padding vertikal
        self._fixed_width = width  # Menyimpan lebar tetap jika ditentukan
        self._fill_height = fill_height  # Menyimpan status apakah tinggi kartu mengikuti tinggi layar

        if width > 0:  # Mengecek apakah lebar tetap diberikan
            self.configure(width=width)  # Mengatur lebar awal Canvas

        self.inner = tk.Frame(self, bg=bg_card)  # Membuat Frame di dalam Canvas sebagai wadah konten
        self._win_id = self.create_window(padx, pady, window=self.inner, anchor="nw")  # Menempatkan Frame konten ke dalam Canvas
        if width > 0:  # Mengecek jika lebar tetap aktif
            self.itemconfigure(self._win_id, width=max(10, width - padx * 2))  # Menyesuaikan lebar Frame konten di dalam kartu

        if not self._fill_height:  # Jika tinggi kartu mengikuti tinggi konten (bukan full height)
            self.inner.bind("<Configure>", self._sync_height)  # Sinkronkan tinggi Canvas setiap ukuran konten berubah
        self.bind("<Configure>", self._redraw)  # Gambar ulang bentuk kartu saat ukuran Canvas berubah

    def _sync_height(self, event=None):  # Menyesuaikan tinggi kartu agar pas membungkus konten di dalamnya
        if self._fill_height:  # Lewati jika mode tinggi penuh layar aktif
            return  # Keluar dari fungsi
        req_h = self.inner.winfo_reqheight() + (self.pad_y * 2) + 4  # Menghitung total tinggi konten ditambah padding & bayangan
        if self.winfo_height() != req_h:  # Mengecek apakah tinggi saat ini berbeda
            self.configure(height=req_h)  # Memperbarui tinggi Canvas kartu

    def _redraw(self, event=None):  # Menggambar ulang bayangan, badan kartu membulat, dan strip aksen
        w = self._fixed_width if self._fixed_width > 0 else self.winfo_width()  # Menentukan lebar aktif kartu
        h = self.winfo_height()  # Mengambil tinggi aktif kartu
        if w < 10 or h < 10:  # Mencegah penggambaran saat widget belum dirender penuh
            return  # Keluar dari fungsi

        if self._fill_height:  # Jika mode tinggi penuh layar aktif (seperti halaman pilih kursi)
            self.itemconfigure(  # Mengatur lebar sekaligus tinggi wadah konten agar tidak terpotong saat full screen
                self._win_id, width=max(10, w - self.pad_x * 2), height=max(10, h - self.pad_y * 2 - 4),  # Menghitung dimensi ruang dalam
            )  # Menutup itemconfigure
        else:  # Jika mode tinggi otomatis mengikuti isi konten
            self.itemconfigure(self._win_id, width=max(10, w - self.pad_x * 2))  # Menyesuaikan lebar konten saja

        self.delete("card_bg")  # Menghapus gambar latar kartu sebelumnya sebelum digambar ulang

        shadow_pts = _rounded_rect_points(2, 4, w - 2, h - 1, self.radius)  # Menghitung titik poligon bayangan lembut
        self.create_polygon(shadow_pts, smooth=True, fill=self.shadow_color, outline="", tags="card_bg")  # Menggambar bayangan kartu

        card_pts = _rounded_rect_points(1, 1, w - 3, h - 4, self.radius)  # Menghitung titik poligon badan kartu utama
        self.create_polygon(  # Menggambar badan kartu putih bersudut melengkung
            card_pts, smooth=True, fill=self.bg_card, outline=self.border_color, width=1, tags="card_bg",  # Properti poligon kartu
        )  # Menutup create_polygon

        if self.accent_color and h > 28:  # Mengecek apakah kartu memiliki strip aksen warna di sisi kiri
            accent_pts = _rounded_rect_points(7, 12, 12, h - 15, 3)  # Menghitung koordinat strip vertikal kiri
            self.create_polygon(accent_pts, smooth=True, fill=self.accent_color, outline="", tags="card_bg")  # Menggambar strip aksen

        self.tag_lower("card_bg")  # Menurunkan lapisan gambar latar agar berada di belakang widget konten


class CalendarPopup(tk.Toplevel):  # Jendela pop-up kalender pemilih tanggal keberangkatan
    def __init__(self, parent, initial_date: date, on_select, anchor_widget=None):  # Konstruktor CalendarPopup
        super().__init__(parent)  # Membuat jendela mengambang (Toplevel) di atas aplikasi utama
        self.on_select = on_select  # Menyimpan fungsi callback saat tanggal diklik
        self.today = date.today()  # Mengambil tanggal hari ini dari sistem
        self.selected_date = initial_date if initial_date >= self.today else self.today  # Memastikan tanggal awal tidak sebelum hari ini
        self.tahun = self.selected_date.year  # Menyimpan tahun kalender yang ditampilkan
        self.bulan = self.selected_date.month  # Menyimpan bulan kalender yang ditampilkan

        self.title("Pilih Tanggal Keberangkatan")  # Mengatur judul jendela kalender
        self.resizable(False, False)  # Mengunci ukuran jendela kalender agar tetap proporsional
        self.configure(bg="#0f172a")  # Mengatur warna latar dasar jendela
        self.transient(parent.winfo_toplevel())  # Menjadikan pop-up terikat di atas jendela utama
        self.grab_set()  # Memfokuskan interaksi pengguna ke pop-up kalender selama terbuka
        self.bind("<Escape>", lambda e: self.destroy())  # Menutup kalender jika tombol Escape ditekan

        wrapper = tk.Frame(self, bg="#ffffff", bd=1, relief="solid")  # Bingkai luar putih kalender
        wrapper.pack(fill="both", expand=True)  # Memenuhi area jendela pop-up

        header = tk.Frame(wrapper, bg="#0f172a", padx=12, pady=9)  # Header gelap navigasi bulan dan tahun
        header.pack(fill="x")  # Memenuhi lebar atas kalender

        self.btn_prev = tk.Button(  # Tombol navigasi ke bulan sebelumnya
            header, text="◀", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#ffffff",  # Tampilan tombol panah kiri
            disabledforeground="#475569", activebackground="#334155", activeforeground="#ffffff",  # Warna saat nonaktif/ditekan
            relief="flat", padx=9, pady=2, cursor="hand2", command=self._bulan_sebelumnya,  # Aksi mundur 1 bulan
        )  # Menutup pembuatan btn_prev
        self.btn_prev.pack(side="left")  # Meletakkan tombol di sisi kiri header

        self.lbl_bulan_tahun = tk.Label(  # Label penampil nama bulan dan tahun aktif
            header, text="", font=("Segoe UI", 10, "bold"), bg="#0f172a", fg="#ffffff",  # Gaya teks bulan & tahun
        )  # Menutup pembuatan label
        self.lbl_bulan_tahun.pack(side="left", expand=True)  # Menempatkan label tepat di tengah header

        self.btn_next = tk.Button(  # Tombol navigasi ke bulan berikutnya
            header, text="▶", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#ffffff",  # Tampilan tombol panah kanan
            activebackground="#334155", activeforeground="#ffffff", relief="flat", padx=9, pady=2,  # Properti tombol
            cursor="hand2", command=self._bulan_berikutnya,  # Aksi maju 1 bulan
        )  # Menutup pembuatan btn_next
        self.btn_next.pack(side="right")  # Meletakkan tombol di sisi kanan header
        pasang_efek_hover(self.btn_next, "#1e293b", "#334155")  # Memasang efek hover pada tombol next

        hari_bar = tk.Frame(wrapper, bg="#f1f5f9", padx=10, pady=6)  # Baris header nama hari Senin - Minggu
        hari_bar.pack(fill="x")  # Memenuhi lebar kalender
        nama_hari = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]  # Daftar singkatan 7 hari dalam seminggu
        for idx, h_txt in enumerate(nama_hari):  # Perulangan menampilkan label nama hari
            fg_col = "#dc2626" if idx == 6 else "#334155"  # Memberi warna merah khusus untuk hari Minggu (indeks 6)
            tk.Label(  # Membuat label nama hari
                hari_bar, text=h_txt, width=4, font=("Segoe UI", 8, "bold"), bg="#f1f5f9", fg=fg_col,  # Properti label hari
            ).grid(row=0, column=idx, padx=2)  # Menempatkan label pada grid kolom 0..6

        self.grid_tanggal = tk.Frame(wrapper, bg="#ffffff", padx=10, pady=8)  # Container grid tombol tanggal bulanan
        self.grid_tanggal.pack()  # Menampilkan area grid tanggal

        footer = tk.Frame(wrapper, bg="#f8fafc", padx=10, pady=8)  # Area footer bawah kalender
        footer.pack(fill="x")  # Memenuhi lebar bawah kalender

        btn_today = tk.Button(  # Tombol pintasan memilih tanggal hari ini
            footer, text="Hari Ini", font=("Segoe UI", 8, "bold"), bg="#e0f2fe", fg="#0369a1",  # Tampilan tombol Hari Ini
            activebackground="#bae6fd", relief="flat", padx=12, pady=4, cursor="hand2",  # Properti tombol
            command=lambda: self._pilih_tanggal(self.today),  # Langsung memilih date.today()
        )  # Menutup pembuatan btn_today
        btn_today.pack(side="left")  # Meletakkan tombol di sisi kiri footer
        pasang_efek_hover(btn_today, "#e0f2fe", "#bae6fd")  # Memasang efek hover tombol Hari Ini

        btn_batal = tk.Button(  # Tombol menutup pop-up kalender tanpa mengubah tanggal
            footer, text="Batal", font=("Segoe UI", 8, "bold"), bg="#e2e8f0", fg="#334155",  # Tampilan tombol Batal
            activebackground="#cbd5e1", relief="flat", padx=12, pady=4, cursor="hand2", command=self.destroy,  # Menutup jendela kalender
        )  # Menutup pembuatan btn_batal
        btn_batal.pack(side="right")  # Meletakkan tombol di sisi kanan footer
        pasang_efek_hover(btn_batal, "#e2e8f0", "#cbd5e1")  # Memasang efek hover tombol Batal

        self._render_kalender()  # Menggambar tombol-tombol tanggal untuk bulan aktif
        self._atur_posisi(anchor_widget)  # Memposisikan jendela kalender tepat di bawah kolom tanggal

    def _atur_posisi(self, anchor_widget):  # Menghitung koordinat layar agar pop-up muncul rapi di bawah input tanggal
        self.update_idletasks()  # Memperbarui kalkulasi ukuran widget sebelum membaca dimensinya
        w = self.winfo_reqwidth()  # Mengambil lebar yang dibutuhkan pop-up kalender
        h = self.winfo_reqheight()  # Mengambil tinggi yang dibutuhkan pop-up kalender
        if anchor_widget is not None:  # Jika widget jangkar (kotak input tanggal) tersedia
            x = anchor_widget.winfo_rootx()  # Mengambil koordinat X layar kotak tanggal
            y = anchor_widget.winfo_rooty() + anchor_widget.winfo_height() + 4  # Mengambil posisi tepat di bawah kotak tanggal
        else:  # Koordinat cadangan jika jangkar tidak ada
            x = self.master.winfo_rootx() + 120  # Offset X dari jendela induk
            y = self.master.winfo_rooty() + 180  # Offset Y dari jendela induk

        screen_w = self.winfo_screenwidth()  # Mengambil lebar resolusi layar monitor
        screen_h = self.winfo_screenheight()  # Mengambil tinggi resolusi layar monitor
        x = max(10, min(x, screen_w - w - 16))  # Memastikan posisi X tidak keluar batas kanan layar
        y = max(10, min(y, screen_h - h - 48))  # Memastikan posisi Y tidak keluar batas bawah layar
        self.geometry(f"{w}x{h}+{x}+{y}")  # Menetapkan ukuran dan posisi jendela kalender

    def _bulan_sebelumnya(self):  # Menggeser tampilan kalender ke 1 bulan sebelumnya
        if (self.tahun, self.bulan) <= (self.today.year, self.today.month):  # Mencegah mundur ke bulan sebelum bulan berjalan
            return  # Hentikan jika sudah di bulan ini
        if self.bulan == 1:  # Jika sedang berada di bulan Januari
            self.bulan = 12  # Pindah ke bulan Desember
            self.tahun -= 1  # Kurangi tahun sebanyak 1
        else:  # Untuk bulan Februari sampai Desember
            self.bulan -= 1  # Kurangi indeks bulan sebanyak 1
        self._render_kalender()  # Render ulang matriks tanggal bulan yang baru

    def _bulan_berikutnya(self):  # Menggeser tampilan kalender ke 1 bulan berikutnya
        if self.bulan == 12:  # Jika sedang berada di bulan Desember
            self.bulan = 1  # Pindah ke bulan Januari
            self.tahun += 1  # Tambah tahun sebanyak 1
        else:  # Untuk bulan Januari sampai November
            self.bulan += 1  # Tambah indeks bulan sebanyak 1
        self._render_kalender()  # Render ulang matriks tanggal bulan yang baru

    def _render_kalender(self):  # Merender grid tanggal bulanan menggunakan modul calendar
        for w in self.grid_tanggal.winfo_children():  # Perulangan menghapus tombol tanggal bulan sebelumnya
            w.destroy()  # Menghancurkan widget lama

        self.lbl_bulan_tahun.config(text=f"{NAMA_BULAN_ID[self.bulan]} {self.tahun}")  # Memperbarui teks judul bulan & tahun

        if (self.tahun, self.bulan) <= (self.today.year, self.today.month):  # Mengecek apakah bulan aktif adalah bulan ini
            self.btn_prev.config(state="disabled", cursor="arrow", bg="#0f172a")  # Menonaktifkan tombol bulan sebelumnya
        else:  # Jika bulan aktif berada di masa depan
            self.btn_prev.config(state="normal", cursor="hand2", bg="#1e293b")  # Mengaktifkan tombol bulan sebelumnya

        calendar.setfirstweekday(calendar.MONDAY)  # Mengatur awal pekan kalender dimulai dari hari Senin
        matriks_bulan = calendar.monthcalendar(self.tahun, self.bulan)  # Menghasilkan matriks 2D minggu x hari (0 = kosong)

        for r_idx, minggu in enumerate(matriks_bulan):  # Perulangan setiap baris minggu dalam 1 bulan
            for c_idx, hari in enumerate(minggu):  # Perulangan setiap kolom hari (0=Senin .. 6=Minggu)
                if hari == 0:  # Jika tanggal bernilai 0 (hari milik bulan sebelum/sesudahnya)
                    tk.Label(self.grid_tanggal, text="", width=4, bg="#ffffff").grid(row=r_idx, column=c_idx, padx=2, pady=2)  # Isi sel kosong
                    continue  # Lanjut ke kolom hari berikutnya

                tgl_obj = date(self.tahun, self.bulan, hari)  # Membuat objek date untuk tanggal pada sel ini

                if tgl_obj < self.today:  # Pengkondisian: blokir tanggal yang sudah lewat sebelum hari ini
                    tk.Button(  # Membuat tombol tanggal nonaktif berwarna pudar
                        self.grid_tanggal, text=str(hari), width=4, font=("Segoe UI", 9), bg="#f8fafc",  # Tampilan pudar
                        fg="#cbd5e1", disabledforeground="#cbd5e1", relief="flat", state="disabled", cursor="arrow",  # State disabled
                    ).grid(row=r_idx, column=c_idx, padx=2, pady=2)  # Tempatkan di grid
                elif tgl_obj == self.selected_date:  # Pengkondisian: sorot tanggal yang sedang dipilih dengan warna biru
                    tk.Button(  # Membuat tombol tanggal terpilih
                        self.grid_tanggal, text=str(hari), width=4, font=("Segoe UI", 9, "bold"), bg="#2563eb",  # Latar biru aktif
                        fg="#ffffff", activebackground="#1d4ed8", activeforeground="#ffffff", relief="flat",  # Teks putih
                        cursor="hand2", command=lambda d=tgl_obj: self._pilih_tanggal(d),  # Pilih tanggal saat diklik
                    ).grid(row=r_idx, column=c_idx, padx=2, pady=2)  # Tempatkan di grid
                elif tgl_obj == self.today:  # Pengkondisian: beri penanda biru muda pada tanggal hari ini
                    btn_t = tk.Button(  # Membuat tombol penanda hari ini
                        self.grid_tanggal, text=str(hari), width=4, font=("Segoe UI", 9, "bold"), bg="#e0f2fe",  # Latar biru muda
                        fg="#0369a1", activebackground="#bae6fd", activeforeground="#0369a1", relief="flat",  # Teks biru tua
                        cursor="hand2", command=lambda d=tgl_obj: self._pilih_tanggal(d),  # Pilih tanggal hari ini saat diklik
                    )  # Menutup pembuatan btn_t
                    btn_t.grid(row=r_idx, column=c_idx, padx=2, pady=2)  # Tempatkan di grid
                    pasang_efek_hover(btn_t, "#e0f2fe", "#bae6fd")  # Pasang efek hover
                else:  # Tanggal normal di masa depan yang bebas dipilih
                    fg_normal = "#dc2626" if c_idx == 6 else "#0f172a"  # Warna teks merah jika hari Minggu, hitam jika hari kerja
                    btn_d = tk.Button(  # Membuat tombol tanggal aktif normal
                        self.grid_tanggal, text=str(hari), width=4, font=("Segoe UI", 9), bg="#ffffff",  # Latar putih bersih
                        fg=fg_normal, activebackground="#dbeafe", activeforeground="#1e40af", relief="flat",  # Warna hover biru lembut
                        cursor="hand2", command=lambda d=tgl_obj: self._pilih_tanggal(d),  # Pilih tanggal saat diklik
                    )  # Menutup pembuatan btn_d
                    btn_d.grid(row=r_idx, column=c_idx, padx=2, pady=2)  # Tempatkan di grid
                    pasang_efek_hover(btn_d, "#ffffff", "#eff6ff")  # Pasang efek hover

    def _pilih_tanggal(self, tgl_obj: date):  # Menangani klik pengguna pada tanggal valid
        if tgl_obj < self.today:  # Validasi pengaman ganda agar tanggal lampau tidak pernah lolos
            return  # Abaikan jika tanggal sebelum hari ini
        self.on_select(tgl_obj)  # Kirim objek date terpilih ke fungsi callback form pencarian
        self.destroy()  # Tutup pop-up kalender


class AssetManager:  # Kelas pengelola pemuatan, pencarian fleksibel, penskalaan, dan caching gambar aset
    def __init__(self):  # Konstruktor AssetManager
        base_dir = os.path.dirname(os.path.abspath(__file__))  # Mengambil direktori lokasi file components.py berada
        kandidat_dir = [  # Daftar kandidat lokasi folder 'assets' yang mungkin digunakan
            os.path.join(base_dir, "assets"),  # Lokasi utama sejajar dengan file kode
            os.path.join(os.getcwd(), "assets"),  # Lokasi berdasarkan direktori kerja terminal saat ini
            os.path.join(os.path.dirname(base_dir), "assets"),  # Lokasi satu tingkat di atas folder kode
        ]  # Menutup daftar kandidat_dir
        self.assets_dir = kandidat_dir[0]  # Menetapkan nilai awal folder aset ke lokasi utama
        for folder in kandidat_dir:  # Perulangan memeriksa kandidat folder aset yang benar-benar ada
            if os.path.isdir(folder):  # Mengecek apakah folder tersebut ada di disk
                self.assets_dir = folder  # Menggunakan folder aset yang ditemukan
                break  # Menghentikan pencarian folder setelah ketemu

        self._cache: dict[tuple[str, int, int], object] = {}  # Dictionary cache agar gambar tidak dimuat berulang kali
        self._logged_errors: set[str] = set()  # Set pencatat pesan peringatan agar tidak tercetak berulang kali
        self._file_index = self._bangun_indeks_aset()  # Memindai seluruh file gambar di folder assets saat startup

    def _bangun_indeks_aset(self) -> list[tuple[str, str, str]]:  # Memindai seluruh file gambar di dalam folder assets dan subfoldernya
        hasil = []  # List penampung tuple (nama_file_kecil, stem_tanpa_ekstensi, path_lengkap)
        ekstensi_valid = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")  # Daftar ekstensi gambar yang dikenali
        if not os.path.isdir(self.assets_dir):  # Mengecek apakah folder assets tersedia
            return hasil  # Kembalikan list kosong jika folder assets tidak ada

        for root, _, files in os.walk(self.assets_dir):  # Menelusuri folder assets beserta seluruh subfoldernya
            for fname in files:  # Perulangan memeriksa setiap file yang ditemukan
                lower_name = fname.lower()  # Mengubah nama file ke huruf kecil untuk perbandingan case-insensitive
                if lower_name.endswith(ekstensi_valid):  # Memastikan file memiliki ekstensi gambar yang valid
                    stem = os.path.splitext(lower_name)[0]  # Mengambil nama dasar file tanpa ekstensi
                    hasil.append((lower_name, stem, os.path.join(root, fname)))  # Menyimpan metadata dan path lengkap file
        return hasil  # Mengembalikan daftar indeks seluruh file gambar

    def _cari_path_aset(self, filename: str) -> str | None:  # Mencari path file aset secara tepat maupun fleksibel
        direct_path = os.path.join(self.assets_dir, filename)  # Membentuk path langsung sesuai nama yang diminta
        if os.path.exists(direct_path):  # Jika file ditemukan persis sesuai nama dan lokasinya
            return direct_path  # Langsung kembalikan path tersebut

        target_lower = filename.lower()  # Mengubah nama file target ke huruf kecil
        target_stem = os.path.splitext(target_lower)[0]  # Mengambil nama dasar target tanpa ekstensi

        for lower_name, _, full_path in self._file_index:  # Tahap 1: Pencocokan nama file tepat tanpa membedakan huruf besar/kecil
            if lower_name == target_lower:  # Mengecek kecocokan nama file case-insensitive
                return full_path  # Kembalikan path file yang cocok

        for _, stem, full_path in self._file_index:  # Tahap 2: Pencocokan nama dasar (stem) lintas ekstensi (.png/.jpg/.webp)
            if stem == target_stem:  # Mengecek kecocokan nama dasar tanpa ekstensi
                return full_path  # Kembalikan path file yang cocok

        prefix_umum = {"icon", "logo", "badge", "img", "aset", "asset"}  # Daftar awalan umum yang diabaikan saat pencocokan kata kunci
        token_target = [t for t in re.split(r"[_\-\s]+", target_stem) if t and t not in prefix_umum]  # Ekstrak kata kunci inti
        if token_target:  # Jika terdapat kata kunci inti pada nama file target
            for _, stem, full_path in self._file_index:  # Tahap 3: Pencocokan kata kunci fleksibel
                token_file = set(re.split(r"[_\-\s]+", stem))  # Memecah nama file di folder assets menjadi himpunan token kata
                if all(tok in token_file for tok in token_target):  # Mengecek apakah seluruh kata kunci target ada di nama file tersebut
                    return full_path  # Kembalikan path file aset yang paling relevan

        return None  # Kembalikan None jika file benar-benar tidak ada di folder assets

    def get(self, filename: str, max_w: int = 0, max_h: int = 0):  # Mengambil objek PhotoImage dengan ukuran proporsional
        key = (filename, max_w, max_h)  # Membuat kunci cache unik berdasarkan nama file dan dimensi maksimal
        if key in self._cache:  # Mengecek apakah gambar sudah ada di dalam memori cache
            return self._cache[key]  # Langsung kembalikan gambar dari cache

        path = self._cari_path_aset(filename)  # Mencari path lengkap file gambar melalui resolver fleksibel
        if path is None:  # Jika file gambar tidak ditemukan di folder assets
            if filename not in self._logged_errors:  # Cetak informasi diagnostik satu kali di terminal
                print(f"[INFO ASET] File '{filename}' tidak ditemukan di '{self.assets_dir}'.")  # Pesan bantu lokasi file hilang
                self._logged_errors.add(filename)  # Tandai sudah dicatat agar tidak membanjiri terminal
            self._cache[key] = None  # Simpan None di cache
            return None  # Kembalikan None agar UI memakai fallback teks

        if HAS_PIL:  # Jika library Pillow tersedia, gunakan resize Lanczos yang halus untuk semua format gambar
            try:  # Blok penanganan error pembacaan gambar
                with Image.open(path) as img_raw:  # Membuka file gambar dari disk menggunakan Pillow
                    pil_img = img_raw.convert("RGBA")  # Mengonversi gambar ke mode RGBA agar transparansi terjaga
                if max_w > 0 and max_h > 0:  # Mengecek apakah batas ukuran maksimal diminta
                    scale = min(max_w / pil_img.width, max_h / pil_img.height)  # Menghitung rasio skala proporsional
                    if scale < 1.0:  # Hanya perkecil jika ukuran asli lebih besar dari batas maksimal
                        new_w = max(1, int(round(pil_img.width * scale)))  # Menghitung lebar baru hasil skala
                        new_h = max(1, int(round(pil_img.height * scale)))  # Menghitung tinggi baru hasil skala
                        pil_img = pil_img.resize((new_w, new_h), Image.Resampling.LANCZOS)  # Mengubah ukuran dengan filter anti-aliasing
                tk_img = ImageTk.PhotoImage(pil_img)  # Mengonversi objek PIL Image menjadi Tkinter PhotoImage
                self._cache[key] = tk_img  # Menyimpan gambar ke dalam cache
                return tk_img  # Mengembalikan gambar siap pakai
            except Exception as err:  # Jika terjadi kegagalan saat memproses file gambar
                if filename not in self._logged_errors:  # Cetak penyebab gagal baca gambar satu kali
                    print(f"[INFO ASET] Gagal memproses '{filename}' dengan Pillow: {err}")  # Pesan diagnostik error
                    self._logged_errors.add(filename)  # Tandai sudah dicatat
                self._cache[key] = None  # Simpan None di cache
                return None  # Kembalikan None

        try:  # Mode cadangan (fallback) menggunakan tk.PhotoImage bawaan jika Pillow tidak terinstal
            img = tk.PhotoImage(file=path)  # Memuat file PNG/GIF menggunakan Tkinter bawaan
            if max_w > 0 and max_h > 0 and (img.width() > max_w or img.height() > max_h):  # Mengecek apakah ukuran melebihi batas
                factor = max(1, math.ceil(max(img.width() / max_w, img.height() / max_h)))  # Menghitung faktor pengecilan bilangan bulat
                img = img.subsample(factor, factor)  # Memperkecil gambar menggunakan subsample
            self._cache[key] = img  # Menyimpan gambar ke cache
            return img  # Mengembalikan gambar
        except tk.TclError:  # Jika format gambar tidak didukung Tkinter bawaan tanpa Pillow
            if filename not in self._logged_errors:  # Cetak saran instalasi Pillow satu kali di terminal
                print(f"[INFO ASET] Format '{filename}' butuh Pillow. Jalankan: pip install pillow")  # Saran instal Pillow
                self._logged_errors.add(filename)  # Tandai sudah dicatat
            self._cache[key] = None  # Simpan None di cache
            return None  # Kembalikan None


class AutoSliderBanner(tk.Frame):  # Komponen banner otomatis bergeser pada halaman Beranda
    def __init__(self, parent, assets: AssetManager, **kwargs):  # Konstruktor AutoSliderBanner
        super().__init__(parent, bg="#0f172a", **kwargs)  # Memanggil konstruktor tk.Frame
        self.assets = assets  # Menyimpan referensi AssetManager
        self.slide_index = 0  # Indeks slide aktif (0 atau 1)
        self.after_id = None  # Penampung ID timer otomatis Tkinter

        self.banner_imgs = [  # Memuat dua gambar banner utama dari folder assets
            self.assets.get("banner_1.png", max_w=1100, max_h=160),  # Gambar banner slide pertama
            self.assets.get("banner_2.png", max_w=1100, max_h=160),  # Gambar banner slide kedua
        ]  # Menutup daftar banner_imgs

        self.canvas = tk.Canvas(self, height=164, bg="#0f172a", highlightthickness=0)  # Canvas area tampil banner
        self.canvas.pack(fill="x", expand=True)  # Memenuhi lebar atas halaman
        self.canvas.bind("<Configure>", lambda e: self._gambar_slide())  # Gambar ulang banner saat lebar jendela berubah

        nav_banner = tk.Frame(self, bg="#0f172a", pady=4)  # Baris kontrol indikator slide di bawah banner
        nav_banner.pack(fill="x")  # Memenuhi lebar container

        inner = tk.Frame(nav_banner, bg="#0f172a")  # Container tengah untuk tombol geser dan indikator garis
        inner.pack()  # Memusatkan kontrol indikator

        btn_l = tk.Button(  # Tombol geser ke slide sebelumnya
            inner, text="‹", font=("Segoe UI", 10, "bold"), bg="#1e293b", fg="#cbd5e1",  # Tampilan panah kiri
            relief="flat", padx=9, pady=0, cursor="hand2", command=self.prev_slide,  # Panggil prev_slide saat diklik
        )  # Menutup pembuatan btn_l
        btn_l.pack(side="left", padx=6)  # Tempatkan di kiri indikator
        pasang_efek_hover(btn_l, "#1e293b", "#334155")  # Pasang efek hover

        self.lbl_dot_1 = tk.Label(inner, text="━━", font=("Segoe UI", 9, "bold"), fg="#38bdf8", bg="#0f172a", cursor="hand2")  # Indikator slide 1
        self.lbl_dot_1.pack(side="left", padx=3)  # Tempatkan di tengah
        self.lbl_dot_1.bind("<Button-1>", lambda e: self.set_slide(0))  # Pindah ke slide 0 saat indikator diklik

        self.lbl_dot_2 = tk.Label(inner, text="━━", font=("Segoe UI", 9, "bold"), fg="#475569", bg="#0f172a", cursor="hand2")  # Indikator slide 2
        self.lbl_dot_2.pack(side="left", padx=3)  # Tempatkan di sebelah indikator 1
        self.lbl_dot_2.bind("<Button-1>", lambda e: self.set_slide(1))  # Pindah ke slide 1 saat indikator diklik

        btn_r = tk.Button(  # Tombol geser ke slide berikutnya
            inner, text="›", font=("Segoe UI", 10, "bold"), bg="#1e293b", fg="#cbd5e1",  # Tampilan panah kanan
            relief="flat", padx=9, pady=0, cursor="hand2", command=self.next_slide,  # Panggil next_slide saat diklik
        )  # Menutup pembuatan btn_r
        btn_r.pack(side="left", padx=6)  # Tempatkan di kanan indikator
        pasang_efek_hover(btn_r, "#1e293b", "#334155")  # Pasang efek hover

        tk.Frame(self, bg="#f59e0b", height=2).pack(fill="x")  # Garis aksen emas tipis pemisah banner

        self._mulai_auto_slide()  # Memulai timer pergantian slide otomatis

    def _mulai_auto_slide(self):  # Menjadwalkan pergantian slide otomatis setiap 4,5 detik
        if self.after_id:  # Jika sudah ada jadwal timer berjalan sebelumnya
            self.after_cancel(self.after_id)  # Batalkan timer lama agar tidak bertumpuk
        self.after_id = self.after(4500, self._auto_step)  # Jadwalkan pemanggilan _auto_step dalam 4500 ms

    def _auto_step(self):  # Langkah otomatis berpindah ke slide berikutnya
        if self.winfo_exists():  # Memastikan widget banner masih aktif
            self.slide_index = (self.slide_index + 1) % 2  # Mengganti indeks slide bolak-balik antara 0 dan 1
            self._gambar_slide()  # Menggambar ulang banner sesuai indeks baru
            self._mulai_auto_slide()  # Menjadwalkan siklus otomatis berikutnya

    def set_slide(self, idx: int):  # Mengatur slide aktif secara manual
        self.slide_index = idx  # Mengubah indeks slide aktif
        self._gambar_slide()  # Menggambar ulang banner
        self._mulai_auto_slide()  # Mereset timer otomatis

    def next_slide(self):  # Berpindah ke slide selanjutnya
        self.set_slide((self.slide_index + 1) % 2)  # Menambah indeks modulo 2

    def prev_slide(self):  # Berpindah ke slide sebelumnya
        self.set_slide((self.slide_index - 1) % 2)  # Mengurangi indeks modulo 2

    def _gambar_slide(self):  # Merender gambar banner dan memperbarui warna indikator aktif
        self.canvas.delete("all")  # Membersihkan isi Canvas banner
        w = max(self.canvas.winfo_width(), 1120)  # Mengambil lebar aktif Canvas
        h = 164  # Menetapkan tinggi area banner

        if self.slide_index == 0:  # Pengaturan warna tema saat slide 1 aktif
            self.lbl_dot_1.config(fg="#38bdf8")  # Sorot indikator 1 dengan warna biru terang
            self.lbl_dot_2.config(fg="#475569")  # Redupkan indikator 2
            bg_color = "#0f172a"  # Warna latar biru gelap navy
        else:  # Pengaturan warna tema saat slide 2 aktif
            self.lbl_dot_1.config(fg="#475569")  # Redupkan indikator 1
            self.lbl_dot_2.config(fg="#facc15")  # Sorot indikator 2 dengan warna emas
            bg_color = "#1e293b"  # Warna latar slate gelap

        self.canvas.configure(bg=bg_color)  # Mengatur warna latar Canvas
        self.canvas.create_rectangle(0, 0, w, h, fill=bg_color, outline="")  # Menggambar latar belakang penuh

        img = self.banner_imgs[self.slide_index]  # Mengambil gambar banner sesuai indeks aktif
        if img is not None:  # Jika file gambar banner berhasil dimuat
            self.canvas.create_image(w // 2, h // 2, image=img, anchor="center")  # Menampilkan gambar di tengah Canvas
        else:  # Teks cadangan jika file gambar banner tidak ditemukan
            judul = (  # Memilih teks judul banner cadangan
                "PO ADHIRAJASA — ARMADA NYAMAN ANTAR KOTA & PULAU"  # Teks slide 1
                if self.slide_index == 0  # Cek indeks slide
                else "KELAS EKSEKUTIF (2-2 | 36 KURSI) & SUPER EKSEKUTIF (2-1 | 28 KURSI + SNACK)"  # Teks slide 2
            )  # Menutup pemilihan judul
            self.canvas.create_text(w // 2, h // 2, text=judul, font=("Segoe UI", 14, "bold"), fill="#ffffff")  # Gambar teks di tengah


class QRCodeCanvas(tk.Canvas):  # Komponen Canvas untuk menggambar matriks Kode QR unik dari kode booking
    def __init__(self, parent, kode_booking: str, ukuran: int = 160, **kwargs):  # Konstruktor QRCodeCanvas
        super().__init__(  # Memanggil konstruktor tk.Canvas
            parent, width=ukuran, height=ukuran, bg="#ffffff", highlightthickness=1, highlightbackground="#cbd5e1", **kwargs,  # Ukuran dan bingkai QR
        )  # Menutup super().__init__
        self.kode_booking = kode_booking  # Menyimpan string kode booking yang akan dikodekan
        self.ukuran = ukuran  # Menyimpan ukuran sisi piksel QR
        self._gambar_qr()  # Memanggil method penggambaran matriks QR

    def _gambar_qr(self):  # Menggambar pola matriks Kode QR 21x21 menggunakan hash SHA-256
        grid_size = 21  # Ukuran matriks QR standar versi 1 (21 x 21 modul)
        margin = 12  # Jarak tepi putih (quiet zone) di sekeliling QR
        cell = (self.ukuran - 2 * margin) / grid_size  # Menghitung ukuran lebar/tinggi tiap piksel kotak QR

        digest = hashlib.sha256(self.kode_booking.encode("utf-8")).hexdigest()  # Menghasilkan hash SHA-256 dari kode booking
        bits = bin(int(digest, 16))[2:].zfill(256)  # Mengonversi hash heksadesimal menjadi deretan 256 bit biner

        def is_finder_area(r: int, c: int) -> bool:  # Fungsi mengecek apakah koordinat masuk area kotak penanda sudut QR
            return (r < 8 and c < 8) or (r < 8 and c >= grid_size - 8) or (r >= grid_size - 8 and c < 8)  # Cek 3 sudut utama QR

        bit_idx = 0  # Penunjuk indeks bit biner yang sedang dibaca
        for r in range(grid_size):  # Perulangan baris matriks 0..20
            for c in range(grid_size):  # Perulangan kolom matriks 0..20
                if is_finder_area(r, c):  # Lewati sel jika berada di area kotak finder sudut
                    continue  # Lanjut ke sel berikutnya
                if bits[bit_idx % len(bits)] == "1":  # Jika bit bernilai '1', gambar kotak hitam
                    x1 = margin + c * cell  # Menghitung koordinat X kiri kotak
                    y1 = margin + r * cell  # Menghitung koordinat Y atas kotak
                    self.create_rectangle(x1, y1, x1 + cell, y1 + cell, fill="#0f172a", outline="")  # Menggambar modul hitam QR
                bit_idx += 1  # Geser ke bit berikutnya

        for start_r, start_c in [(0, 0), (0, grid_size - 7), (grid_size - 7, 0)]:  # Menggambar 3 finder pattern besar di sudut QR
            x1 = margin + start_c * cell  # Koordinat X kiri finder pattern
            y1 = margin + start_r * cell  # Koordinat Y atas finder pattern
            x2 = x1 + 7 * cell  # Koordinat X kanan finder pattern (lebar 7 modul)
            y2 = y1 + 7 * cell  # Koordinat Y bawah finder pattern (tinggi 7 modul)
            self.create_rectangle(x1, y1, x2, y2, fill="#0f172a", outline="")  # Kotak luar hitam 7x7
            self.create_rectangle(x1 + cell, y1 + cell, x2 - cell, y2 - cell, fill="#ffffff", outline="")  # Kotak tengah putih 5x5
            self.create_rectangle(x1 + 2 * cell, y1 + 2 * cell, x2 - 2 * cell, y2 - 2 * cell, fill="#0f172a", outline="")  # Inti hitam 3x3


class BottomNavBar(tk.Frame):  # Bilah navigasi bawah simetris dengan 3 menu utama dan tombol Exit di pojok kanan bawah
    def __init__(self, parent, controller, **kwargs):  # Konstruktor BottomNavBar
        super().__init__(parent, bg="#0f172a", **kwargs)  # Memanggil konstruktor tk.Frame
        self.controller = controller  # Menyimpan referensi ke controller utama AplikasiPOBus
        self.active_tab = ""  # Menyimpan nama tab yang sedang aktif
        assets = controller.assets  # Mengambil referensi AssetManager

        tk.Frame(self, bg="#1e293b", height=1).pack(fill="x")  # Garis tipis pemisah di bagian atas navbar

        bar = tk.Frame(self, bg="#0f172a", pady=8, padx=18)  # Container utama isi tombol navigasi
        bar.pack(fill="x")  # Memenuhi lebar bawah layar
        bar.columnconfigure(0, weight=1, uniform="side")  # [DIUBAH] Kolom kiri seimbang dengan kolom kanan agar Beranda tetap di tengah
        bar.columnconfigure(1, weight=0)  # Kolom tengah tetap presisi di pusat layar
        bar.columnconfigure(2, weight=1, uniform="side")  # [DIUBAH] Kolom kanan menampung tombol Akun (kiri) dan Exit (pojok kanan)

        img_tiket = assets.get("icon_tiket.png", max_w=20, max_h=20)  # Memuat ikon menu Tiket Saya
        img_beranda = assets.get("icon_beranda.png", max_w=20, max_h=20)  # Memuat ikon menu Beranda
        img_akun = assets.get("icon_akun.png", max_w=20, max_h=20)  # Memuat ikon menu Akun

        self.btn_tiket_saya = tk.Button(  # Tombol navigasi kiri: Tiket Saya
            bar, text=" Tiket Saya" if img_tiket else "🎫 Tiket Saya", image=img_tiket, compound="left",  # Teks & ikon
            font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#ffffff", activebackground="#334155",  # Warna tombol
            activeforeground="#ffffff", relief="flat", padx=18, pady=6, cursor="hand2",  # Gaya datar & padding
            command=lambda: self.controller.tampilkan_halaman("my_tickets"),  # Pindah ke halaman Tiket Saya
        )  # Menutup pembuatan btn_tiket_saya
        self.btn_tiket_saya.grid(row=0, column=0, sticky="e", padx=8)  # Menempel di sisi kanan kolom 0 (sebelah kiri Beranda)

        self.btn_beranda = tk.Button(  # Tombol navigasi tengah: Beranda (Pemesanan)
            bar, text=" Beranda" if img_beranda else "🏠 Beranda", image=img_beranda, compound="left",  # Teks & ikon
            font=("Segoe UI", 9, "bold"), bg="#2563eb", fg="#ffffff", activebackground="#1d4ed8",  # Warna biru utama
            activeforeground="#ffffff", relief="flat", padx=22, pady=6, cursor="hand2",  # Gaya datar & padding
            command=lambda: self.controller.tampilkan_halaman("booking"),  # Pindah ke halaman Beranda pemesanan
        )  # Menutup pembuatan btn_beranda
        self.btn_beranda.grid(row=0, column=1, padx=8)  # Tepat di tengah pada kolom 1

        self.btn_akun = tk.Button(  # Tombol navigasi kanan: Akun
            bar, text=" Akun" if img_akun else "👤 Akun", image=img_akun, compound="left",  # Teks & ikon
            font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="#ffffff", activebackground="#334155",  # Warna tombol
            activeforeground="#ffffff", relief="flat", padx=18, pady=6, cursor="hand2",  # Gaya datar & padding
            command=lambda: self.controller.tampilkan_halaman("account"),  # Pindah ke halaman Akun
        )  # Menutup pembuatan btn_akun
        self.btn_akun.grid(row=0, column=2, sticky="w", padx=8)  # Menempel di sisi kiri kolom 2 (sebelah kanan Beranda)

        self.btn_exit = tk.Button(  # [DITAMBAHKAN] Tombol keluar aplikasi di pojok kanan bawah
            bar, text="✕ Exit", font=("Segoe UI", 9, "bold"), bg="#dc2626", fg="#ffffff",  # Tampilan tombol merah keluar
            activebackground="#b91c1c", activeforeground="#ffffff", relief="flat", padx=14, pady=6, cursor="hand2",  # Gaya datar
            command=self._aksi_exit,  # Memanggil method _aksi_exit saat diklik
        )  # Menutup pembuatan btn_exit
        self.btn_exit.grid(row=0, column=2, sticky="e")  # Menempatkan tombol Exit tepat di pojok kanan bawah
        pasang_efek_hover(self.btn_exit, "#dc2626", "#b91c1c")  # Memasang efek hover merah gelap pada tombol Exit

        for btn, key in [  # Memasang efek hover dinamis pada ketiga tombol navigasi utama
            (self.btn_tiket_saya, "my_tickets"), (self.btn_beranda, "booking"), (self.btn_akun, "account"),  # Pasangan tombol dan kunci tab
        ]:  # Menutup daftar tombol
            btn.bind("<Enter>", lambda e, b=btn, k=key: b.config(bg="#1d4ed8" if self.active_tab == k else "#334155"))  # Warna saat hover
            btn.bind("<Leave>", lambda e, b=btn, k=key: b.config(bg="#2563eb" if self.active_tab == k else "#1e293b"))  # Warna saat lepas hover

    def _aksi_exit(self):  # [DITAMBAHKAN] Menjalankan prosedur keluar aplikasi dengan aman
        if hasattr(self.controller, "keluar_aplikasi"):  # Mengecek apakah method keluar_aplikasi tersedia di main.py
            self.controller.keluar_aplikasi()  # Panggil dialog konfirmasi keluar dari controller utama
        else:  # Cadangan jika dipanggil langsung tanpa method keluar_aplikasi
            self.controller.destroy()  # Langsung menutup jendela aplikasi

    def perbarui_status_akun(self, active_tab: str = ""):  # Memperbarui label nama akun dan warna sorotan tab aktif
        self.active_tab = active_tab  # Menyimpan nama tab aktif saat ini
        user = self.controller.current_user  # Mengambil objek pengguna yang sedang login
        img_akun = self.controller.assets.get("icon_akun.png", max_w=20, max_h=20)  # Mengambil ikon akun
        prefix = " " if img_akun else "👤 "  # Menentukan awalan teks tergantung ketersediaan ikon

        if user:  # Jika ada pengguna yang sedang login
            self.btn_akun.config(text=f"{prefix}Akun ({user.nama_lengkap.split()[0]})")  # Tampilkan nama depan pengguna pada tombol Akun
        else:  # Jika belum login
            self.btn_akun.config(text=f"{prefix}Akun")  # Tampilkan teks standar 'Akun'

        self.btn_tiket_saya.config(bg="#2563eb" if active_tab == "my_tickets" else "#1e293b")  # Sorot biru jika tab Tiket Saya aktif
        self.btn_beranda.config(bg="#2563eb" if active_tab == "booking" else "#1e293b")  # Sorot biru jika tab Beranda aktif
        self.btn_akun.config(bg="#2563eb" if active_tab == "account" else "#1e293b")  # Sorot biru jika tab Akun aktif