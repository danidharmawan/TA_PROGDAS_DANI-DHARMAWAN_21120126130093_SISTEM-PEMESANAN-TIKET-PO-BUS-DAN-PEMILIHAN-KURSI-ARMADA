"""
FILE: structures.py — Implementasi Struktur Data Queue (FIFO) & Stack (LIFO)
"""

from collections import deque  # Mengimpor deque untuk operasi antrean ujung depan O(1)


class QueuePemesanan:  # Mendefinisikan struktur data Queue (First In, First Out)
    def __init__(self):  # Konstruktor QueuePemesanan
        self._antrean = deque()  # Membuat objek deque kosong sebagai wadah antrean

    def enqueue(self, item):  # Method menambahkan elemen baru ke belakang antrean
        self._antrean.append(item)  # Memasukkan data transaksi ke ujung kanan deque

    def dequeue(self):  # Method mengeluarkan elemen paling depan dari antrean
        if self.is_empty():  # Mengecek apakah antrean dalam keadaan kosong
            return None  # Mengembalikan None jika tidak ada elemen untuk dikeluarkan
        return self._antrean.popleft()  # Mengambil dan menghapus elemen paling depan (FIFO)

    def peek(self):  # Method melihat elemen paling depan tanpa menghapusnya
        if self.is_empty():  # Mengecek apakah antrean kosong
            return None  # Mengembalikan None jika kosong
        return self._antrean[0]  # Mengembalikan elemen indeks pertama

    def is_empty(self) -> bool:  # Method memeriksa status kekosongan antrean
        return len(self._antrean) == 0  # Mengembalikan True jika panjang antrean 0

    def size(self) -> int:  # Method menghitung jumlah elemen di dalam antrean
        return len(self._antrean)  # Mengembalikan panjang deque

    def clear(self):  # Method mengosongkan seluruh isi antrean
        self._antrean.clear()  # Menghapus semua elemen di dalam deque


class StackRiwayat:  # Mendefinisikan struktur data Stack (Last In, First Out)
    def __init__(self):  # Konstruktor StackRiwayat
        self._items = []  # Membuat list kosong sebagai wadah tumpukan (Stack)

    def push(self, item):  # Method menaruh elemen baru ke puncak tumpukan
        self._items.append(item)  # Menambahkan item ke indeks paling akhir list

    def pop(self):  # Method mengambil dan menghapus elemen teratas tumpukan
        if self.is_empty():  # Mengecek apakah tumpukan kosong
            return None  # Mengembalikan None jika tidak ada elemen
        return self._items.pop()  # Mengeluarkan elemen terakhir yang masuk (LIFO)

    def peek(self):  # Method melihat elemen di puncak tumpukan tanpa menghapusnya
        if self.is_empty():  # Mengecek apakah tumpukan kosong
            return None  # Mengembalikan None jika kosong
        return self._items[-1]  # Mengembalikan elemen pada indeks terakhir

    def is_empty(self) -> bool:  # Method memeriksa apakah tumpukan kosong
        return len(self._items) == 0  # Mengembalikan True jika jumlah item 0

    def size(self) -> int:  # Method menghitung jumlah elemen dalam tumpukan
        return len(self._items)  # Mengembalikan panjang list tumpukan

    def clear(self):  # Method menghapus seluruh isi tumpukan
        self._items.clear()  # Mengosongkan list tumpukan

    def get_all_terbaru(self) -> list:  # Method mengambil seluruh elemen urut dari puncak Stack ke dasar
        return list(reversed(self._items))  # Membalik urutan list agar item terbaru berada di depan