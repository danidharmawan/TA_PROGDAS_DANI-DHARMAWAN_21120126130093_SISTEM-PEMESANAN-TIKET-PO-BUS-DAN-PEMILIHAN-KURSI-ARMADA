"""
FILE: main.py — Entry Point & Controller Utama Aplikasi GUI Tkinter PO ADHIRAJASA
"""

import json  # Mengimpor modul json untuk menyimpan dan membaca data akun pengguna
import os  # Mengimpor modul os untuk pengecekan dan pembentukan path file
import tkinter as tk  # Mengimpor library GUI Tkinter
from tkinter import ttk, messagebox  # [DIUBAH] Mengimpor modul tema modern ttk dan dialog konfirmasi messagebox
from models import UserAkun  # Mengimpor class model UserAkun
from structures import QueuePemesanan, StackRiwayat  # Mengimpor struktur data Queue dan Stack
from components import AssetManager  # Mengimpor pengelola aset gambar
from pages_auth import WelcomePage, AccountPage  # Mengimpor halaman autentikasi & selamat datang
from pages_booking import (  # Mengimpor seluruh halaman pemesanan tiket
    HomeBookingPage,  # Halaman Beranda pencarian jadwal
    ScheduleListPage,  # Halaman daftar jadwal bus
    SeatAndPaymentPage,  # Halaman pilih kursi & pembayaran
    TicketQRPage,  # Halaman e-ticket & Kode QR
    MyTicketsPage,  # Halaman riwayat tiket saya
)  # Menutup blok import pages_booking


class AplikasiPOBus(tk.Tk):  # Class utama aplikasi mewarisi jendela induk tk.Tk (Inheritance)
    def __init__(self):  # Konstruktor AplikasiPOBus
        super().__init__()  # Memanggil konstruktor tk.Tk untuk membuat jendela aplikasi
        self.title("Sistem Pemesanan Tiket PO ADHIRAJASA & Pemilihan Kursi Armada")  # Mengatur judul jendela aplikasi
        self.geometry("1140x710")  # Menetapkan ukuran awal jendela aplikasi (lebar 1140px x tinggi 710px)
        self.minsize(1040, 650)  # Menetapkan batas ukuran minimal jendela agar tata letak tidak berantakan
        self.configure(bg="#eef2f6")  # Mengatur warna latar dasar jendela

        self._konfigurasi_tema_modern()  # Menerapkan kustomisasi tema ttk.Style modern

        self.assets = AssetManager()  # Menginisialisasi pemuat aset gambar PNG
        icon_app = self.assets.get("app_icon.png", max_w=64, max_h=64)  # Memuat ikon aplikasi untuk bilah judul jendela
        if icon_app:  # Mengecek apakah file ikon tersedia
            self.iconphoto(False, icon_app)  # Memasang ikon pada jendela aplikasi

        self.file_akun = os.path.join(os.path.dirname(os.path.abspath(__file__)), "akun_users.json")  # Menentukan lokasi file JSON akun

        self.daftar_akun: list[UserAkun] = self._muat_data_akun()  # Memuat seluruh akun tersimpan saat aplikasi dijalankan
        self.current_user: UserAkun | None = None  # Menyimpan objek akun yang sedang login (None jika tamu)

        self.queue_pembayaran = QueuePemesanan()  # Menginisialisasi struktur data Queue (FIFO) untuk antrean pembayaran
        self.stack_tiket_saya = StackRiwayat()  # Menginisialisasi struktur data Stack (LIFO) untuk riwayat tiket terbeli

        self.cache_jadwal = {}  # Dictionary cache agar status kursi tetap tersimpan saat pengguna bolak-balik halaman
        self.search_params = {}  # Dictionary penyimpan parameter pencarian rute terakhir
        self.hasil_jadwal = []  # List penampung daftar jadwal hasil pencarian aktif
        self.selected_jadwal = None  # Menyimpan objek JadwalBus yang sedang dipilih pengguna
        self.active_ticket = None  # Menyimpan objek TiketBus aktif yang akan ditampilkan Kode QR-nya

        container = tk.Frame(self, bg="#eef2f6")  # Wadah utama penumpuk seluruh halaman aplikasi
        container.pack(fill="both", expand=True)  # Memenuhi seluruh ruang jendela aplikasi
        container.grid_rowconfigure(0, weight=1)  # Mengatur baris 0 wadah agar elastis mengikuti tinggi jendela
        container.grid_columnconfigure(0, weight=1)  # Mengatur kolom 0 wadah agar elastis mengikuti lebar jendela

        self.pages = {  # Dictionary berisi seluruh instance halaman aplikasi
            "welcome": WelcomePage(container, self),  # Halaman selamat datang awal
            "booking": HomeBookingPage(container, self),  # Halaman Beranda pencarian tiket
            "schedules": ScheduleListPage(container, self),  # Halaman daftar jadwal bus
            "seat_payment": SeatAndPaymentPage(container, self),  # Halaman pilih kursi & pembayaran
            "ticket_qr": TicketQRPage(container, self),  # Halaman E-Ticket Kode QR
            "my_tickets": MyTicketsPage(container, self),  # Halaman riwayat Tiket Saya
            "account": AccountPage(container, self),  # Halaman manajemen Akun
        }  # Menutup dictionary self.pages

        for page in self.pages.values():  # Perulangan menumpuk seluruh halaman pada koordinat grid yang sama
            page.grid(row=0, column=0, sticky="nsew")  # Menempatkan setiap Frame pada baris 0 kolom 0

        self.tampilkan_halaman("welcome")  # Menampilkan halaman selamat datang pertama kali saat aplikasi dibuka

    def _konfigurasi_tema_modern(self):  # Mengatur gaya visual widget ttk (Combobox, Notebook, Scrollbar)
        style = ttk.Style(self)  # Membuat objek pengatur tema ttk
        try:  # Mencoba mengaktifkan tema 'clam' yang mendukung kustomisasi warna penuh
            style.theme_use("clam")  # Mengaktifkan tema clam
        except tk.TclError:  # Mengabaikan jika tema tidak tersedia di sistem operasi tertentu
            pass  # Tetap gunakan tema bawaan

        style.configure(  # Mengatur gaya tampilan modern untuk dropdown Combobox
            "Modern.TCombobox", fieldbackground="#f8fafc", background="#e2e8f0", foreground="#0f172a",  # Warna dasar Combobox
            bordercolor="#cbd5e1", lightcolor="#cbd5e1", darkcolor="#cbd5e1", arrowcolor="#1e293b", padding=(8, 6),  # Garis tepi & padding
        )  # Menutup style.configure Combobox
        style.map(  # Mengatur perubahan warna Combobox saat dalam keadaan readonly atau fokus
            "Modern.TCombobox", fieldbackground=[("readonly", "#f8fafc")],  # Warna latar saat readonly
            foreground=[("readonly", "#0f172a")], bordercolor=[("focus", "#2563eb")],  # Garis tepi biru saat diklik
        )  # Menutup style.map Combobox

        style.configure("Modern.TNotebook", background="#ffffff", borderwidth=0)  # Menghilangkan garis tepi kaku pada wadah Tab
        style.configure(  # Mengatur gaya tombol Tab Login dan Daftar
            "Modern.TNotebook.Tab", background="#f1f5f9", foreground="#475569",  # Warna tab tidak aktif
            padding=(16, 8), font=("Segoe UI", 9, "bold"), borderwidth=0,  # Padding dan font tebal
        )  # Menutup style.configure Tab
        style.map(  # Mengatur warna Tab saat sedang dipilih (selected)
            "Modern.TNotebook.Tab", background=[("selected", "#2563eb")], foreground=[("selected", "#ffffff")],  # Biru aktif teks putih
        )  # Menutup style.map Tab

        style.configure(  # Mengatur gaya warna Scrollbar vertikal agar menyatu dengan tema aplikasi
            "Vertical.TScrollbar", troughcolor="#eef2f6", background="#cbd5e1", bordercolor="#eef2f6", arrowcolor="#475569",  # Warna scrollbar
        )  # Menutup style.configure Scrollbar

    def _muat_data_akun(self) -> list[UserAkun]:  # Membaca data akun pengguna dari file JSON lokal
        if not os.path.exists(self.file_akun):  # Mengecek apakah file akun_users.json sudah ada
            return []  # Kembalikan list kosong jika belum pernah ada pendaftaran
        try:  # Penanganan error pembacaan file JSON
            with open(self.file_akun, "r", encoding="utf-8") as f:  # Membuka file JSON dalam mode baca
                raw_list = json.load(f)  # Menguraikan isi file JSON menjadi list of dict
            return [  # Mengonversi setiap dictionary kembali menjadi objek UserAkun
                UserAkun(item["username"], item["nama_lengkap"], item["email"], item["no_hp"], item["password"])  # Instansiasi UserAkun
                for item in raw_list  # Iterasi seluruh data akun dari JSON
            ]  # Menutup list comprehension
        except (OSError, KeyError, json.JSONDecodeError):  # Jika file rusak atau gagal dibaca
            return []  # Kembalikan list kosong dengan aman

    def simpan_semua_akun(self):  # Menyimpan seluruh perubahan daftar_akun ke file JSON
        data_simpan = [  # Mengubah seluruh objek UserAkun menjadi dictionary agar dapat ditulis ke JSON
            {  # Dictionary satu akun
                "username": a.username, "nama_lengkap": a.nama_lengkap,  # Username dan nama lengkap
                "email": a.email, "no_hp": a.no_hp, "password": a.password,  # Email, no HP, dan password
            }  # Menutup dictionary akun
            for a in self.daftar_akun  # Iterasi seluruh akun di memori
        ]  # Menutup list data_simpan
        with open(self.file_akun, "w", encoding="utf-8") as f:  # Membuka file akun_users.json dalam mode tulis
            json.dump(data_simpan, f, indent=2)  # Menulis data JSON dengan indentasi rapi 2 spasi

    def tambah_dan_simpan_akun(self, akun_baru: UserAkun):  # Menambahkan akun baru lalu menyimpannya ke JSON
        self.daftar_akun.append(akun_baru)  # Menambahkan objek UserAkun baru ke list daftar_akun
        self.simpan_semua_akun()  # Memanggil simpan_semua_akun() agar tersimpan ke file JSON

    def tampilkan_halaman(self, nama_halaman: str):  # Mengangkat halaman (Frame) yang diminta ke lapisan paling depan
        page = self.pages[nama_halaman]  # Mengambil instance halaman tujuan dari dictionary self.pages
        if hasattr(page, "on_show"):  # Mengecek apakah halaman memiliki method lifecycle on_show()
            page.on_show()  # Jalankan on_show() untuk memperbarui data dan tampilan halaman sebelum muncul
        page.tkraise()  # Mengangkat halaman tujuan ke tumpukan paling atas agar terlihat di layar

    def keluar_aplikasi(self):  # [DITAMBAHKAN] Menampilkan konfirmasi dan menutup aplikasi dengan aman
        if messagebox.askyesno("Konfirmasi Keluar", "Apakah Anda yakin ingin keluar dari aplikasi PO ADHIRAJASA?"):  # Konfirmasi keluar
            self.destroy()  # Menutup jendela utama aplikasi


if __name__ == "__main__":  # Titik awal eksekusi program saat file main.py dijalankan langsung
    app = AplikasiPOBus()  # Membuat instance aplikasi utama PO ADHIRAJASA
    app.mainloop()  # Menjalankan event loop GUI Tkinter agar jendela tetap merespons interaksi pengguna