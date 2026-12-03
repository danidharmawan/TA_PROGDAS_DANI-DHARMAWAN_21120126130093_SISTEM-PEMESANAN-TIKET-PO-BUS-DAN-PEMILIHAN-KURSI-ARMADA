"""
FILE: pages_auth.py — Halaman Selamat Datang (WelcomePage) & Manajemen Akun (AccountPage)
"""

import tkinter as tk  # Mengimpor library GUI Tkinter
from tkinter import ttk, messagebox  # Mengimpor widget modern ttk dan dialog pesan messagebox
from models import UserAkun  # Mengimpor class model UserAkun
from components import BottomNavBar, RoundedCard, pasang_efek_hover  # Mengimpor komponen UI kustom


def _buat_input_modern(parent, show_char: str = "") -> tk.Entry:  # Fungsi pembantu membuat kotak input dengan sorotan fokus biru
    box = tk.Frame(parent, bg="#f8fafc", highlightbackground="#cbd5e1", highlightthickness=1, padx=8, pady=4)  # Bingkai luar kotak input
    box.pack(fill="x", pady=(2, 8))  # Memenuhi lebar form
    ent = tk.Entry(box, font=("Segoe UI", 10), bg="#f8fafc", fg="#0f172a", relief="flat", show=show_char)  # Widget input teks tanpa garis bawaan
    ent.pack(fill="x")  # Memenuhi lebar bingkai luar
    ent.bind("<FocusIn>", lambda e: box.config(highlightbackground="#2563eb", highlightthickness=2))  # Nyalakan bingkai biru saat diklik
    ent.bind("<FocusOut>", lambda e: box.config(highlightbackground="#cbd5e1", highlightthickness=1))  # Kembalikan bingkai abu saat ditinggalkan
    return ent  # Mengembalikan objek tk.Entry


class WelcomePage(tk.Frame):  # Halaman Selamat Datang saat aplikasi pertama kali dibuka
    def __init__(self, parent, controller):  # Konstruktor WelcomePage
        super().__init__(parent, bg="#0f172a")  # Memanggil konstruktor Frame dengan tema latar biru gelap
        self.controller = controller  # Menyimpan referensi ke controller utama
        assets = controller.assets  # Mengambil referensi AssetManager

        tk.Frame(self, bg="#f59e0b", height=3).pack(side="top", fill="x")  # Garis aksen emas di tepi atas layar

        self.navbar = BottomNavBar(self, controller)  # Membuat bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempelkan navbar di bagian bawah layar

        main_area = tk.Frame(self, bg="#0f172a")  # Area utama bagian tengah halaman
        main_area.pack(fill="both", expand=True)  # Memenuhi seluruh sisa ruang layar

        center_box = tk.Frame(main_area, bg="#0f172a")  # Wadah konten yang dipusatkan tepat di tengah
        center_box.place(relx=0.5, rely=0.5, anchor="center")  # Memposisikan konten di titik tengah X dan Y

        pill = tk.Frame(center_box, bg="#1e293b", padx=14, pady=4, highlightbackground="#334155", highlightthickness=1)  # Lencana tagline atas
        pill.pack(pady=(0, 10))  # Menampilkan lencana tagline
        tk.Label(  # Label teks tagline perusahaan
            pill, text="✦  AGEN RESMI TRANSPORTASI ANTAR KOTA & PULAU  ✦",  # Teks tagline
            font=("Segoe UI", 8, "bold"), fg="#facc15", bg="#1e293b",  # Gaya teks emas
        ).pack()  # Menampilkan label

        img_logo = assets.get("logo_po.png", max_w=215, max_h=74)  # Memuat aset logo PO ADHIRAJASA
        if img_logo:  # Mengecek jika file logo tersedia
            tk.Label(center_box, image=img_logo, bg="#0f172a").pack(pady=(0, 6))  # Menampilkan gambar logo

        tk.Label(  # Label judul utama halaman selamat datang
            center_box, text="Selamat Datang di PO ADHIRAJASA",  # Teks sambutan
            font=("Segoe UI", 22, "bold"), fg="#ffffff", bg="#0f172a",  # Font besar tebal putih
        ).pack(pady=(0, 6))  # Menampilkan judul

        img_hero = assets.get("welcome_hero.png", max_w=380, max_h=118)  # Memuat ilustrasi armada bus
        if img_hero:  # Mengecek jika file ilustrasi tersedia
            tk.Label(center_box, image=img_hero, bg="#0f172a").pack(pady=(2, 8))  # Menampilkan ilustrasi bus

        tk.Label(  # Label deskripsi layanan rute bus
            center_box,  # Induk label
            text=(  # Teks deskripsi rute
                "Pesan tiket bus dengan pemilihan kursi kabin langsung & E-Ticket Kode QR.\n"  # Baris 1 deskripsi
                "Melayani rute Jabodetabek (Poris Plawad, Kalideres, Pulo Gebang, Bekasi Timur, Baranangsiang, Jatijajar),\n"  # Baris 2 deskripsi
                "Semarang (Banyumanik), hingga Bali (Denpasar)."  # Baris 3 deskripsi
            ),  # Menutup teks deskripsi
            font=("Segoe UI", 9), fg="#cbd5e1", bg="#0f172a", justify="center",  # Gaya teks abu terang rata tengah
        ).pack(pady=(0, 12))  # Menampilkan deskripsi

        info_card = RoundedCard(  # Kartu gelap membulat berisi ringkasan kelas armada
            center_box, bg_outer="#0f172a", bg_card="#1e293b", border_color="#334155",  # Warna tema gelap kartu
            shadow_color="#090d16", accent_color="#f59e0b", radius=14, padx=22, pady=11, width=660,  # Dimensi & aksen emas
        )  # Menutup pembuatan info_card
        info_card.pack(pady=(0, 16))  # Menampilkan kartu informasi kelas

        tk.Label(  # Label rincian perbandingan kelas Eksekutif dan Super Eksekutif
            info_card.inner,  # Ditempatkan di dalam inner frame RoundedCard
            text="• Kelas Eksekutif (2-2 | 36 Kursi)           : Air Minum, Makan Berat 1x, Bantal, Selimut, Toilet\n"  # Info kelas Eksekutif
                 "• Kelas Super Eksekutif (2-1 | 28 Kursi) : Air Minum, Makan Berat 1x, Ekstra Snack, Bantal, Selimut, Toilet",  # Info Super Eksekutif
            font=("Segoe UI", 9, "bold"), fg="#f8fafc", bg="#1e293b", justify="left",  # Gaya teks rata kiri
        ).pack(anchor="w")  # Menampilkan label rincian kelas

        btn_mulai = tk.Button(  # Tombol utama ajakan memulai pemesanan tiket
            center_box, text="Mulai Pemesanan Tiket  ➔", font=("Segoe UI", 11, "bold"),  # Teks tombol CTA
            bg="#2563eb", fg="#ffffff", activebackground="#1d4ed8", activeforeground="#ffffff",  # Warna biru cerah
            relief="flat", padx=32, pady=11, cursor="hand2",  # Gaya tombol datar lega
            command=lambda: self.controller.tampilkan_halaman("booking"),  # Berpindah ke halaman Beranda pemesanan
        )  # Menutup pembuatan btn_mulai
        btn_mulai.pack()  # Menampilkan tombol mulai
        pasang_efek_hover(btn_mulai, "#2563eb", "#1d4ed8")  # Memasang efek hover pada tombol mulai

    def on_show(self):  # Hook yang dipanggil otomatis setiap halaman WelcomePage ditampilkan
        self.navbar.perbarui_status_akun(active_tab="")  # Memperbarui status nama akun pada navbar


class AccountPage(tk.Frame):  # Halaman Manajemen Akun (Login, Daftar Baru, & Profil Pengguna)
    def __init__(self, parent, controller):  # Konstruktor AccountPage
        super().__init__(parent, bg="#eef2f6")  # Memanggil konstruktor Frame dengan latar abu terang
        self.controller = controller  # Menyimpan referensi ke controller utama

        header = tk.Frame(self, bg="#0f172a", padx=22, pady=13)  # Header atas halaman akun
        header.pack(side="top", fill="x")  # Menempel di atas layar
        tk.Label(  # Judul header halaman akun
            header, text="Manajemen Akun Penumpang — PO ADHIRAJASA",  # Teks judul
            font=("Segoe UI", 13, "bold"), fg="#ffffff", bg="#0f172a",  # Gaya teks putih tebal
        ).pack(side="left")  # Rata kiri header

        tk.Frame(self, bg="#f59e0b", height=2).pack(side="top", fill="x")  # Garis aksen emas pemisah header

        self.navbar = BottomNavBar(self, controller)  # Bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempel di bawah layar

        self.container = tk.Frame(self, bg="#eef2f6")  # Wadah dinamis untuk profil atau form login/daftar
        self.container.pack(fill="both", expand=True)  # Memenuhi area tengah layar

    def on_show(self):  # Hook yang dipanggil setiap kali tab Akun dibuka
        self.navbar.perbarui_status_akun(active_tab="account")  # Menyorot tombol Akun di navbar
        for widget in self.container.winfo_children():  # Menghapus tampilan lama di dalam container
            widget.destroy()  # Menghancurkan widget lama

        if self.controller.current_user is not None:  # Mengecek apakah pengguna sudah dalam status login
            self._bangun_tampilan_profil()  # Tampilkan kartu profil akun aktif
        else:  # Jika pengguna belum login
            self._bangun_form_login_daftar()  # Tampilkan tab form Login dan Daftar

    def _bangun_tampilan_profil(self):  # Membangun kartu informasi profil pengguna yang sedang login
        user = self.controller.current_user  # Mengambil objek UserAkun yang sedang aktif
        card = RoundedCard(  # Kartu putih membulat di tengah layar
            self.container, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna kartu putih
            shadow_color="#dbe3ed", accent_color="#2563eb", radius=16, padx=30, pady=24, width=460,  # Dimensi kartu profil
        )  # Menutup pembuatan card
        card.place(relx=0.5, rely=0.5, anchor="center")  # Memusatkan kartu di tengah layar

        img_avatar = self.controller.assets.get("avatar_default.png", max_w=76, max_h=76)  # Memuat foto avatar default
        if img_avatar:  # Mengecek jika aset avatar tersedia
            tk.Label(card.inner, image=img_avatar, bg="#ffffff").pack(pady=(0, 8))  # Menampilkan avatar di atas judul

        tk.Label(card.inner, text="Profil Akun Aktif", font=("Segoe UI", 15, "bold"), bg="#ffffff", fg="#0f172a").pack(pady=(0, 12))  # Judul kartu

        info_panel = tk.Frame(card.inner, bg="#f8fafc", padx=16, pady=12, highlightbackground="#e2e8f0", highlightthickness=1)  # Kotak detail data diri
        info_panel.pack(fill="x", pady=(0, 18))  # Menampilkan panel detail

        detail = (  # Menyusun teks biodata pengguna
            f"Nama Lengkap : {user.nama_lengkap}\n"  # Baris nama lengkap
            f"Username     : {user.username}\n"  # Baris username
            f"Email        : {user.email}\n"  # Baris email
            f"Nomor HP     : {user.no_hp}"  # Baris nomor HP
        )  # Menutup string detail
        tk.Label(info_panel, text=detail, font=("Consolas", 10), bg="#f8fafc", fg="#1e293b", justify="left").pack(anchor="w")  # Tampilkan biodata

        btn_row = tk.Frame(card.inner, bg="#ffffff")  # Baris tombol aksi profil
        btn_row.pack()  # Menampilkan baris tombol

        btn_pesan = tk.Button(  # Tombol pintasan menuju halaman pemesanan
            btn_row, text="Lanjut Pesan Tiket  ➔", font=("Segoe UI", 10, "bold"), bg="#2563eb", fg="white",  # Tampilan tombol
            relief="flat", padx=18, pady=8, cursor="hand2", command=lambda: self.controller.tampilkan_halaman("booking"),  # Pindah ke Beranda
        )  # Menutup pembuatan btn_pesan
        btn_pesan.pack(side="left", padx=6)  # Tempatkan di kiri
        pasang_efek_hover(btn_pesan, "#2563eb", "#1d4ed8")  # Pasang efek hover

        btn_out = tk.Button(  # Tombol keluar dari akun (Logout)
            btn_row, text="Keluar (Logout)", font=("Segoe UI", 10, "bold"), bg="#dc2626", fg="white",  # Warna merah tombol logout
            relief="flat", padx=18, pady=8, cursor="hand2", command=self._proses_logout,  # Panggil _proses_logout saat diklik
        )  # Menutup pembuatan btn_out
        btn_out.pack(side="left", padx=6)  # Tempatkan di kanan
        pasang_efek_hover(btn_out, "#dc2626", "#b91c1c")  # Pasang efek hover

    def _bangun_form_login_daftar(self):  # Membangun tab formulir Login dan Pendaftaran Akun Baru
        card = RoundedCard(  # Kartu putih pembungkus tab Login & Daftar
            self.container, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna kartu putih
            shadow_color="#dbe3ed", radius=16, padx=24, pady=20, width=450,  # Dimensi kartu form
        )  # Menutup pembuatan card
        card.place(relx=0.5, rely=0.5, anchor="center")  # Memusatkan kartu di tengah layar

        notebook = ttk.Notebook(card.inner, style="Modern.TNotebook")  # Membuat widget tab bergaya modern
        notebook.pack(fill="both", expand=True)  # Memenuhi area dalam kartu

        tab_login = tk.Frame(notebook, bg="#ffffff", padx=12, pady=16)  # Halaman tab pertama untuk Login
        tab_daftar = tk.Frame(notebook, bg="#ffffff", padx=12, pady=12)  # Halaman tab kedua untuk Daftar Akun Baru

        notebook.add(tab_login, text="  Login (Sudah Punya Akun)  ")  # Menambahkan tab Login ke Notebook
        notebook.add(tab_daftar, text="  Daftar (Akun Baru)  ")  # Menambahkan tab Daftar ke Notebook

        tk.Label(tab_login, text="Username / Email", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label username login
        self.ent_login_user = _buat_input_modern(tab_login)  # Input username atau email

        tk.Label(tab_login, text="Kata Sandi (Password)", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label password login
        self.ent_login_pass = _buat_input_modern(tab_login, show_char="*")  # Input password bertanda bintang

        tk.Label(  # Teks petunjuk untuk pengguna baru
            tab_login, text="Belum punya akun? Pilih tab 'Daftar (Akun Baru)' di atas untuk membuat dan menyimpan akun Anda.",  # Isi petunjuk
            font=("Segoe UI", 8, "italic"), fg="#64748b", bg="#ffffff", wraplength=360, justify="left",  # Gaya teks miring abu-abu
        ).pack(anchor="w", pady=(2, 14))  # Menampilkan petunjuk

        btn_login = tk.Button(  # Tombol proses Login
            tab_login, text="Masuk ke Akun", font=("Segoe UI", 10, "bold"), bg="#2563eb", fg="white",  # Tampilan tombol biru
            relief="flat", pady=9, cursor="hand2", command=self._proses_login,  # Panggil _proses_login saat diklik
        )  # Menutup pembuatan btn_login
        btn_login.pack(fill="x")  # Memenuhi lebar tab
        pasang_efek_hover(btn_login, "#2563eb", "#1d4ed8")  # Pasang efek hover

        fields = [  # Daftar field input untuk tab pendaftaran akun baru
            ("Nama Lengkap", "reg_nama", ""),  # Field nama lengkap
            ("Username", "reg_user", ""),  # Field username
            ("Email", "reg_email", ""),  # Field email
            ("Nomor HP / WhatsApp", "reg_hp", ""),  # Field nomor HP
            ("Buat Kata Sandi", "reg_pass", "*"),  # Field password tersembunyi
        ]  # Menutup daftar fields
        self.reg_entries = {}  # Dictionary penampung referensi widget Entry pendaftaran
        for label_txt, key, show_c in fields:  # Perulangan membangun seluruh input form pendaftaran
            tk.Label(tab_daftar, text=label_txt, font=("Segoe UI", 8, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label field
            self.reg_entries[key] = _buat_input_modern(tab_daftar, show_char=show_c)  # Simpan widget Entry ke dictionary

        btn_daftar = tk.Button(  # Tombol simpan akun baru
            tab_daftar, text="Daftar & Simpan Akun", font=("Segoe UI", 10, "bold"), bg="#16a34a", fg="white",  # Tombol hijau
            relief="flat", pady=9, cursor="hand2", command=self._proses_daftar,  # Panggil _proses_daftar saat diklik
        )  # Menutup pembuatan btn_daftar
        btn_daftar.pack(fill="x", pady=(4, 0))  # Memenuhi lebar tab
        pasang_efek_hover(btn_daftar, "#16a34a", "#15803d")  # Pasang efek hover

    def _proses_login(self):  # Memvalidasi kredensial login terhadap daftar akun tersimpan
        user_input = self.ent_login_user.get().strip()  # Mengambil input username/email tanpa spasi berlebih
        pass_input = self.ent_login_pass.get().strip()  # Mengambil input password

        if not user_input or not pass_input:  # Validasi apakah ada kolom yang kosong
            messagebox.showwarning("Input Kosong", "Masukkan username/email dan kata sandi terlebih dahulu.")  # Tampilkan peringatan
            return  # Hentikan proses login

        if not self.controller.daftar_akun:  # Validasi apakah sudah ada akun yang terdaftar
            messagebox.showinfo("Belum Ada Akun", "Belum ada akun terdaftar. Silakan daftar akun baru pada tab 'Daftar (Akun Baru)'.")  # Info daftar
            return  # Hentikan proses login

        for akun in self.controller.daftar_akun:  # Perulangan mencari kecocokan akun pada daftar_akun
            if (akun.username == user_input or akun.email == user_input) and akun.password == pass_input:  # Cek kecocokan user & password
                self.controller.current_user = akun  # Tetapkan akun yang cocok sebagai pengguna aktif
                messagebox.showinfo("Login Berhasil", f"Selamat datang, {akun.nama_lengkap}!")  # Tampilkan pesan sukses
                self.on_show()  # Perbarui tampilan halaman Akun menjadi tampilan profil
                return  # Keluar dari fungsi setelah berhasil login

        messagebox.showerror("Login Gagal", "Username/Email atau kata sandi tidak cocok.")  # Tampilkan pesan error jika tidak ada yang cocok

    def _proses_daftar(self):  # Memvalidasi dan menyimpan akun penumpang baru ke file JSON
        nama = self.reg_entries["reg_nama"].get().strip()  # Ambil input nama lengkap
        username = self.reg_entries["reg_user"].get().strip()  # Ambil input username
        email = self.reg_entries["reg_email"].get().strip()  # Ambil input email
        hp = self.reg_entries["reg_hp"].get().strip()  # Ambil input nomor HP
        password = self.reg_entries["reg_pass"].get().strip()  # Ambil input password

        if not all([nama, username, email, hp, password]):  # Memastikan kelima kolom telah diisi semua
            messagebox.showwarning("Data Belum Lengkap", "Harap isi seluruh kolom pendaftaran.")  # Peringatkan jika ada yang kosong
            return  # Hentikan pendaftaran

        for akun in self.controller.daftar_akun:  # Perulangan mengecek duplikasi username
            if akun.username.lower() == username.lower():  # Bandingkan username tanpa membedakan huruf besar/kecil
                messagebox.showwarning("Username Terpakai", "Username sudah terdaftar, gunakan username lain.")  # Peringatkan username duplikat
                return  # Hentikan pendaftaran

        akun_baru = UserAkun(username, nama, email, hp, password)  # Membuat objek UserAkun baru
        self.controller.tambah_dan_simpan_akun(akun_baru)  # Menyimpan akun ke list controller dan menulis ke akun_users.json
        self.controller.current_user = akun_baru  # Langsung login menggunakan akun yang baru dibuat
        messagebox.showinfo("Pendaftaran Berhasil", f"Akun {nama} berhasil dibuat dan tersimpan!")  # Tampilkan konfirmasi berhasil
        self.on_show()  # Perbarui tampilan ke halaman profil

    def _proses_logout(self):  # Mengeluarkan pengguna dari sesi login aktif
        self.controller.current_user = None  # Mengosongkan status pengguna aktif
        messagebox.showinfo("Logout", "Anda telah keluar dari akun.")  # Tampilkan notifikasi logout
        self.on_show()  # Kembalikan tampilan ke form Login/Daftar