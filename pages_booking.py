"""
FILE: pages_booking.py — Halaman Pencarian Rute, Jadwal, Denah Kursi, QR E-Ticket, & Tiket Saya
"""

from datetime import date, datetime  # Mengimpor date & datetime untuk tanggal berangkat dan waktu transaksi
import tkinter as tk  # Mengimpor library GUI Tkinter
from tkinter import ttk, messagebox  # Mengimpor widget ttk dan messagebox
from models import JadwalBus, TiketBus  # Mengimpor model JadwalBus dan TiketBus
from structures import StackRiwayat  # Mengimpor struktur data Stack untuk riwayat pilihan kursi sementara
from data_rute import (  # Mengimpor konstanta dan fungsi logika rute dari data_rute.py
    BIAYA_TAMBAHAN_BAYI,  # Konstanta biaya bayi (Rp0)
    get_semua_label_terminal,  # Fungsi ambil semua nama terminal
    get_daftar_terminal_valid,  # Fungsi filter terminal tujuan valid beda wilayah
    buat_daftar_jadwal,  # Fungsi pembangkit jadwal bus
    konversi_label_kursi,  # Fungsi ubah indeks matriks ke nomor kursi (1A, 1B, ...)
    generate_kode_booking,  # Fungsi pembangkit kode booking unik
    format_rupiah,  # Fungsi pemformat nominal Rupiah
)  # Menutup blok import data_rute
from components import (  # Mengimpor seluruh komponen UI kustom dari components.py
    AutoSliderBanner,  # Banner otomatis bergeser
    CalendarPopup,  # Pop-up kalender pemilih tanggal
    QRCodeCanvas,  # Canvas penggambar Kode QR
    BottomNavBar,  # Bilah navigasi bawah
    RoundedCard,  # Kartu modern bersudut membulat
    aktifkan_scroll_mouse,  # Fungsi scroll roda mouse pada Canvas
    pasang_efek_hover,  # Fungsi efek hover tombol
)  # Menutup blok import components


def _hitung_durasi_teks(jam_berangkat: str, jam_tiba: str) -> str:  # Menghitung selisih waktu berangkat dan tiba menjadi format 'Xj YYm'
    try:  # Penanganan parsing string jam
        t1 = jam_berangkat.split()[0]  # Mengambil bagian jam berangkat 'HH:MM'
        t2 = jam_tiba.split()[0]  # Mengambil bagian jam tiba 'HH:MM'
        h1, m1 = map(int, t1.split(":"))  # Memecah jam dan menit berangkat menjadi integer
        h2, m2 = map(int, t2.split(":"))  # Memecah jam dan menit tiba menjadi integer
        menit_1 = h1 * 60 + m1  # Mengonversi waktu berangkat ke total menit
        menit_2 = h2 * 60 + m2  # Mengonversi waktu tiba ke total menit
        if "(+1)" in jam_tiba or menit_2 < menit_1:  # Mengecek apakah perjalanan melewati tengah malam (hari berikutnya)
            menit_2 += 24 * 60  # Menambahkan 1440 menit (24 jam)
        selisih = menit_2 - menit_1  # Menghitung selisih durasi dalam menit
        return f"{selisih // 60}j {selisih % 60:02d}m"  # Mengembalikan string durasi terformat
    except Exception:  # Cadangan jika format jam tidak standar
        return "Perjalanan Langsung"  # Mengembalikan teks default


class HomeBookingPage(tk.Frame):  # Halaman Beranda: Banner Otomatis + Form Pencarian Jadwal Bus
    def __init__(self, parent, controller):  # Konstruktor HomeBookingPage
        super().__init__(parent, bg="#eef2f6")  # Memanggil konstruktor Frame
        self.controller = controller  # Menyimpan referensi controller utama
        assets = controller.assets  # Mengambil referensi AssetManager

        self.banner = AutoSliderBanner(self, assets)  # Membuat komponen banner otomatis
        self.banner.pack(side="top", fill="x")  # Menempelkan banner di bagian atas halaman

        self.navbar = BottomNavBar(self, controller)  # Membuat bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempelkan navbar di bagian bawah halaman

        wrapper = tk.Frame(self, bg="#eef2f6", padx=28, pady=12)  # Area pembungkus kartu pencarian
        wrapper.pack(fill="both", expand=True)  # Memenuhi sisa ruang tengah

        card = RoundedCard(  # Kartu putih modern untuk form pencarian tiket
            wrapper, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna kartu
            shadow_color="#dbe3ed", radius=16, padx=26, pady=16,  # Radius dan padding kartu
        )  # Menutup pembuatan card
        card.pack(fill="x")  # Memenuhi lebar area tengah

        title_row = tk.Frame(card.inner, bg="#ffffff")  # Baris header judul form pencarian
        title_row.pack(fill="x", pady=(0, 10))  # Memenuhi lebar dalam kartu

        tk.Label(  # Judul utama form pencarian
            title_row, text="Cari Jadwal & Tiket Bus — PO ADHIRAJASA",  # Teks judul
            font=("Segoe UI", 14, "bold"), fg="#0f172a", bg="#ffffff",  # Gaya teks tebal gelap
        ).pack(side="left")  # Rata kiri

        tk.Label(  # Lencana fitur di sudut kanan judul form
            title_row, text="Pilih Kursi Langsung • E-Ticket QR",  # Teks lencana
            font=("Segoe UI", 8, "bold"), fg="#0369a1", bg="#e0f2fe", padx=10, pady=3,  # Gaya pill biru muda
        ).pack(side="right")  # Rata kanan

        grid_form = tk.Frame(card.inner, bg="#ffffff")  # Grid 3 kolom untuk Asal, Tombol Tukar, dan Tujuan
        grid_form.pack(fill="x")  # Memenuhi lebar form
        grid_form.columnconfigure(0, weight=1)  # Kolom asal elastis
        grid_form.columnconfigure(1, weight=0)  # Kolom tombol tukar tetap di tengah
        grid_form.columnconfigure(2, weight=1)  # Kolom tujuan elastis

        semua_terminal = get_semua_label_terminal()  # Mengambil daftar seluruh terminal
        self.var_asal = tk.StringVar(value="Semarang - Banyumanik")  # Nilai awal terminal keberangkatan
        valid_tujuan_awal = get_daftar_terminal_valid(self.var_asal.get())  # Mengambil daftar tujuan valid beda wilayah
        self.var_tujuan = tk.StringVar(value=valid_tujuan_awal[0])  # Nilai awal terminal tujuan
        self.selected_date = date.today()  # Menyimpan objek tanggal keberangkatan default hari ini
        self.var_tanggal = tk.StringVar(value=self.selected_date.strftime("%d-%m-%Y"))  # String tampilan tanggal DD-MM-YYYY
        self.var_penumpang = tk.IntVar(value=1)  # Variabel jumlah penumpang dewasa (default 1)
        self.var_bayi = tk.IntVar(value=0)  # Variabel jumlah bayi tanpa kursi (default 0)

        tk.Label(grid_form, text="Kota / Terminal Keberangkatan", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").grid(row=0, column=0, sticky="w")  # Label asal
        self.cb_asal = ttk.Combobox(  # Dropdown pemilih terminal keberangkatan
            grid_form, textvariable=self.var_asal, state="readonly", style="Modern.TCombobox",  # Combobox hanya-baca bergaya modern
            font=("Segoe UI", 10), values=semua_terminal,  # Daftar nilai terminal
        )  # Menutup pembuatan cb_asal
        self.cb_asal.grid(row=1, column=0, sticky="ew", pady=(4, 10))  # Tempatkan di kolom 0 baris 1
        self.cb_asal.bind("<<ComboboxSelected>>", self._on_asal_berubah)  # Panggil filter wilayah tujuan saat asal diubah

        img_swap = assets.get("icon_swap.png", max_w=20, max_h=20)  # Memuat ikon panah tukar rute
        btn_swap = tk.Button(  # Tombol tukar terminal asal dan tujuan
            grid_form, text="" if img_swap else "⇄", image=img_swap, font=("Segoe UI", 10, "bold"),  # Ikon atau simbol panah
            bg="#e2e8f0", activebackground="#cbd5e1", relief="flat", padx=10, pady=6, cursor="hand2", command=self._tukar_rute,  # Aksi tukar rute
        )  # Menutup pembuatan btn_swap
        btn_swap.grid(row=1, column=1, padx=12, pady=(4, 10))  # Tempatkan di tengah antara dropdown asal & tujuan
        pasang_efek_hover(btn_swap, "#e2e8f0", "#cbd5e1")  # Pasang efek hover

        tk.Label(grid_form, text="Kota / Terminal Tujuan", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").grid(row=0, column=2, sticky="w")  # Label tujuan
        self.cb_tujuan = ttk.Combobox(  # Dropdown pemilih terminal tujuan
            grid_form, textvariable=self.var_tujuan, state="readonly", style="Modern.TCombobox",  # Combobox hanya-baca
            font=("Segoe UI", 10), values=valid_tujuan_awal,  # Hanya menampilkan terminal beda wilayah dengan asal
        )  # Menutup pembuatan cb_tujuan
        self.cb_tujuan.grid(row=1, column=2, sticky="ew", pady=(4, 10))  # Tempatkan di kolom 2 baris 1
        self.cb_tujuan.bind("<<ComboboxSelected>>", self._on_tujuan_berubah)  # Sinkronkan jika tujuan dipilih lebih dulu

        row_bawah = tk.Frame(card.inner, bg="#ffffff")  # Baris kedua form: Tanggal, Penumpang, dan Bayi
        row_bawah.pack(fill="x", pady=(2, 10))  # Memenuhi lebar form

        f_tgl = tk.Frame(row_bawah, bg="#ffffff")  # Kolom input tanggal keberangkatan
        f_tgl.pack(side="left", fill="x", expand=True, padx=(0, 14))  # Berbagi lebar secara proporsional
        tk.Label(f_tgl, text="Tanggal Keberangkatan", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label tanggal

        self.tgl_box = tk.Frame(f_tgl, bg="#f8fafc", highlightbackground="#cbd5e1", highlightthickness=1)  # Kotak pembungkus input tanggal & tombol kalender
        self.tgl_box.pack(fill="x", pady=(4, 0))  # Memenuhi lebar kolom tanggal

        self.ent_tanggal = tk.Entry(  # Kolom teks penampil tanggal terpilih (hanya-baca)
            self.tgl_box, textvariable=self.var_tanggal, font=("Segoe UI", 10), bg="#f8fafc", fg="#0f172a",  # Gaya teks tanggal
            readonlybackground="#f8fafc", relief="flat", state="readonly", cursor="hand2",  # Membuka kalender saat diklik
        )  # Menutup pembuatan ent_tanggal
        self.ent_tanggal.pack(side="left", fill="x", expand=True, padx=(10, 4), ipady=4)  # Tempatkan di kiri kotak
        self.ent_tanggal.bind("<Button-1>", lambda e: self._buka_kalender())  # Buka pop-up kalender saat kolom diklik

        btn_tgl = tk.Button(  # Tombol buka pop-up kalender di sisi kanan kotak tanggal
            self.tgl_box, text="📅 Pilih", font=("Segoe UI", 8, "bold"), bg="#e0f2fe", fg="#0369a1",  # Tampilan tombol biru muda
            activebackground="#bae6fd", relief="flat", padx=10, pady=4, cursor="hand2", command=self._buka_kalender,  # Buka kalender
        )  # Menutup pembuatan btn_tgl
        btn_tgl.pack(side="right", padx=3, pady=3)  # Tempatkan di kanan kotak tanggal
        pasang_efek_hover(btn_tgl, "#e0f2fe", "#bae6fd")  # Pasang efek hover

        f_pnp = tk.Frame(row_bawah, bg="#ffffff")  # Kolom pilihan jumlah penumpang
        f_pnp.pack(side="left", fill="x", expand=True, padx=(0, 14))  # Berbagi lebar proporsional
        tk.Label(f_pnp, text="Jumlah Penumpang (Maks. 4)", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label penumpang
        ttk.Combobox(  # Dropdown pilihan jumlah penumpang 1 sampai 4
            f_pnp, textvariable=self.var_penumpang, state="readonly", style="Modern.TCombobox", font=("Segoe UI", 10), values=[1, 2, 3, 4],  # Pilihan 1..4
        ).pack(fill="x", pady=(4, 0))  # Menampilkan dropdown penumpang

        f_bayi = tk.Frame(row_bawah, bg="#ffffff")  # Kolom pilihan jumlah bayi
        f_bayi.pack(side="left", fill="x", expand=True)  # Berbagi lebar proporsional
        tk.Label(f_bayi, text="Jumlah Bayi (Tanpa Biaya Tambahan)", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label bayi
        ttk.Combobox(  # Dropdown pilihan jumlah bayi 0 sampai 4
            f_bayi, textvariable=self.var_bayi, state="readonly", style="Modern.TCombobox", font=("Segoe UI", 10), values=[0, 1, 2, 3, 4],  # Pilihan 0..4
        ).pack(fill="x", pady=(4, 0))  # Menampilkan dropdown bayi

        info_strip = tk.Frame(card.inner, bg="#f8fafc", padx=12, pady=7, highlightbackground="#e2e8f0", highlightthickness=1)  # Strip informasi aturan rute & bayi
        info_strip.pack(fill="x", pady=(2, 12))  # Menampilkan strip info
        tk.Label(  # Teks informasi aturan penguncian wilayah Jabodetabek dan kebijakan bayi
            info_strip,  # Wadah strip info
            text="ℹ  Pemilihan keberangkatan di wilayah Jabodetabek otomatis menonaktifkan tujuan Jabodetabek (berlaku sebaliknya). Bayi tidak dikenakan biaya tambahan dan duduk bersama pendamping.",  # Pesan info
            font=("Segoe UI", 8), fg="#475569", bg="#f8fafc",  # Gaya teks kecil abu-abu
        ).pack(anchor="w")  # Rata kiri

        img_search = assets.get("icon_search.png", max_w=18, max_h=18)  # Memuat ikon kaca pembesar
        btn_cari = tk.Button(  # Tombol utama Cari Jadwal Bus
            card.inner, text=" Cari Jadwal Bus" if img_search else "🔍 Cari Jadwal Bus", image=img_search, compound="left",  # Teks & ikon cari
            font=("Segoe UI", 11, "bold"), bg="#2563eb", fg="#ffffff", activebackground="#1d4ed8", activeforeground="#ffffff",  # Warna biru utama
            relief="flat", pady=10, cursor="hand2", command=self._cari_jadwal,  # Jalankan pencarian jadwal saat diklik
        )  # Menutup pembuatan btn_cari
        btn_cari.pack(fill="x")  # Memenuhi lebar kartu
        pasang_efek_hover(btn_cari, "#2563eb", "#1d4ed8")  # Pasang efek hover

    def on_show(self):  # Hook yang dipanggil setiap halaman Beranda ditampilkan
        self.navbar.perbarui_status_akun(active_tab="booking")  # Sorot tombol Beranda pada navbar
        if self.selected_date < date.today():  # Pastikan tanggal terpilih tidak tertinggal di hari kemarin jika ganti hari
            self.selected_date = date.today()  # Reset ke hari ini
            self.var_tanggal.set(self.selected_date.strftime("%d-%m-%Y"))  # Perbarui tampilan teks tanggal

    def _buka_kalender(self):  # Membuka pop-up kalender tepat di bawah kotak tanggal
        CalendarPopup(  # Instansiasi CalendarPopup
            self, initial_date=self.selected_date, on_select=self._on_tanggal_dipilih, anchor_widget=self.tgl_box,  # Parameter kalender
        )  # Menutup pemanggilan CalendarPopup

    def _on_tanggal_dipilih(self, tgl_baru: date):  # Callback penerima tanggal baru dari CalendarPopup
        self.selected_date = tgl_baru  # Simpan objek date baru
        self.var_tanggal.set(tgl_baru.strftime("%d-%m-%Y"))  # Perbarui teks tanggal pada kotak input

    def _on_asal_berubah(self, event=None):  # Memperbarui daftar tujuan valid setiap kali terminal asal diganti
        asal = self.var_asal.get()  # Ambil terminal asal yang dipilih
        daftar_tujuan_valid = get_daftar_terminal_valid(asal)  # Filter terminal tujuan agar tidak satu wilayah dengan asal
        self.cb_tujuan["values"] = daftar_tujuan_valid  # Perbarui pilihan dropdown tujuan
        if self.var_tujuan.get() not in daftar_tujuan_valid:  # Jika tujuan sebelumnya berada di wilayah yang sama
            self.var_tujuan.set(daftar_tujuan_valid[0])  # Otomatis pilih tujuan valid pertama

    def _on_tujuan_berubah(self, event=None):  # Memastikan terminal asal tetap valid saat tujuan diganti
        tujuan = self.var_tujuan.get()  # Ambil terminal tujuan yang dipilih
        daftar_asal_valid = get_daftar_terminal_valid(tujuan)  # Ambil daftar asal yang beda wilayah dengan tujuan
        if self.var_asal.get() not in daftar_asal_valid:  # Jika asal berada di wilayah yang sama
            self.var_asal.set(daftar_asal_valid[0])  # Ubah asal ke terminal valid pertama
            self._on_asal_berubah()  # Sinkronkan kembali daftar tujuan

    def _tukar_rute(self):  # Menukar posisi terminal keberangkatan dan tujuan
        asal_lama = self.var_asal.get()  # Simpan terminal asal sebelum ditukar
        tujuan_lama = self.var_tujuan.get()  # Simpan terminal tujuan sebelum ditukar
        self.var_asal.set(tujuan_lama)  # Set terminal tujuan lama menjadi asal baru
        self._on_asal_berubah()  # Perbarui daftar pilihan tujuan valid
        if asal_lama in self.cb_tujuan["values"]:  # Pastikan asal lama tersedia di daftar tujuan baru
            self.var_tujuan.set(asal_lama)  # Set asal lama menjadi tujuan baru

    def _cari_jadwal(self):  # Memvalidasi form pencarian dan memuat daftar jadwal bus
        asal = self.var_asal.get()  # Ambil terminal keberangkatan
        tujuan = self.var_tujuan.get()  # Ambil terminal tujuan
        if self.selected_date < date.today():  # Validasi tanggal keberangkatan tidak boleh sebelum hari ini
            messagebox.showwarning("Tanggal Tidak Valid", "Tanggal keberangkatan tidak boleh sebelum hari ini.")  # Peringatkan pengguna
            return  # Hentikan pencarian

        tanggal = self.selected_date.strftime("%d-%m-%Y")  # Format tanggal ke string DD-MM-YYYY
        jml_pnp = int(self.var_penumpang.get())  # Ambil jumlah penumpang
        jml_bayi = int(self.var_bayi.get())  # Ambil jumlah bayi

        if asal not in get_daftar_terminal_valid(tujuan):  # Validasi pengaman aturan wilayah asal != tujuan
            messagebox.showerror("Rute Tidak Valid", "Kota keberangkatan dan tujuan tidak boleh berada pada wilayah yang sama.")  # Pesan error
            return  # Hentikan pencarian

        self.controller.search_params = {  # Simpan parameter pencarian aktif ke controller
            "asal": asal, "tujuan": tujuan, "tanggal": tanggal, "penumpang": jml_pnp, "bayi": jml_bayi,  # Pasangan key-value parameter
        }  # Menutup dictionary search_params

        rute_key = (asal, tujuan, tanggal)  # Kunci cache berdasarkan kombinasi rute dan tanggal
        if rute_key not in self.controller.cache_jadwal:  # Jika jadwal untuk rute & tanggal ini belum pernah dibuat
            self.controller.cache_jadwal[rute_key] = buat_daftar_jadwal(asal, tujuan)  # Bangkitkan jadwal baru dan simpan di cache

        self.controller.hasil_jadwal = self.controller.cache_jadwal[rute_key]  # Muat jadwal dari cache ke hasil pencarian
        self.controller.tampilkan_halaman("schedules")  # Pindah ke halaman Daftar Jadwal Bus


class ScheduleListPage(tk.Frame):  # Halaman Daftar Jadwal Bus hasil pencarian
    def __init__(self, parent, controller):  # Konstruktor ScheduleListPage
        super().__init__(parent, bg="#eef2f6")  # Memanggil konstruktor Frame
        self.controller = controller  # Menyimpan referensi controller utama

        header = tk.Frame(self, bg="#0f172a", padx=20, pady=12)  # Header gelap halaman jadwal
        header.pack(side="top", fill="x")  # Menempel di atas layar

        btn_back = tk.Button(  # Tombol kembali ke form pencarian Beranda
            header, text="⬅ Ubah Pencarian", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="white",  # Gaya tombol kembali
            relief="flat", padx=14, pady=5, cursor="hand2", command=lambda: self.controller.tampilkan_halaman("booking"),  # Kembali ke Beranda
        )  # Menutup pembuatan btn_back
        btn_back.pack(side="left", padx=(0, 14))  # Tempatkan di kiri header
        pasang_efek_hover(btn_back, "#1e293b", "#334155")  # Pasang efek hover

        self.lbl_header_rute = tk.Label(  # Label ringkasan rute, tanggal, dan jumlah penumpang di header
            header, text="Jadwal Keberangkatan Bus", font=("Segoe UI", 12, "bold"), fg="white", bg="#0f172a",  # Teks putih tebal
        )  # Menutup pembuatan label
        self.lbl_header_rute.pack(side="left")  # Rata kiri setelah tombol kembali

        tk.Frame(self, bg="#f59e0b", height=2).pack(side="top", fill="x")  # Garis aksen emas pemisah header

        self.navbar = BottomNavBar(self, controller)  # Bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempel di bawah layar

        outer = tk.Frame(self, bg="#eef2f6")  # Wadah area daftar jadwal yang dapat di-scroll
        outer.pack(fill="both", expand=True)  # Memenuhi sisa ruang tengah

        self.canvas_sched = tk.Canvas(outer, bg="#eef2f6", highlightthickness=0)  # Canvas scrollable untuk kartu jadwal
        sb = ttk.Scrollbar(outer, orient="vertical", command=self.canvas_sched.yview)  # Scrollbar vertikal di kanan
        self.list_container = tk.Frame(self.canvas_sched, bg="#eef2f6", padx=26, pady=12)  # Frame penampung kartu-kartu jadwal

        self._win_id = self.canvas_sched.create_window((0, 0), window=self.list_container, anchor="nw")  # Masukkan Frame ke dalam Canvas
        self.list_container.bind("<Configure>", lambda e: self.canvas_sched.configure(scrollregion=self.canvas_sched.bbox("all")))  # Atur batas scroll
        self.canvas_sched.bind("<Configure>", lambda e: self.canvas_sched.itemconfigure(self._win_id, width=e.width))  # Sesuaikan lebar isi Canvas
        self.canvas_sched.configure(yscrollcommand=sb.set)  # Hubungkan Canvas dengan Scrollbar

        self.canvas_sched.pack(side="left", fill="both", expand=True)  # Tampilkan Canvas
        sb.pack(side="right", fill="y")  # Tampilkan Scrollbar
        aktifkan_scroll_mouse(self.canvas_sched)  # Aktifkan scroll roda mouse

    def on_show(self):  # Hook yang dipanggil setiap halaman Daftar Jadwal dibuka
        self.navbar.perbarui_status_akun(active_tab="booking")  # Sorot tombol Beranda di navbar
        self.canvas_sched.yview_moveto(0)  # Kembalikan posisi scroll ke paling atas
        params = self.controller.search_params  # Ambil parameter pencarian aktif
        self.lbl_header_rute.config(  # Perbarui teks header rute dan tanggal
            text=f"{params['asal']}  ➔  {params['tujuan']}  |  {params['tanggal']} ({params['penumpang']} Penumpang, {params['bayi']} Bayi)"  # Format ringkasan
        )  # Menutup config

        for w in self.list_container.winfo_children():  # Hapus kartu jadwal lama sebelum merender yang baru
            w.destroy()  # Hancurkan widget lama

        for jadwal in self.controller.hasil_jadwal:  # Perulangan membuat kartu untuk setiap jadwal bus
            self._buat_kartu_jadwal(jadwal, params["penumpang"], params["bayi"])  # Render satu kartu jadwal

    def _buat_kartu_jadwal(self, jadwal: JadwalBus, jml_pnp: int, jml_bayi: int):  # Membangun tampilan kartu satu jadwal bus
        assets = self.controller.assets  # Mengambil referensi AssetManager
        is_super = "Super" in jadwal.armada.nama_kelas  # Mengecek apakah kelas armada adalah Super Eksekutif

        card = RoundedCard(  # Kartu membulat dengan strip aksen emas (Super Eksekutif) atau biru (Eksekutif)
            self.list_container, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna dasar kartu
            shadow_color="#dbe3ed", accent_color="#f59e0b" if is_super else "#2563eb", radius=14, padx=22, pady=11,  # Strip aksen sesuai kelas
        )  # Menutup pembuatan card
        card.pack(fill="x", pady=5)  # Menampilkan kartu jadwal

        kiri = tk.Frame(card.inner, bg="#ffffff")  # Kolom kiri kartu: nama PO, timeline jam, dan ikon fasilitas
        kiri.pack(side="left", fill="both", expand=True)  # Memenuhi sisi kiri kartu

        badge_bg = "#fef3c7" if is_super else "#e0f2fe"  # Warna latar lencana kelas (kuning emas / biru muda)
        badge_fg = "#b45309" if is_super else "#0369a1"  # Warna teks lencana kelas

        sisa_kursi = jadwal.armada.hitung_kursi_tersedia()  # Menghitung sisa kursi tersedia aktual dari matriks 2D
        kapasitas = jadwal.armada.get_kapasitas_total()  # Menghitung kapasitas total armada

        top_row = tk.Frame(kiri, bg="#ffffff")  # Baris atas: Nama PO, kode jadwal, lencana kelas, dan sisa kursi
        top_row.pack(anchor="w")  # Rata kiri

        tk.Label(top_row, text=f"{jadwal.nama_po} ({jadwal.kode_jadwal})", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#0f172a").pack(side="left", padx=(0, 10))  # Nama PO
        tk.Label(top_row, text=jadwal.armada.nama_kelas, font=("Segoe UI", 8, "bold"), bg=badge_bg, fg=badge_fg, padx=9, pady=2).pack(side="left", padx=(0, 8))  # Lencana kelas

        kursi_bg = "#dcfce7" if sisa_kursi >= jml_pnp else "#fee2e2"  # Latar hijau jika kursi cukup, merah jika kurang
        kursi_fg = "#15803d" if sisa_kursi >= jml_pnp else "#b91c1c"  # Teks hijau/merah status kursi
        tk.Label(  # Lencana indikator sisa kursi tersedia
            top_row, text=f"● Tersedia {sisa_kursi} / {kapasitas} Kursi", font=("Segoe UI", 8, "bold"),  # Teks sisa kursi
            bg=kursi_bg, fg=kursi_fg, padx=9, pady=2,  # Gaya lencana
        ).pack(side="left")  # Tempatkan di sebelah lencana kelas

        timeline_row = tk.Frame(kiri, bg="#ffffff")  # Baris tengah: visualisasi timeline jam berangkat -> durasi -> jam tiba
        timeline_row.pack(anchor="w", pady=(6, 6))  # Rata kiri

        durasi_str = _hitung_durasi_teks(jadwal.jam_berangkat, jadwal.jam_tiba)  # Menghitung durasi perjalanan
        tk.Label(timeline_row, text=jadwal.jam_berangkat, font=("Segoe UI", 11, "bold"), fg="#0f172a", bg="#ffffff").pack(side="left")  # Jam berangkat
        tk.Label(timeline_row, text=f"   ●━━━━  {durasi_str}  ━━━━●   ", font=("Segoe UI", 8, "bold"), fg="#64748b", bg="#ffffff").pack(side="left")  # Garis durasi
        tk.Label(timeline_row, text=jadwal.jam_tiba, font=("Segoe UI", 11, "bold"), fg="#0f172a", bg="#ffffff").pack(side="left")  # Jam tiba

        fas_row = tk.Frame(kiri, bg="#ffffff")  # Baris bawah: deretan lencana ikon fasilitas armada
        fas_row.pack(anchor="w")  # Rata kiri
        for icon_file, label_fas in jadwal.armada.get_fasilitas_detail():  # Perulangan menampilkan ikon dan nama tiap fasilitas
            item_box = tk.Frame(fas_row, bg="#f8fafc", padx=7, pady=2, highlightbackground="#e2e8f0", highlightthickness=1)  # Kotak kecil per fasilitas
            item_box.pack(side="left", padx=(0, 6))  # Susun mendatar ke kanan
            img_f = assets.get(icon_file, max_w=16, max_h=16)  # Memuat ikon fasilitas
            if img_f:  # Jika ikon tersedia
                tk.Label(item_box, image=img_f, bg="#f8fafc").pack(side="left", padx=(0, 4))  # Tampilkan ikon
            tk.Label(item_box, text=label_fas, font=("Segoe UI", 8), fg="#475569", bg="#f8fafc").pack(side="left")  # Tampilkan nama fasilitas

        kanan = tk.Frame(card.inner, bg="#ffffff")  # Kolom kanan kartu: harga per kursi, total estimasi, dan tombol pilih
        kanan.pack(side="right", padx=(12, 0))  # Rata kanan kartu

        total_estimasi = (jadwal.harga_per_kursi * jml_pnp) + (BIAYA_TAMBAHAN_BAYI * jml_bayi)  # Menghitung total tarif seluruh penumpang
        tk.Label(kanan, text=f"{format_rupiah(jadwal.harga_per_kursi)} / kursi", font=("Segoe UI", 12, "bold"), fg="#2563eb", bg="#ffffff").pack(anchor="e")  # Harga satuan

        info_bayi = f" + {jml_bayi} Bayi (Gratis)" if jml_bayi > 0 else ""  # Keterangan tambahan jika ada penumpang bayi
        tk.Label(  # Label total estimasi biaya
            kanan, text=f"Total ({jml_pnp} Pnp{info_bayi}): {format_rupiah(total_estimasi)}", font=("Segoe UI", 8), fg="#64748b", bg="#ffffff",  # Teks total
        ).pack(anchor="e", pady=(0, 6))  # Rata kanan

        btn_bg = "#16a34a" if sisa_kursi >= jml_pnp else "#94a3b8"  # Warna tombol hijau jika kursi tersedia, abu jika penuh
        btn_pilih = tk.Button(  # Tombol memilih jadwal menuju halaman denah kursi
            kanan, text="Pilih Jadwal  ➔", font=("Segoe UI", 9, "bold"), bg=btn_bg, fg="white",  # Tampilan tombol
            relief="flat", padx=16, pady=6, cursor="hand2", command=lambda j=jadwal: self._pilih_jadwal(j),  # Panggil _pilih_jadwal
        )  # Menutup pembuatan btn_pilih
        btn_pilih.pack(anchor="e")  # Rata kanan
        if sisa_kursi >= jml_pnp:  # Pasang efek hover hanya jika jadwal masih bisa dipilih
            pasang_efek_hover(btn_pilih, "#16a34a", "#15803d")  # Pasang efek hover hijau tua

    def _pilih_jadwal(self, jadwal: JadwalBus):  # Memvalidasi ketersediaan kursi dan membuka halaman pilih kursi
        if jadwal.armada.hitung_kursi_tersedia() < self.controller.search_params["penumpang"]:  # Cek apakah sisa kursi mencukupi
            messagebox.showwarning("Kursi Tidak Cukup", "Sisa kursi pada jadwal ini kurang dari jumlah penumpang.")  # Tampilkan peringatan
            return  # Hentikan perpindahan halaman
        self.controller.selected_jadwal = jadwal  # Simpan objek jadwal terpilih ke controller
        self.controller.tampilkan_halaman("seat_payment")  # Pindah ke halaman Pemilihan Kursi & Pembayaran


class SeatAndPaymentPage(tk.Frame):  # Halaman Input Data Penumpang, Denah Kursi Kabin, & Pembayaran
    def __init__(self, parent, controller):  # Konstruktor SeatAndPaymentPage
        super().__init__(parent, bg="#eef2f6")  # Memanggil konstruktor Frame
        self.controller = controller  # Menyimpan referensi controller utama
        self.stack_kursi_terpilih = StackRiwayat()  # Inisialisasi Stack khusus untuk melacak urutan klik kursi (fitur Undo)
        self.entry_penumpang = []  # List penampung tuple widget input (nama, identitas) penumpang
        self.entry_bayi = []  # List penampung widget input nama bayi

        header = tk.Frame(self, bg="#0f172a", padx=20, pady=11)  # Header halaman pilih kursi & pembayaran
        header.pack(side="top", fill="x")  # Menempel di atas layar

        btn_back = tk.Button(  # Tombol kembali ke daftar jadwal
            header, text="⬅ Kembali ke Jadwal", font=("Segoe UI", 9, "bold"), bg="#1e293b", fg="white",  # Gaya tombol
            relief="flat", padx=14, pady=5, cursor="hand2", command=lambda: self.controller.tampilkan_halaman("schedules"),  # Kembali ke jadwal
        )  # Menutup pembuatan btn_back
        btn_back.pack(side="left", padx=(0, 14))  # Rata kiri header
        pasang_efek_hover(btn_back, "#1e293b", "#334155")  # Pasang efek hover

        self.lbl_judul = tk.Label(header, text="Input Penumpang, Pilih Kursi & Pembayaran", font=("Segoe UI", 12, "bold"), fg="white", bg="#0f172a")  # Judul header
        self.lbl_judul.pack(side="left")  # Rata kiri setelah tombol kembali

        tk.Frame(self, bg="#f59e0b", height=2).pack(side="top", fill="x")  # Garis aksen emas pemisah header

        self.navbar = BottomNavBar(self, controller)  # Bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempel di bawah layar

        body = tk.Frame(self, bg="#eef2f6", padx=18, pady=10)  # Area utama terbagi dua panel (Kiri: Form, Kanan: Denah Kursi)
        body.pack(fill="both", expand=True)  # Memenuhi sisa tinggi layar

        left_card = RoundedCard(  # Kartu panel kiri dengan fill_height=True agar tidak terpotong saat full screen
            body, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna kartu
            shadow_color="#dbe3ed", radius=14, padx=8, pady=8, fill_height=True,  # Mode tinggi penuh layar
        )  # Menutup pembuatan left_card
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 12))  # Memenuhi sisi kiri body

        self.canvas_form = tk.Canvas(left_card.inner, bg="#ffffff", highlightthickness=0)  # Canvas scrollable untuk form kiri
        scrollbar = ttk.Scrollbar(left_card.inner, orient="vertical", command=self.canvas_form.yview)  # Scrollbar panel kiri
        self.form_inner = tk.Frame(self.canvas_form, bg="#ffffff", padx=12, pady=8)  # Frame isi form penumpang & pembayaran

        self._form_win_id = self.canvas_form.create_window((0, 0), window=self.form_inner, anchor="nw")  # Masukkan form_inner ke Canvas
        self.form_inner.bind("<Configure>", lambda e: self.canvas_form.configure(scrollregion=self.canvas_form.bbox("all")))  # Update area scroll
        self.canvas_form.bind("<Configure>", lambda e: self.canvas_form.itemconfigure(self._form_win_id, width=e.width))  # Sesuaikan lebar form
        self.canvas_form.configure(yscrollcommand=scrollbar.set)  # Hubungkan Canvas dengan Scrollbar

        self.canvas_form.pack(side="left", fill="both", expand=True)  # Tampilkan Canvas form kiri
        scrollbar.pack(side="right", fill="y")  # Tampilkan Scrollbar kiri
        aktifkan_scroll_mouse(self.canvas_form)  # Aktifkan scroll mouse pada panel kiri

        right_card = RoundedCard(  # Kartu panel kanan untuk denah kursi dengan fill_height=True
            body, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna kartu
            shadow_color="#dbe3ed", radius=14, padx=6, pady=6, width=470, fill_height=True,  # Lebar tetap 470px & tinggi penuh
        )  # Menutup pembuatan right_card
        right_card.pack(side="right", fill="y")  # Menempel di sisi kanan body

        self.canvas_seat = tk.Canvas(right_card.inner, bg="#ffffff", highlightthickness=0)  # Canvas scrollable untuk denah kabin
        sb_seat = ttk.Scrollbar(right_card.inner, orient="vertical", command=self.canvas_seat.yview)  # Scrollbar panel kanan
        self.right_panel = tk.Frame(self.canvas_seat, bg="#ffffff")  # Frame isi denah kursi bus

        self._seat_win_id = self.canvas_seat.create_window((0, 0), window=self.right_panel, anchor="nw")  # Masukkan right_panel ke Canvas
        self.right_panel.bind("<Configure>", lambda e: self.canvas_seat.configure(scrollregion=self.canvas_seat.bbox("all")))  # Update area scroll
        self.canvas_seat.bind("<Configure>", lambda e: self.canvas_seat.itemconfigure(self._seat_win_id, width=e.width))  # Sesuaikan lebar panel kanan
        self.canvas_seat.configure(yscrollcommand=sb_seat.set)  # Hubungkan Canvas dengan Scrollbar

        self.canvas_seat.pack(side="left", fill="both", expand=True)  # Tampilkan Canvas panel kanan
        sb_seat.pack(side="right", fill="y")  # Tampilkan Scrollbar kanan
        aktifkan_scroll_mouse(self.canvas_seat)  # Aktifkan scroll mouse pada denah kursi

    def on_show(self):  # Hook yang dipanggil setiap halaman pilih kursi & pembayaran dibuka
        self.navbar.perbarui_status_akun(active_tab="booking")  # Sorot tombol Beranda di navbar
        self.canvas_form.yview_moveto(0)  # Reset posisi scroll kiri ke atas
        self.canvas_seat.yview_moveto(0)  # Reset posisi scroll kanan ke atas
        self.stack_kursi_terpilih.clear()  # Kosongkan tumpukan kursi terpilih sebelumnya
        self.entry_penumpang.clear()  # Kosongkan daftar widget input penumpang
        self.entry_bayi.clear()  # Kosongkan daftar widget input bayi

        jadwal = self.controller.selected_jadwal  # Ambil objek JadwalBus yang sedang dipilih
        params = self.controller.search_params  # Ambil parameter pencarian aktif
        self.lbl_judul.config(text=f"{jadwal.nama_po} | {jadwal.armada.nama_kelas} ({jadwal.asal} ➔ {jadwal.tujuan})")  # Update judul header

        self._bangun_form_kiri(jadwal, params)  # Render form penumpang dan rincian pembayaran di panel kiri
        self._bangun_denah_kursi(jadwal, params["penumpang"])  # Render denah kabin bus di panel kanan

    def _bangun_form_kiri(self, jadwal: JadwalBus, params: dict):  # Membangun seluruh elemen form kiri
        assets = self.controller.assets  # Mengambil referensi AssetManager
        for w in self.form_inner.winfo_children():  # Hapus widget lama pada panel kiri
            w.destroy()  # Hancurkan widget lama

        tk.Label(self.form_inner, text="1. Data Penumpang Utama", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#0f172a").pack(anchor="w", pady=(0, 6))  # Judul bagian 1

        user = self.controller.current_user  # Mengambil data akun jika pengguna sudah login untuk auto-fill
        for i in range(params["penumpang"]):  # Perulangan membuat kotak input sesuai jumlah penumpang
            box = tk.Frame(self.form_inner, bg="#f8fafc", padx=12, pady=8, highlightbackground="#e2e8f0", highlightthickness=1)  # Kotak per penumpang
            box.pack(fill="x", pady=4)  # Memenuhi lebar form

            tk.Label(box, text=f"Penumpang {i + 1}", font=("Segoe UI", 9, "bold"), bg="#f8fafc", fg="#1e293b").pack(anchor="w")  # Label nomor penumpang
            ent_nama = tk.Entry(box, font=("Segoe UI", 9), bg="#ffffff", relief="solid", bd=1)  # Input nama penumpang
            ent_nama.pack(fill="x", pady=(3, 5), ipady=2)  # Tampilkan input nama
            if i == 0 and user:  # Jika penumpang pertama dan pengguna sudah login
                ent_nama.insert(0, user.nama_lengkap)  # Isi otomatis nama lengkap dari profil akun

            tk.Label(box, text="No. HP / Identitas (KTP/SIM)", font=("Segoe UI", 8), fg="#475569", bg="#f8fafc").pack(anchor="w")  # Label identitas
            ent_id = tk.Entry(box, font=("Segoe UI", 9), bg="#ffffff", relief="solid", bd=1)  # Input nomor HP atau KTP
            ent_id.pack(fill="x", pady=(2, 0), ipady=2)  # Tampilkan input identitas
            if i == 0 and user:  # Jika penumpang pertama dan pengguna sudah login
                ent_id.insert(0, user.no_hp)  # Isi otomatis nomor HP dari profil akun

            self.entry_penumpang.append((ent_nama, ent_id))  # Simpan pasangan widget Entry ke list

        if params["bayi"] > 0:  # Jika pengguna menyertakan penumpang bayi
            tk.Label(  # Judul bagian 2: Data Bayi
                self.form_inner, text=f"2. Data Bayi ({params['bayi']} Bayi - Tanpa Biaya Tambahan)",  # Teks bagian bayi
                font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0369a1",  # Gaya teks biru
            ).pack(anchor="w", pady=(10, 4))  # Rata kiri

            for b in range(params["bayi"]):  # Perulangan membuat input nama bayi
                ent_b = tk.Entry(self.form_inner, font=("Segoe UI", 9), bg="#f0f9ff", relief="solid", bd=1)  # Input nama bayi
                ent_b.pack(fill="x", pady=2, ipady=2)  # Tampilkan input bayi
                ent_b.insert(0, f"Bayi {b + 1}")  # Isi nilai awal 'Bayi 1', dst.
                self.entry_bayi.append(ent_b)  # Simpan widget input bayi ke list

        tk.Label(self.form_inner, text="3. Rincian & Metode Pembayaran", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#0f172a").pack(anchor="w", pady=(12, 6))  # Judul bagian 3

        biaya_pnp = jadwal.harga_per_kursi * params["penumpang"]  # Menghitung total biaya kursi penumpang
        biaya_bayi = BIAYA_TAMBAHAN_BAYI * params["bayi"]  # Menghitung biaya bayi (0)
        total = biaya_pnp + biaya_bayi  # Menghitung total keseluruhan tagihan

        ringkasan_box = tk.Frame(self.form_inner, bg="#eff6ff", padx=12, pady=9, highlightbackground="#bfdbfe", highlightthickness=1)  # Kotak biru rincian biaya
        ringkasan_box.pack(fill="x", pady=(0, 8))  # Memenuhi lebar form

        ringkasan = (  # Menyusun teks struk rincian biaya
            f"Kursi ({params['penumpang']} x {format_rupiah(jadwal.harga_per_kursi)}) : {format_rupiah(biaya_pnp)}\n"  # Rincian biaya kursi
            f"Bayi ({params['bayi']} Bayi)              : Gratis (Rp0)\n"  # Rincian biaya bayi
            f"-----------------------------------------\n"  # Garis pemisah
            f"TOTAL PEMBAYARAN            : {format_rupiah(total)}"  # Total nominal pembayaran
        )  # Menutup string ringkasan
        tk.Label(ringkasan_box, text=ringkasan, font=("Consolas", 9, "bold"), bg="#eff6ff", fg="#1e3a8a", justify="left").pack(anchor="w")  # Tampilkan rincian

        tk.Label(self.form_inner, text="Pilih Metode Pembayaran", font=("Segoe UI", 9, "bold"), fg="#334155", bg="#ffffff").pack(anchor="w")  # Label metode bayar
        self.var_metode = tk.StringVar(value="QRIS Instan")  # Variabel pilihan metode pembayaran (default QRIS)
        ttk.Combobox(  # Dropdown metode pembayaran
            self.form_inner, textvariable=self.var_metode, state="readonly", style="Modern.TCombobox", font=("Segoe UI", 9),  # Gaya dropdown
            values=[  # Daftar kanal pembayaran yang didukung
                "QRIS Instan", "Transfer Bank BCA", "Transfer Bank Mandiri",  # QRIS dan bank utama
                "Transfer Bank BRI", "Transfer Bank BNI", "Gerai Alfamart", "Gerai Indomaret",  # Bank BUMN dan gerai ritel
            ],  # Menutup daftar metode pembayaran
        ).pack(fill="x", pady=(3, 8))  # Tampilkan dropdown metode pembayaran

        logo_strip = tk.Frame(self.form_inner, bg="#f8fafc", padx=8, pady=6, highlightbackground="#e2e8f0", highlightthickness=1)  # Wadah logo bank & gerai pembayaran
        logo_strip.pack(fill="x", pady=(0, 12))  # Tampilkan strip logo

        row_logo_1 = tk.Frame(logo_strip, bg="#f8fafc")  # Baris pertama lencana logo pembayaran
        row_logo_1.pack(anchor="w", pady=(0, 4))  # Rata kiri
        row_logo_2 = tk.Frame(logo_strip, bg="#f8fafc")  # Baris kedua lencana logo pembayaran
        row_logo_2.pack(anchor="w")  # Rata kiri

        logo_files = [  # Daftar nama file logo kanal pembayaran di folder assets
            "logo_qris.png", "logo_bca.png", "logo_mandiri.png", "logo_bri.png",  # Baris 1 (4 logo)
            "logo_bni.png", "logo_alfamart.png", "logo_indomaret.png",  # Baris 2 (3 logo)
        ]  # Menutup daftar logo_files
        for idx_l, lf in enumerate(logo_files):  # Perulangan memuat dan menampilkan 7 logo kanal pembayaran
            img_l = assets.get(lf, max_w=54, max_h=22)  # Memuat logo kanal pembayaran
            target_row = row_logo_1 if idx_l < 4 else row_logo_2  # Membagi 4 logo di baris atas dan 3 logo di baris bawah
            if img_l:  # Jika gambar logo tersedia
                tk.Label(target_row, image=img_l, bg="#ffffff", bd=1, relief="solid").pack(side="left", padx=3)  # Tampilkan logo dalam bingkai kecil

        btn_bayar = tk.Button(  # Tombol eksekusi pembayaran tiket
            self.form_inner, text=f"💳 Bayar Sekarang ({format_rupiah(total)})", font=("Segoe UI", 10, "bold"),  # Teks & nominal bayar
            bg="#16a34a", fg="white", relief="flat", pady=10, cursor="hand2",  # Warna hijau tombol bayar
            command=lambda: self._proses_pembayaran(total, biaya_bayi),  # Jalankan transaksi saat diklik
        )  # Menutup pembuatan btn_bayar
        btn_bayar.pack(fill="x", pady=(0, 6))  # Memenuhi lebar form
        pasang_efek_hover(btn_bayar, "#16a34a", "#15803d")  # Pasang efek hover hijau tua

    def _bangun_denah_kursi(self, jadwal: JadwalBus, target_kursi: int):  # Membangun visualisasi denah kabin bus di panel kanan
        assets = self.controller.assets  # Mengambil referensi AssetManager
        for w in self.right_panel.winfo_children():  # Hapus widget lama di panel kanan
            w.destroy()  # Hancurkan widget lama

        armada = jadwal.armada  # Mengambil objek armada bus
        tk.Label(  # Header gelap judul denah kabin
            self.right_panel, text=f"Denah Kabin — Pilih {target_kursi} Kursi ({armada.nama_kelas})",  # Judul denah kursi
            font=("Segoe UI", 10, "bold"), bg="#0f172a", fg="white", pady=7,  # Gaya header gelap
        ).pack(fill="x")  # Memenuhi lebar panel kanan

        self.lbl_kursi_dipilih = tk.Label(  # Banner kuning penampil daftar kursi yang sedang dipilih
            self.right_panel, text=f"Kursi Dipilih (0 / {target_kursi}): -", font=("Segoe UI", 9, "bold"),  # Teks status kursi terpilih
            bg="#fef9c3", fg="#854d0e", pady=4,  # Warna kuning lembut
        )  # Menutup pembuatan label
        self.lbl_kursi_dipilih.pack(fill="x")  # Memenuhi lebar panel kanan

        cabin_shell = tk.Frame(self.right_panel, bg="#f8fafc", padx=14, pady=8, highlightbackground="#cbd5e1", highlightthickness=1)  # Bingkai bodi kabin bus
        cabin_shell.pack(pady=(6, 4))  # Pusatkan bingkai kabin

        depan = tk.Frame(cabin_shell, bg="#e2e8f0", padx=12, pady=5)  # Area bagian depan bus (Pintu & Sopir)
        depan.pack(fill="x", pady=(0, 6))  # Memenuhi lebar dalam kabin

        img_pintu = assets.get("icon_pintu.png", max_w=20, max_h=20)  # Memuat ikon pintu masuk penumpang
        pintu_box = tk.Frame(depan, bg="#e2e8f0")  # Wadah ikon dan label PINTU di sisi kiri depan
        pintu_box.pack(side="left", padx=(0, 56))  # Tempatkan di kiri depan
        if img_pintu:  # Jika ikon pintu tersedia
            tk.Label(pintu_box, image=img_pintu, bg="#e2e8f0").pack(side="left", padx=(0, 4))  # Tampilkan ikon pintu
        tk.Label(pintu_box, text="PINTU", font=("Segoe UI", 8, "bold"), bg="#e2e8f0", fg="#1e293b").pack(side="left")  # Label PINTU

        img_sopir = assets.get("icon_sopir.png", max_w=20, max_h=20)  # Memuat ikon kemudi sopir
        sopir_box = tk.Frame(depan, bg="#cbd5e1", padx=8, pady=2)  # Wadah ikon dan label SOPIR di sisi kanan depan
        sopir_box.pack(side="right")  # Tempatkan di kanan depan
        if img_sopir:  # Jika ikon sopir tersedia
            tk.Label(sopir_box, image=img_sopir, bg="#cbd5e1").pack(side="left", padx=(0, 4))  # Tampilkan ikon sopir
        tk.Label(sopir_box, text="SOPIR", font=("Segoe UI", 8, "bold"), bg="#cbd5e1", fg="#1e293b").pack(side="left")  # Label SOPIR

        self.grid_kursi = tk.Frame(cabin_shell, bg="#ffffff", padx=8, pady=6, highlightbackground="#e2e8f0", highlightthickness=1)  # Grid tempat tombol kursi dirender
        self.grid_kursi.pack()  # Tampilkan grid kursi
        self._render_tombol_kursi()  # Gambar seluruh tombol kursi dari Array 2D

        legend_bar = tk.Frame(self.right_panel, bg="#f8fafc", padx=8, pady=4, highlightbackground="#e2e8f0", highlightthickness=1)  # Baris legenda warna kursi
        legend_bar.pack(fill="x", padx=14, pady=(2, 4))  # Tampilkan legenda di bawah kabin

        legend_items = [  # Daftar 4 status legenda kabin
            (assets.get("kursi_tersedia.png", max_w=18, max_h=18), "#16a34a", "Tersedia"),  # Legenda kursi kosong
            (assets.get("kursi_dipilih.png", max_w=18, max_h=18), "#2563eb", "Dipilih"),  # Legenda kursi dipilih user
            (assets.get("kursi_terisi.png", max_w=18, max_h=18), "#dc2626", "Terisi"),  # Legenda kursi sudah terisi
            (assets.get("icon_toilet.png", max_w=18, max_h=18), "#64748b", "Toilet"),  # Legenda posisi toilet
        ]  # Menutup daftar legend_items
        for img_leg, fallback_color, teks_leg in legend_items:  # Perulangan merender 4 item legenda
            cell_leg = tk.Frame(legend_bar, bg="#f8fafc")  # Kotak kecil tiap legenda
            cell_leg.pack(side="left", expand=True)  # Bagi rata secara horizontal
            if img_leg:  # Jika aset ikon legenda tersedia
                tk.Label(cell_leg, image=img_leg, bg="#f8fafc").pack(side="left", padx=(0, 3))  # Tampilkan ikon legenda
            else:  # Cadangan kotak warna jika gambar tidak ada
                tk.Label(cell_leg, text="■", fg=fallback_color, bg="#f8fafc", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 3))  # Tampilkan kotak warna
            tk.Label(cell_leg, text=teks_leg, font=("Segoe UI", 8, "bold"), fg="#334155", bg="#f8fafc").pack(side="left")  # Tampilkan teks status

        btn_undo = tk.Button(  # Tombol Undo berbasis struktur data Stack (LIFO)
            self.right_panel, text="↩ Undo Pilihan Kursi Terakhir (Stack)", font=("Segoe UI", 8, "bold"),  # Teks tombol Undo
            bg="#d97706", fg="white", relief="flat", pady=5, padx=14, cursor="hand2", command=self._undo_kursi,  # Panggil _undo_kursi (pop Stack)
        )  # Menutup pembuatan btn_undo
        btn_undo.pack(pady=(2, 8))  # Tampilkan tombol Undo di bawah legenda
        pasang_efek_hover(btn_undo, "#d97706", "#b45309")  # Pasang efek hover oranye gelap

    def _render_tombol_kursi(self):  # Merender tombol-tombol kursi dari matriks 2D menggunakan nested loop
        assets = self.controller.assets  # Mengambil referensi AssetManager
        for w in self.grid_kursi.winfo_children():  # Hapus tombol kursi lama sebelum render ulang
            w.destroy()  # Hancurkan widget lama

        jadwal = self.controller.selected_jadwal  # Ambil jadwal terpilih
        armada = jadwal.armada  # Ambil objek armada bus
        target = self.controller.search_params["penumpang"]  # Ambil jumlah penumpang yang harus dipilih kursinya
        terpilih_list = [(item[0], item[1]) for item in self.stack_kursi_terpilih.get_all_terbaru()]  # Daftar koordinat kursi di Stack

        img_tersedia = assets.get("kursi_tersedia.png", max_w=36, max_h=32)  # Ikon kursi hijau (tersedia)
        img_dipilih = assets.get("kursi_dipilih.png", max_w=36, max_h=32)  # Ikon kursi biru (sedang dipilih)
        img_terisi = assets.get("kursi_terisi.png", max_w=36, max_h=32)  # Ikon kursi merah (sudah terisi)
        img_toilet = assets.get("icon_toilet.png", max_w=20, max_h=20)  # Ikon toilet dalam kabin

        for r in range(armada.jumlah_baris):  # Perulangan luar: membaca setiap baris kursi (0..jumlah_baris-1)
            tk.Label(  # Penanda nomor baris (1, 2, 3, ...) tepat di lorong tengah kabin (kolom grid ke-2)
                self.grid_kursi, text=str(r + 1), width=2, font=("Segoe UI", 7, "bold"), fg="#94a3b8", bg="#ffffff",  # Nomor baris
            ).grid(row=r, column=2, padx=4)  # Tempatkan di kolom ke-2 sebagai pemisah lorong kiri dan kanan

            for c in range(armada.jumlah_kolom):  # Perulangan dalam: membaca setiap kolom kursi
                grid_col = c if c < 2 else c + 1  # Geser kolom kanan +1 agar kolom ke-2 tetap kosong untuk lorong
                slot = armada.kursi_matrix[r][c]  # Ambil status sel dari Array 2 Dimensi
                label = konversi_label_kursi(r, c)  # Ubah indeks (r, c) menjadi label kursi seperti '1A', '2B'

                if slot == "TOILET":  # Kondisi 1: Sel merupakan area toilet (Super Eksekutif baris 10 kolom B-C)
                    toilet_box = tk.Frame(self.grid_kursi, bg="#64748b", padx=6, pady=4)  # Kotak abu penanda toilet
                    toilet_box.grid(row=r, column=grid_col, padx=3, pady=1)  # Tempatkan di grid kabin
                    if img_toilet:  # Jika ikon toilet tersedia
                        tk.Label(toilet_box, image=img_toilet, bg="#64748b").pack()  # Tampilkan ikon toilet
                    else:  # Cadangan teks TOILET
                        tk.Label(toilet_box, text="TOILET", width=5, font=("Segoe UI", 7, "bold"), bg="#64748b", fg="white").pack()  # Teks TOILET

                elif (r, c) in terpilih_list:  # Kondisi 2: Kursi sedang dipilih oleh pengguna (ada di Stack)
                    tk.Button(  # Tombol kursi biru (dapat diklik kembali untuk membatalkan)
                        self.grid_kursi, text=label, image=img_dipilih, compound="center",  # Label nomor kursi di atas ikon biru
                        width=38 if img_dipilih else 5, height=33 if img_dipilih else 1, font=("Segoe UI", 8, "bold"),  # Ukuran tombol
                        bg="#ffffff" if img_dipilih else "#2563eb", activebackground="#ffffff" if img_dipilih else "#1d4ed8",  # Warna latar
                        fg="#ffffff", activeforeground="#ffffff", bd=0, highlightthickness=0, relief="flat", cursor="hand2",  # Gaya datar
                        command=lambda row=r, col=c: self._toggle_kursi(row, col),  # Toggle pilihan kursi saat diklik
                    ).grid(row=r, column=grid_col, padx=3, pady=1)  # Tempatkan di grid kabin

                elif slot is None:  # Kondisi 3: Kursi masih kosong dan tersedia untuk dipilih
                    tk.Button(  # Tombol kursi hijau (tersedia)
                        self.grid_kursi, text=label, image=img_tersedia, compound="center",  # Label nomor kursi di atas ikon hijau
                        width=38 if img_tersedia else 5, height=33 if img_tersedia else 1, font=("Segoe UI", 8, "bold"),  # Ukuran tombol
                        bg="#ffffff" if img_tersedia else "#16a34a", activebackground="#ffffff" if img_tersedia else "#15803d",  # Warna latar
                        fg="#ffffff", activeforeground="#ffffff", bd=0, highlightthickness=0, relief="flat", cursor="hand2",  # Gaya datar
                        command=lambda row=r, col=c: self._toggle_kursi(row, col),  # Pilih kursi saat diklik
                    ).grid(row=r, column=grid_col, padx=3, pady=1)  # Tempatkan di grid kabin

                else:  # Kondisi 4: Kursi sudah dipesan penumpang lain (terisi)
                    tk.Button(  # Tombol kursi merah nonaktif (disabled)
                        self.grid_kursi, text=label, image=img_terisi, compound="center",  # Label nomor kursi di atas ikon merah
                        width=38 if img_terisi else 5, height=33 if img_terisi else 1, font=("Segoe UI", 8, "bold"),  # Ukuran tombol
                        bg="#ffffff" if img_terisi else "#dc2626", fg="#ffffff", disabledforeground="#ffffff",  # Warna merah nonaktif
                        bd=0, highlightthickness=0, relief="flat", state="disabled",  # Tidak bisa diklik
                    ).grid(row=r, column=grid_col, padx=3, pady=1)  # Tempatkan di grid kabin

        if armada.jumlah_kolom == 4:  # Untuk bus Eksekutif (4 kolom), tampilkan bar toilet di baris paling belakang
            toilet_rear = tk.Frame(self.grid_kursi, bg="#64748b", pady=3)  # Bar abu toilet belakang
            toilet_rear.grid(row=armada.jumlah_baris, column=0, columnspan=5, sticky="ew", pady=(4, 0))  # Membentang selebar kabin
            inner_t = tk.Frame(toilet_rear, bg="#64748b")  # Container tengah untuk ikon & teks toilet
            inner_t.pack()  # Pusatkan isi bar toilet
            if img_toilet:  # Jika ikon toilet tersedia
                tk.Label(inner_t, image=img_toilet, bg="#64748b").pack(side="left", padx=(0, 6))  # Tampilkan ikon toilet
            tk.Label(inner_t, text="TOILET DALAM BUS", font=("Segoe UI", 8, "bold"), bg="#64748b", fg="white").pack(side="left")  # Label toilet

        labels = [item[2] for item in reversed(self.stack_kursi_terpilih.get_all_terbaru())]  # Mengambil daftar label kursi urut sesuai pilihan
        self.lbl_kursi_dipilih.config(text=f"Kursi Dipilih ({len(labels)} / {target}): {', '.join(labels) if labels else '-'}")  # Update banner status

    def _toggle_kursi(self, baris: int, kolom: int):  # Menambah atau membatalkan pilihan kursi pada Stack
        target = self.controller.search_params["penumpang"]  # Ambil batas maksimal kursi sesuai jumlah penumpang
        label = konversi_label_kursi(baris, kolom)  # Ubah koordinat menjadi label kursi
        semua = self.stack_kursi_terpilih.get_all_terbaru()  # Ambil seluruh isi Stack saat ini

        if any(item[0] == baris and item[1] == kolom for item in semua):  # Jika kursi yang diklik sudah ada di Stack (batal pilih)
            sisa = [item for item in reversed(semua) if not (item[0] == baris and item[1] == kolom)]  # Saring keluar kursi tersebut
            self.stack_kursi_terpilih.clear()  # Bersihkan Stack lama
            for it in sisa:  # Masukkan kembali sisa kursi ke dalam Stack
                self.stack_kursi_terpilih.push(it)  # Push kembali ke Stack
            self._render_tombol_kursi()  # Gambar ulang warna kursi
            return  # Selesai membatalkan kursi

        if self.stack_kursi_terpilih.size() >= target:  # Validasi batas jumlah kursi yang boleh dipilih
            messagebox.showwarning("Batas Kursi", f"Anda sudah memilih {target} kursi sesuai jumlah penumpang.")  # Tampilkan peringatan batas
            return  # Abaikan klik jika sudah penuh

        self.stack_kursi_terpilih.push((baris, kolom, label))  # Masukkan pilihan kursi baru ke puncak Stack (LIFO)
        self._render_tombol_kursi()  # Gambar ulang denah kursi dengan warna biru terpilih

    def _undo_kursi(self):  # Membatalkan pilihan kursi yang paling terakhir diklik menggunakan operasi pop() Stack
        if self.stack_kursi_terpilih.is_empty():  # Mengecek apakah belum ada kursi yang dipilih
            messagebox.showinfo("Info", "Belum ada kursi yang dipilih untuk dibatalkan.")  # Tampilkan info
            return  # Keluar dari fungsi
        self.stack_kursi_terpilih.pop()  # Keluarkan elemen teratas Stack (kursi terakhir yang dipilih)
        self._render_tombol_kursi()  # Perbarui tampilan denah kursi

    def _proses_pembayaran(self, total_bayar: int, biaya_bayi: int):  # Memvalidasi data, memproses Queue, mengunci kursi, dan menerbitkan QR
        params = self.controller.search_params  # Ambil parameter pencarian aktif
        jadwal = self.controller.selected_jadwal  # Ambil objek jadwal terpilih

        if self.stack_kursi_terpilih.size() != params["penumpang"]:  # Validasi apakah jumlah kursi terpilih sudah sesuai penumpang
            messagebox.showwarning("Kursi Belum Lengkap", f"Silakan pilih tepat {params['penumpang']} kursi terlebih dahulu.")  # Peringatan
            return  # Hentikan proses bayar

        data_pnp = []  # List penampung data lengkap setiap penumpang
        for idx, (ent_nama, ent_id) in enumerate(self.entry_penumpang, start=1):  # Perulangan membaca input nama & identitas penumpang
            nama = ent_nama.get().strip()  # Ambil nama penumpang
            identitas = ent_id.get().strip() or "-"  # Ambil nomor identitas (default '-' jika kosong)
            if not nama:  # Validasi nama penumpang wajib diisi
                messagebox.showwarning("Data Kosong", f"Nama Penumpang {idx} wajib diisi.")  # Tampilkan peringatan
                return  # Hentikan proses bayar
            data_pnp.append({"nama": nama, "identitas": identitas})  # Simpan data penumpang ke list

        data_bayi = [ent.get().strip() or f"Bayi {i+1}" for i, ent in enumerate(self.entry_bayi)]  # Ambil daftar nama bayi

        self.controller.queue_pembayaran.enqueue({"jadwal": jadwal, "penumpang": data_pnp})  # Masukkan transaksi ke antrean Queue (FIFO)
        self.controller.queue_pembayaran.dequeue()  # Proses dan keluarkan transaksi terdepan dari antrean Queue

        kursi_terpilih = list(reversed(self.stack_kursi_terpilih.get_all_terbaru()))  # Ambil urutan kursi dari awal hingga akhir
        daftar_label_kursi = []  # List penampung label kursi final (misal ['1A', '1B'])
        for idx, (r, c, lbl) in enumerate(kursi_terpilih):  # Perulangan mengunci setiap kursi pada matriks 2D armada
            jadwal.armada.pesan_kursi(r, c, data_pnp[idx]["nama"])  # Ubah sel kursi_matrix menjadi nama penumpang (terisi permanen)
            daftar_label_kursi.append(lbl)  # Simpan label kursi ke list tiket

        kode_booking = generate_kode_booking(jadwal.kode_jadwal)  # Bangkitkan kode booking unik
        username = self.controller.current_user.username if self.controller.current_user else "tamu"  # Ambil username pemesan atau 'tamu'

        tiket_baru = TiketBus(  # Membuat objek TiketBus baru yang sudah lunas
            kode_booking=kode_booking, pemesan_username=username, jadwal=jadwal, tanggal_berangkat=params["tanggal"],  # Identitas tiket
            daftar_penumpang=data_pnp, daftar_bayi=data_bayi, daftar_kursi=daftar_label_kursi,  # Data penumpang & kursi
            biaya_bayi_total=biaya_bayi, total_bayar=total_bayar, metode_bayar=self.var_metode.get(),  # Rincian pembayaran
            waktu_transaksi=datetime.now().strftime("%d-%m-%Y %H:%M"),  # Waktu transaksi saat ini
        )  # Menutup pembuatan TiketBus

        self.controller.stack_tiket_saya.push(tiket_baru)  # Simpan tiket baru ke puncak Stack riwayat tiket (LIFO)
        self.controller.active_ticket = tiket_baru  # Tandai sebagai tiket aktif untuk ditampilkan di halaman QR
        messagebox.showinfo("Pembayaran Berhasil", "Pembayaran dikonfirmasi! Kode QR e-ticket Anda telah terbit.")  # Pesan konfirmasi
        self.controller.tampilkan_halaman("ticket_qr")  # Pindah ke halaman E-Ticket & Kode QR


class TicketQRPage(tk.Frame):  # Halaman Tampilan E-Ticket Lunas & Kode QR Penukaran
    def __init__(self, parent, controller):  # Konstruktor TicketQRPage
        super().__init__(parent, bg="#eef2f6")  # Memanggil konstruktor Frame
        self.controller = controller  # Menyimpan referensi controller utama

        header = tk.Frame(self, bg="#0f172a", padx=20, pady=12)  # Header halaman E-Ticket QR
        header.pack(side="top", fill="x")  # Menempel di atas layar
        tk.Label(header, text="E-Ticket & Kode QR Penukaran Tiket Fisik — PO ADHIRAJASA", font=("Segoe UI", 13, "bold"), fg="white", bg="#0f172a").pack(side="left")  # Judul

        tk.Frame(self, bg="#f59e0b", height=2).pack(side="top", fill="x")  # Garis aksen emas pemisah header

        self.navbar = BottomNavBar(self, controller)  # Bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempel di bawah layar

        self.content = tk.Frame(self, bg="#eef2f6")  # Area tengah penampung kartu boarding pass
        self.content.pack(fill="both", expand=True)  # Memenuhi sisa ruang layar

    def on_show(self):  # Hook yang dipanggil setiap halaman E-Ticket QR dibuka
        self.navbar.perbarui_status_akun(active_tab="my_tickets")  # Sorot tab Tiket Saya di navbar
        for w in self.content.winfo_children():  # Bersihkan tampilan tiket lama
            w.destroy()  # Hancurkan widget lama

        tiket = self.controller.active_ticket  # Ambil objek TiketBus aktif dari controller
        if not tiket:  # Pengaman jika belum ada tiket aktif
            return  # Keluar dari fungsi

        card = RoundedCard(  # Kartu putih membulat beraksen hijau (lunas) di tengah layar
            self.content, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna dasar kartu
            shadow_color="#dbe3ed", accent_color="#16a34a", radius=16, padx=28, pady=18, width=740,  # Dimensi kartu e-ticket
        )  # Menutup pembuatan card
        card.place(relx=0.5, rely=0.5, anchor="center")  # Memusatkan kartu boarding pass di tengah layar

        img_lunas = self.controller.assets.get("badge_lunas.png", max_w=160, max_h=34)  # Memuat stempel lunas hijau
        if img_lunas:  # Jika gambar stempel lunas tersedia
            tk.Label(card.inner, image=img_lunas, bg="#ffffff").pack(pady=(0, 4))  # Tampilkan gambar lencana LUNAS
        else:  # Teks cadangan lunas
            tk.Label(card.inner, text="PEMBAYARAN LUNAS - E-TICKET AKTIF", font=("Segoe UI", 11, "bold"), fg="#16a34a", bg="#ffffff").pack()  # Teks lunas

        tk.Label(card.inner, text=f"Kode Booking: {tiket.kode_booking}", font=("Consolas", 13, "bold"), fg="#0f172a", bg="#ffffff").pack(pady=(2, 10))  # Kode booking

        mid = tk.Frame(card.inner, bg="#ffffff")  # Container tengah berkolom dua (Kiri: Kode QR, Kanan: Detail Tiket)
        mid.pack()  # Tampilkan container tengah

        qr_box = tk.Frame(mid, bg="#f8fafc", padx=12, pady=10, highlightbackground="#cbd5e1", highlightthickness=1)  # Kotak pembungkus Kode QR
        qr_box.pack(side="left", padx=(0, 20))  # Tempatkan di sisi kiri

        QRCodeCanvas(qr_box, tiket.kode_booking, ukuran=160).pack()  # Menggambar matriks Kode QR unik dari kode booking
        tk.Label(qr_box, text="SCAN DI LOKET AGEN", font=("Segoe UI", 8, "bold"), bg="#f8fafc", fg="#334155").pack(pady=(6, 0))  # Label petunjuk scan

        info_box = tk.Frame(mid, bg="#ffffff")  # Container sisi kanan untuk rincian perjalanan
        info_box.pack(side="left", fill="y")  # Tempatkan di sebelah kanan Kode QR

        nama_pnp_str = ", ".join(p["nama"] for p in tiket.daftar_penumpang)  # Menggabungkan seluruh nama penumpang dipisah koma
        rincian = (  # Menyusun teks lengkap rincian tiket
            f"Armada PO    : {tiket.jadwal.nama_po} ({tiket.jadwal.armada.nama_kelas})\n"  # Nama PO & kelas
            f"Keberangkatan: {tiket.jadwal.asal}\n"  # Terminal asal
            f"Tujuan Akhir : {tiket.jadwal.tujuan}\n"  # Terminal tujuan
            f"Jadwal       : {tiket.tanggal_berangkat} | Pukul {tiket.jadwal.jam_berangkat}\n"  # Tanggal & jam berangkat
            f"Penumpang    : {nama_pnp_str}\n"  # Daftar nama penumpang
            f"Jumlah Bayi  : {len(tiket.daftar_bayi)} Bayi (Gratis)\n"  # Jumlah bayi
            f"Nomor Kursi  : {', '.join(tiket.daftar_kursi)}\n"  # Daftar nomor kursi terpilih
            f"Metode Bayar : {tiket.metode_bayar}\n"  # Metode pembayaran
            f"Total Bayar  : {format_rupiah(tiket.total_bayar)}"  # Total nominal pembayaran
        )  # Menutup string rincian
        tk.Label(info_box, text=rincian, font=("Consolas", 9), bg="#ffffff", fg="#1e293b", justify="left").pack(anchor="w")  # Tampilkan rincian

        notice = tk.Frame(card.inner, bg="#fef3c7", padx=14, pady=8, highlightbackground="#fde68a", highlightthickness=1)  # Kotak kuning info penukaran loket
        notice.pack(fill="x", pady=(12, 10))  # Memenuhi lebar kartu
        tk.Label(  # Instruksi penukaran Kode QR di loket agen keberangkatan
            notice,  # Wadah kotak kuning
            text=f"INFO PENUKARAN: Tunjukkan Kode QR ini kepada petugas loket agen di {tiket.jadwal.asal}\nuntuk ditukar dengan tiket fisik maksimal 30 menit sebelum jam keberangkatan.",  # Teks instruksi
            font=("Segoe UI", 9, "bold"), bg="#fef3c7", fg="#92400e",  # Gaya teks cokelat keemasan
        ).pack()  # Tampilkan instruksi

        btn_list = tk.Button(  # Tombol menuju daftar riwayat Tiket Saya
            card.inner, text="Lihat Semua di Tiket Saya", font=("Segoe UI", 9, "bold"), bg="#2563eb", fg="white",  # Tampilan tombol biru
            relief="flat", padx=20, pady=8, cursor="hand2", command=lambda: self.controller.tampilkan_halaman("my_tickets"),  # Pindah ke Tiket Saya
        )  # Menutup pembuatan btn_list
        btn_list.pack()  # Tampilkan tombol
        pasang_efek_hover(btn_list, "#2563eb", "#1d4ed8")  # Pasang efek hover


class MyTicketsPage(tk.Frame):  # Halaman Tiket Saya: Menampilkan riwayat tiket terbeli dari Stack (terbaru di atas)
    def __init__(self, parent, controller):  # Konstruktor MyTicketsPage
        super().__init__(parent, bg="#eef2f6")  # Memanggil konstruktor Frame
        self.controller = controller  # Menyimpan referensi controller utama

        header = tk.Frame(self, bg="#0f172a", padx=20, pady=12)  # Header halaman Tiket Saya
        header.pack(side="top", fill="x")  # Menempel di atas layar
        tk.Label(header, text="Tiket Saya (Riwayat Pemesanan)", font=("Segoe UI", 13, "bold"), fg="white", bg="#0f172a").pack(side="left")  # Judul

        tk.Frame(self, bg="#f59e0b", height=2).pack(side="top", fill="x")  # Garis aksen emas pemisah header

        self.navbar = BottomNavBar(self, controller)  # Bilah navigasi bawah
        self.navbar.pack(side="bottom", fill="x")  # Menempel di bawah layar

        self.main_area = tk.Frame(self, bg="#eef2f6")  # Area tengah daftar tiket
        self.main_area.pack(fill="both", expand=True)  # Memenuhi sisa ruang layar

    def on_show(self):  # Hook yang dipanggil setiap tab Tiket Saya dibuka
        self.navbar.perbarui_status_akun(active_tab="my_tickets")  # Sorot tombol Tiket Saya di navbar
        for w in self.main_area.winfo_children():  # Hapus widget tampilan sebelumnya
            w.destroy()  # Hancurkan widget lama

        semua_tiket = self.controller.stack_tiket_saya.get_all_terbaru()  # Mengambil seluruh tiket dari puncak Stack (LIFO) ke dasar
        if not semua_tiket:  # Jika belum ada tiket yang pernah dibeli
            box = RoundedCard(  # Kartu keadaan kosong (empty state) di tengah layar
                self.main_area, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna kartu putih
                shadow_color="#dbe3ed", radius=16, padx=34, pady=24, width=380,  # Dimensi kartu kosong
            )  # Menutup pembuatan box
            box.place(relx=0.5, rely=0.5, anchor="center")  # Memusatkan kartu di tengah layar

            img_empty = self.controller.assets.get("empty_ticket.png", max_w=105, max_h=105)  # Memuat ilustrasi tiket kosong
            if img_empty:  # Jika gambar ilustrasi tersedia
                tk.Label(box.inner, image=img_empty, bg="#ffffff").pack(pady=(0, 8))  # Tampilkan ilustrasi

            tk.Label(box.inner, text="Belum ada tiket yang dipesan.", font=("Segoe UI", 11, "bold"), bg="#ffffff", fg="#475569").pack(pady=(0, 12))  # Teks kosong
            btn_pesan = tk.Button(  # Tombol pintasan menuju halaman pemesanan
                box.inner, text="Pesan Tiket Sekarang", font=("Segoe UI", 9, "bold"), bg="#2563eb", fg="white",  # Gaya tombol biru
                relief="flat", padx=20, pady=8, cursor="hand2", command=lambda: self.controller.tampilkan_halaman("booking"),  # Pindah ke Beranda
            )  # Menutup pembuatan btn_pesan
            btn_pesan.pack()  # Tampilkan tombol
            pasang_efek_hover(btn_pesan, "#2563eb", "#1d4ed8")  # Pasang efek hover
            return  # Keluar dari fungsi karena daftar kosong

        canvas_t = tk.Canvas(self.main_area, bg="#eef2f6", highlightthickness=0)  # Canvas scrollable jika tiket yang dibeli banyak
        sb_t = ttk.Scrollbar(self.main_area, orient="vertical", command=canvas_t.yview)  # Scrollbar vertikal
        list_frame = tk.Frame(canvas_t, bg="#eef2f6", padx=28, pady=14)  # Frame penampung kartu-kartu riwayat tiket

        win_id = canvas_t.create_window((0, 0), window=list_frame, anchor="nw")  # Masukkan list_frame ke dalam Canvas
        list_frame.bind("<Configure>", lambda e: canvas_t.configure(scrollregion=canvas_t.bbox("all")))  # Perbarui batas scroll
        canvas_t.bind("<Configure>", lambda e: canvas_t.itemconfigure(win_id, width=e.width))  # Sesuaikan lebar isi Canvas
        canvas_t.configure(yscrollcommand=sb_t.set)  # Hubungkan Canvas dengan Scrollbar

        canvas_t.pack(side="left", fill="both", expand=True)  # Tampilkan Canvas
        sb_t.pack(side="right", fill="y")  # Tampilkan Scrollbar
        aktifkan_scroll_mouse(canvas_t)  # Aktifkan scroll roda mouse

        for tiket in semua_tiket:  # Perulangan merender kartu untuk setiap tiket terbeli (urut dari terbaru)
            card = RoundedCard(  # Kartu putih membulat beraksen biru laut untuk setiap tiket
                list_frame, bg_outer="#eef2f6", bg_card="#ffffff", border_color="#e2e8f0",  # Warna dasar kartu
                shadow_color="#dbe3ed", accent_color="#0284c7", radius=14, padx=22, pady=12,  # Dimensi & aksen kartu
            )  # Menutup pembuatan card
            card.pack(fill="x", pady=6)  # Menampilkan kartu tiket

            kiri = tk.Frame(card.inner, bg="#ffffff")  # Kolom kiri kartu: kode booking, rute, tanggal, dan nomor kursi
            kiri.pack(side="left", fill="both", expand=True)  # Memenuhi sisi kiri kartu

            tk.Label(  # Baris atas kartu: kode booking dan rute perjalanan
                kiri, text=f"[{tiket.kode_booking}]   {tiket.jadwal.asal}  ➔  {tiket.jadwal.tujuan}",  # Teks kode & rute
                font=("Segoe UI", 10, "bold"), bg="#ffffff", fg="#0f172a",  # Gaya teks tebal
            ).pack(anchor="w")  # Rata kiri

            tk.Label(  # Baris bawah kartu: nama PO, kelas, tanggal berangkat, dan nomor kursi
                kiri,  # Induk label
                text=f"{tiket.jadwal.nama_po} ({tiket.jadwal.armada.nama_kelas})  |  Tanggal: {tiket.tanggal_berangkat} ({tiket.jadwal.jam_berangkat})  |  Kursi: {', '.join(tiket.daftar_kursi)}",  # Info detail
                font=("Segoe UI", 9), bg="#ffffff", fg="#475569",  # Gaya teks abu-abu
            ).pack(anchor="w", pady=(3, 0))  # Rata kiri

            btn_qr = tk.Button(  # Tombol membuka kembali halaman Kode QR tiket tersebut
                card.inner, text="Tampilkan Kode QR", font=("Segoe UI", 9, "bold"), bg="#0284c7", fg="white",  # Tampilan tombol biru laut
                relief="flat", padx=16, pady=7, cursor="hand2", command=lambda t=tiket: self._buka_qr(t),  # Buka halaman QR tiket terpilih
            )  # Menutup pembuatan btn_qr
            btn_qr.pack(side="right")  # Rata kanan kartu
            pasang_efek_hover(btn_qr, "#0284c7", "#0369a1")  # Pasang efek hover

    def _buka_qr(self, tiket: TiketBus):  # Membuka halaman e-ticket QR untuk tiket yang dipilih dari riwayat
        self.controller.active_ticket = tiket  # Tetapkan tiket tersebut sebagai active_ticket
        self.controller.tampilkan_halaman("ticket_qr")  # Pindah ke halaman TicketQRPage