"""
FILE: models.py — Model Data & Implementasi OOP (Encapsulation, Inheritance, Polymorphism)
"""


class UserAkun:  # Mendefinisikan class untuk menyimpan data akun pengguna
    def __init__(self, username: str, nama_lengkap: str, email: str, no_hp: str, password: str):  # Konstruktor objek UserAkun
        self.username = username  # Menyimpan username unik akun
        self.nama_lengkap = nama_lengkap  # Menyimpan nama lengkap penumpang
        self.email = email  # Menyimpan alamat email penumpang
        self.no_hp = no_hp  # Menyimpan nomor telepon/WhatsApp penumpang
        self.password = password  # Menyimpan kata sandi akun


class ArmadaBus:  # Mendefinisikan Parent Class untuk seluruh tipe armada bus
    def __init__(self, nama_kelas: str, jumlah_baris: int, jumlah_kolom: int, tambahan_kelas: int):  # Konstruktor Parent Class ArmadaBus
        self.nama_kelas = nama_kelas  # Menyimpan nama kelas bus (Eksekutif / Super Eksekutif)
        self.jumlah_baris = jumlah_baris  # Menyimpan jumlah baris kursi dalam kabin
        self.jumlah_kolom = jumlah_kolom  # Menyimpan jumlah kolom kursi per baris
        self._tambahan_kelas = tambahan_kelas  # Atribut protected (Encapsulation) untuk selisih tarif kelas

        self.kursi_matrix: list[list[str | None]] = [  # Inisialisasi Array 2 Dimensi pemetaan kursi kabin
            [None for _ in range(jumlah_kolom)] for _ in range(jumlah_baris)  # Mengisi setiap sel awal dengan None (kursi kosong)
        ]  # Menutup list comprehension matriks kursi

    def hitung_harga_kursi(self, harga_dasar: int) -> int:  # Method dasar perhitungan harga per kursi
        return harga_dasar + self._tambahan_kelas  # Mengembalikan harga dasar ditambah biaya tambahan kelas

    def get_fasilitas_detail(self) -> list[tuple[str, str]]:  # Method dasar daftar ikon dan label fasilitas armada
        return [  # Mengembalikan daftar tuple (nama_file_ikon, keterangan)
            ("icon_air.png", "Air Minum"),  # Fasilitas air minum kemasan
            ("icon_makan.png", "Makan Berat 1x"),  # Fasilitas servis makan 1 kali
            ("icon_bantal.png", "Bantal & Selimut"),  # Fasilitas bantal dan selimut
            ("icon_toilet.png", "Toilet Dalam Bus"),  # Fasilitas toilet di dalam kabin
        ]  # Menutup daftar fasilitas standar

    def get_kapasitas_total(self) -> int:  # Method untuk menghitung total kursi penumpang yang valid
        total = 0  # Variabel penghitung kapasitas kursi
        for baris in self.kursi_matrix:  # Perulangan luar membaca setiap baris matriks kursi
            for slot in baris:  # Perulangan dalam membaca setiap kolom pada baris tersebut
                if slot != "TOILET":  # Memastikan slot bukan area toilet
                    total += 1  # Menambah hitungan kapasitas kursi sebanyak 1
        return total  # Mengembalikan total kapasitas kursi armada

    def hitung_kursi_tersedia(self) -> int:  # Method untuk menghitung jumlah kursi yang masih kosong
        tersedia = 0  # Variabel penghitung kursi kosong
        for baris in self.kursi_matrix:  # Perulangan membaca tiap baris pada matriks
            for slot in baris:  # Perulangan membaca tiap sel kursi pada baris
                if slot is None:  # Mengecek apakah kursi bernilai None (belum dipesan)
                    tersedia += 1  # Menambah hitungan kursi tersedia sebanyak 1
        return tersedia  # Mengembalikan jumlah sisa kursi tersedia

    def pesan_kursi(self, baris: int, kolom: int, nama_penumpang: str) -> bool:  # Method untuk mengunci kursi atas nama penumpang
        if 0 <= baris < self.jumlah_baris and 0 <= kolom < self.jumlah_kolom:  # Memvalidasi koordinat baris dan kolom berada dalam batas matriks
            if self.kursi_matrix[baris][kolom] is None:  # Mengecek apakah kursi target masih kosong
                self.kursi_matrix[baris][kolom] = nama_penumpang  # Mengisi sel matriks dengan nama penumpang pemesan
                return True  # Mengembalikan True tanda pemesanan kursi berhasil
        return False  # Mengembalikan False jika koordinat tidak valid atau sudah terisi


class BusEksekutif(ArmadaBus):  # Child Class BusEksekutif mewarisi ArmadaBus (Inheritance)
    def __init__(self):  # Konstruktor khusus kelas Eksekutif
        super().__init__(  # Memanggil konstruktor Parent Class ArmadaBus
            nama_kelas="Eksekutif (2-2)",  # Menetapkan nama kelas Eksekutif konfigurasi 2-2
            jumlah_baris=9,  # Menetapkan 9 baris kursi
            jumlah_kolom=4,  # Menetapkan 4 kolom kursi (total 36 kursi)
            tambahan_kelas=0,  # Tanpa biaya tambahan di atas tarif dasar
        )  # Menutup pemanggilan super().__init__

    def hitung_harga_kursi(self, harga_dasar: int) -> int:  # Override method hitung harga (Polymorphism)
        return harga_dasar + self._tambahan_kelas  # Mengembalikan harga sesuai tarif dasar

    def get_fasilitas_detail(self) -> list[tuple[str, str]]:  # Override method daftar fasilitas (Polymorphism)
        return [  # Mengembalikan daftar fasilitas kelas Eksekutif
            ("icon_air.png", "Air Minum"),  # Ikon dan teks Air Minum
            ("icon_makan.png", "Makan Berat 1x"),  # Ikon dan teks Makan Berat 1x
            ("icon_bantal.png", "Bantal & Selimut"),  # Ikon dan teks Bantal & Selimut
            ("icon_toilet.png", "Toilet Dalam Bus"),  # Ikon dan teks Toilet Dalam Bus
        ]  # Menutup daftar fasilitas


class BusSuperEksekutif(ArmadaBus):  # Child Class BusSuperEksekutif mewarisi ArmadaBus (Inheritance)
    def __init__(self):  # Konstruktor khusus kelas Super Eksekutif
        super().__init__(  # Memanggil konstruktor Parent Class ArmadaBus
            nama_kelas="Super Eksekutif (2-1)",  # Menetapkan nama kelas Super Eksekutif konfigurasi 2-1
            jumlah_baris=10,  # Menetapkan 10 baris kursi
            jumlah_kolom=3,  # Menetapkan 3 kolom kursi
            tambahan_kelas=90000,  # Menetapkan selisih tarif +Rp90.000
        )  # Menutup pemanggilan super().__init__
        self.kursi_matrix[9][1] = "TOILET"  # Menandai baris ke-10 kolom B sebagai area toilet
        self.kursi_matrix[9][2] = "TOILET"  # Menandai baris ke-10 kolom C sebagai area toilet (sisa 28 kursi)

    def hitung_harga_kursi(self, harga_dasar: int) -> int:  # Override method hitung harga (Polymorphism)
        return harga_dasar + self._tambahan_kelas  # Mengembalikan harga dasar ditambah Rp90.000

    def get_fasilitas_detail(self) -> list[tuple[str, str]]:  # Override method daftar fasilitas (Polymorphism)
        return [  # Mengembalikan daftar fasilitas lengkap kelas Super Eksekutif
            ("icon_air.png", "Air Minum"),  # Ikon dan teks Air Minum
            ("icon_makan.png", "Makan Berat 1x"),  # Ikon dan teks Makan Berat 1x
            ("icon_snack.png", "Ekstra Snack"),  # Fasilitas tambahan khusus Super Eksekutif
            ("icon_bantal.png", "Bantal & Selimut"),  # Ikon dan teks Bantal & Selimut
            ("icon_toilet.png", "Toilet Dalam Bus"),  # Ikon dan teks Toilet Dalam Bus
        ]  # Menutup daftar fasilitas


class JadwalBus:  # Mendefinisikan model data satu jadwal keberangkatan bus
    def __init__(  # Konstruktor objek JadwalBus
        self,  # Referensi instance objek
        kode_jadwal: str,  # Kode unik perjalanan (misal ADH-101)
        nama_po: str,  # Nama perusahaan otobus (PO ADHIRAJASA)
        asal: str,  # Nama terminal keberangkatan
        tujuan: str,  # Nama terminal tujuan
        jam_berangkat: str,  # Waktu keberangkatan bus
        jam_tiba: str,  # Estimasi waktu tiba bus
        armada: ArmadaBus,  # Objek armada (BusEksekutif atau BusSuperEksekutif)
        harga_dasar: int,  # Tarif dasar rute sebelum tambahan kelas
    ):  # Menutup parameter konstruktor
        self.kode_jadwal = kode_jadwal  # Menyimpan kode jadwal
        self.nama_po = nama_po  # Menyimpan nama PO
        self.asal = asal  # Menyimpan terminal asal
        self.tujuan = tujuan  # Menyimpan terminal tujuan
        self.jam_berangkat = jam_berangkat  # Menyimpan jam berangkat
        self.jam_tiba = jam_tiba  # Menyimpan jam tiba
        self.armada = armada  # Menyimpan objek armada bus
        self.harga_per_kursi = armada.hitung_harga_kursi(harga_dasar)  # Menghitung harga final kursi via Polymorphism


class TiketBus:  # Mendefinisikan model data e-ticket hasil transaksi lunas
    def __init__(  # Konstruktor objek TiketBus
        self,  # Referensi instance objek
        kode_booking: str,  # Kode booking unik tiket
        pemesan_username: str,  # Username akun yang memesan tiket
        jadwal: JadwalBus,  # Objek JadwalBus yang dipilih
        tanggal_berangkat: str,  # Tanggal keberangkatan format DD-MM-YYYY
        daftar_penumpang: list[dict],  # List berisi dictionary nama dan identitas penumpang
        daftar_bayi: list[str],  # List nama/label bayi yang ikut
        daftar_kursi: list[str],  # List label kursi terpilih (misal ['1A', '1B'])
        biaya_bayi_total: int,  # Total biaya tambahan bayi (Rp0)
        total_bayar: int,  # Total nominal transaksi
        metode_bayar: str,  # Metode pembayaran yang dipilih
        waktu_transaksi: str,  # Stempel waktu saat transaksi berhasil
    ):  # Menutup parameter konstruktor
        self.kode_booking = kode_booking  # Menyimpan kode booking
        self.pemesan_username = pemesan_username  # Menyimpan username pemesan
        self.jadwal = jadwal  # Menyimpan referensi jadwal bus
        self.tanggal_berangkat = tanggal_berangkat  # Menyimpan tanggal berangkat
        self.daftar_penumpang = daftar_penumpang  # Menyimpan daftar penumpang
        self.daftar_bayi = daftar_bayi  # Menyimpan daftar bayi
        self.daftar_kursi = daftar_kursi  # Menyimpan nomor kursi terpilih
        self.biaya_bayi_total = biaya_bayi_total  # Menyimpan biaya bayi
        self.total_bayar = total_bayar  # Menyimpan total pembayaran
        self.metode_bayar = metode_bayar  # Menyimpan metode pembayaran
        self.waktu_transaksi = waktu_transaksi  # Menyimpan waktu transaksi