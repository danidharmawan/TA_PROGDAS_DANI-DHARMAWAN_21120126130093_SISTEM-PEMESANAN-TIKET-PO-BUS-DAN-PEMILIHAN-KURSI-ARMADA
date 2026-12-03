"""
FILE: data_rute.py — Data Master Terminal, Aturan Wilayah, Tarif, & Fungsi Helper
"""

import random  # Mengimpor modul random untuk simulasi kursi terisi dan kode booking
import string  # Mengimpor konstanta huruf kapital dan angka
from models import BusEksekutif, BusSuperEksekutif, JadwalBus  # Mengimpor class model bus dan jadwal

BIAYA_TAMBAHAN_BAYI = 0  # Konstanta biaya tambahan penumpang bayi (Rp0 / gratis)

DATA_TERMINAL = [  # Daftar dictionary wilayah dan nama terminal resmi PO ADHIRAJASA
    {"wilayah": "Jabodetabek", "label": "Tangerang - Terminal Poris Plawad"},  # Terminal di wilayah Tangerang
    {"wilayah": "Jabodetabek", "label": "Jakarta Barat - Terminal Kalideres"},  # Terminal di wilayah Jakarta Barat
    {"wilayah": "Jabodetabek", "label": "Jakarta Timur - Terminal Pulo Gebang"},  # Terminal di wilayah Jakarta Timur
    {"wilayah": "Jabodetabek", "label": "Bekasi - Terminal Bekasi Timur"},  # Terminal di wilayah Bekasi
    {"wilayah": "Jabodetabek", "label": "Bogor - Terminal Baranangsiang"},  # Terminal di wilayah Bogor
    {"wilayah": "Jabodetabek", "label": "Depok - Terminal Jatijajar"},  # Terminal di wilayah Depok
    {"wilayah": "Semarang", "label": "Semarang - Banyumanik"},  # Agen/terminal di wilayah Semarang
    {"wilayah": "Bali", "label": "Bali - Denpasar"},  # Terminal di wilayah Bali
]  # Menutup daftar DATA_TERMINAL


def get_semua_label_terminal() -> list[str]:  # Fungsi mengambil seluruh nama terminal untuk dropdown
    return [item["label"] for item in DATA_TERMINAL]  # Mengembalikan list berisi string label terminal


def get_wilayah_terminal(label_terminal: str) -> str:  # Fungsi mencari nama wilayah dari label terminal
    for item in DATA_TERMINAL:  # Perulangan memeriksa setiap dictionary terminal
        if item["label"] == label_terminal:  # Mengecek kecocokan label terminal
            return item["wilayah"]  # Mengembalikan nama wilayahnya (Jabodetabek/Semarang/Bali)
    return ""  # Mengembalikan string kosong jika tidak ditemukan


def get_daftar_terminal_valid(terminal_terpilih: str) -> list[str]:  # Fungsi memfilter terminal lawan agar beda wilayah
    wilayah_terpilih = get_wilayah_terminal(terminal_terpilih)  # Mengambil wilayah dari terminal yang sedang dipilih
    return [  # Mengembalikan daftar terminal yang wilayahnya berbeda
        item["label"]  # Mengambil string label terminal
        for item in DATA_TERMINAL  # Iterasi seluruh terminal
        if item["wilayah"] != wilayah_terpilih  # Pengkondisian memblokir terminal di wilayah yang sama
    ]  # Menutup list comprehension


def hitung_tarif_dasar(asal: str, tujuan: str) -> int:  # Fungsi menentukan tarif dasar berdasarkan pasangan wilayah
    wilayah_pair = {get_wilayah_terminal(asal), get_wilayah_terminal(tujuan)}  # Membuat set pasangan wilayah asal & tujuan
    if wilayah_pair == {"Jabodetabek", "Semarang"}:  # Mengecek apakah rute antara Jabodetabek dan Semarang
        return 240000  # Tarif dasar rute Jabodetabek <-> Semarang
    elif wilayah_pair == {"Semarang", "Bali"}:  # Mengecek apakah rute antara Semarang dan Bali
        return 360000  # Tarif dasar rute Semarang <-> Bali
    elif wilayah_pair == {"Jabodetabek", "Bali"}:  # Mengecek apakah rute jarak jauh Jabodetabek dan Bali
        return 520000  # Tarif dasar rute Jabodetabek <-> Bali
    return 250000  # Tarif cadangan default


def _isi_kursi_awal_simulasi(armada, seed_key: str):  # Fungsi internal mengisi sebagian kursi sebagai simulasi penumpang lain
    rng = random.Random(seed_key)  # Membuat generator acak deterministik berdasarkan kunci rute
    kandidat = []  # List penampung koordinat kursi kosong yang bisa diisi
    for r in range(armada.jumlah_baris):  # Perulangan baris kabin bus
        for c in range(armada.jumlah_kolom):  # Perulangan kolom kabin bus
            if armada.kursi_matrix[r][c] is None:  # Memastikan slot bukan toilet
                kandidat.append((r, c))  # Menambahkan koordinat (baris, kolom) ke list kandidat

    jumlah_terisi = rng.randint(4, 8)  # Menentukan secara acak antara 4 sampai 8 kursi terisi awal
    for r, c in rng.sample(kandidat, min(jumlah_terisi, len(kandidat))):  # Memilih sampel acak koordinat kursi
        armada.pesan_kursi(r, c, "Penumpang Terdaftar")  # Mengisi kursi terpilih dengan status terisi


def buat_daftar_jadwal(asal: str, tujuan: str) -> list[JadwalBus]:  # Fungsi pembangkit daftar jadwal bus untuk rute terpilih
    tarif_dasar = hitung_tarif_dasar(asal, tujuan)  # Menghitung tarif dasar rute asal ke tujuan
    wilayah_pair = {get_wilayah_terminal(asal), get_wilayah_terminal(tujuan)}  # Mengambil pasangan wilayah rute

    if wilayah_pair == {"Jabodetabek", "Semarang"}:  # Template jadwal khusus koridor Jabodetabek <-> Semarang
        template_jam = [  # List tuple (kode, jam_berangkat, jam_tiba, tipe_kelas)
            ("ADH-101", "07:30", "14:30", "eksekutif"),  # Jadwal pagi Eksekutif
            ("ADH-102", "13:15", "20:15", "super"),  # Jadwal siang Super Eksekutif
            ("ADH-103", "19:00", "02:00 (+1)", "eksekutif"),  # Jadwal malam Eksekutif
            ("ADH-104", "20:30", "03:30 (+1)", "super"),  # Jadwal malam Super Eksekutif
        ]  # Menutup template_jam Jabodetabek-Semarang
    elif wilayah_pair == {"Semarang", "Bali"}:  # Template jadwal khusus koridor Semarang <-> Bali
        template_jam = [  # List tuple jadwal Semarang <-> Bali
            ("ADH-201", "09:00", "22:30", "eksekutif"),  # Jadwal pagi Eksekutif
            ("ADH-202", "14:00", "03:30 (+1)", "super"),  # Jadwal siang Super Eksekutif
            ("ADH-203", "17:30", "07:00 (+1)", "super"),  # Jadwal sore Super Eksekutif
        ]  # Menutup template_jam Semarang-Bali
    else:  # Template jadwal khusus koridor jarak jauh Jabodetabek <-> Bali
        template_jam = [  # List tuple jadwal Jabodetabek <-> Bali
            ("ADH-301", "08:00", "05:30 (+1)", "eksekutif"),  # Jadwal pagi Eksekutif
            ("ADH-302", "12:30", "10:00 (+1)", "super"),  # Jadwal siang Super Eksekutif
            ("ADH-303", "16:00", "13:30 (+1)", "super"),  # Jadwal sore Super Eksekutif
        ]  # Menutup template_jam Jabodetabek-Bali

    daftar_jadwal = []  # List kosong untuk menampung objek JadwalBus
    for kode, jam_b, jam_t, tipe in template_jam:  # Perulangan membuat objek JadwalBus dari setiap template
        armada = BusSuperEksekutif() if tipe == "super" else BusEksekutif()  # Instansiasi Child Class armada sesuai tipe
        _isi_kursi_awal_simulasi(armada, f"{asal}-{tujuan}-{kode}")  # Mengisi kursi terisi awal secara konsisten
        daftar_jadwal.append(  # Menambahkan objek JadwalBus baru ke dalam list
            JadwalBus(  # Membuat instance JadwalBus
                kode_jadwal=kode,  # Mengisi kode jadwal
                nama_po="PO ADHIRAJASA",  # Mengisi nama PO
                asal=asal,  # Mengisi terminal asal
                tujuan=tujuan,  # Mengisi terminal tujuan
                jam_berangkat=jam_b,  # Mengisi jam keberangkatan
                jam_tiba=jam_t,  # Mengisi jam tiba
                armada=armada,  # Menyematkan objek armada
                harga_dasar=tarif_dasar,  # Menyematkan tarif dasar
            )  # Menutup pembuatan JadwalBus
        )  # Menutup append
    return daftar_jadwal  # Mengembalikan seluruh daftar jadwal yang terbentuk


def konversi_label_kursi(baris: int, kolom: int) -> str:  # Fungsi mengubah indeks matriks (0,0) menjadi nomor kursi ('1A')
    huruf_kolom = chr(65 + kolom)  # Mengonversi indeks kolom 0..3 menjadi kode ASCII 'A'..'D'
    return f"{baris + 1}{huruf_kolom}"  # Menggabungkan nomor baris (mulai 1) dengan huruf kolom


def generate_kode_booking(kode_jadwal: str) -> str:  # Fungsi pembangkit kode booking acak unik
    acak = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))  # Mengambil 5 karakter acak huruf besar/angka
    return f"ADH-{kode_jadwal.split('-')[-1]}-{acak}"  # Menggabungkan prefix ADH, nomor jadwal, dan kode acak


def format_rupiah(nominal: int) -> str:  # Fungsi memformat bilangan bulat ke format mata uang Rupiah
    return f"Rp{nominal:,}".replace(",", ".")  # Menambahkan pemisah ribuan titik dan awalan 'Rp'