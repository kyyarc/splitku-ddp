"""
Modul logika perhitungan pembagian tagihan patungan (SplitKu).
Mengimplementasikan konsep Dasar-Dasar Pemrograman (DDP):
- Variabel, operator aritmatika & logika, percabangan, perulangan
- Struktur data: list of dictionary
- Fungsi & Rekursif (jumlah_total)
- Pemrograman Berorientasi Objek (OOP): Class Peserta, Tagihan, serta Inheritance (TagihanBagiRata, TagihanPerItem)
"""

from typing import List, Dict, Any


class Peserta:
    """Merepresentasikan satu peserta dalam patungan tagihan."""

    def __init__(self, nama: str):
        self.nama = nama.strip()
        self.subtotal_item: float = 0.0
        self.pajak: float = 0.0
        self.biaya_layanan: float = 0.0
        self.diskon: float = 0.0
        self.total_tagihan: float = 0.0
        self.sudah_bayar: float = 0.0

    @property
    def saldo(self) -> float:
        """
        Menghitung selisih antara jumlah yang sudah dibayarkan dengan total tagihan.
        Saldo positif (> 0): berhak menerima uang (kreditur).
        Saldo negatif (< 0): harus membayar uang (debitur).
        """
        return round(self.sudah_bayar - self.total_tagihan, 2)

    def to_dict(self) -> Dict[str, Any]:
        """Mengonversi objek Peserta menjadi dictionary untuk keperluan tampilan/tabel."""
        return {
            "Nama Peserta": self.nama,
            "Subtotal Item": self.subtotal_item,
            "Pajak": self.pajak,
            "Biaya Layanan": self.biaya_layanan,
            "Diskon": -self.diskon,
            "Total Tagihan": self.total_tagihan,
            "Sudah Bayar": self.sudah_bayar,
            "Saldo": self.saldo,
        }


def validasi_input(
    daftar_peserta: List[str],
    daftar_item: List[Dict[str, Any]],
    pajak_persen: float,
    layanan_persen: float,
    diskon_persen: float,
) -> tuple[bool, str]:
    """
    Memvalidasi seluruh input dari pengguna sebelum dilakukan perhitungan.
    Mengembalikan tuple (is_valid, pesan_error).
    """
    if not daftar_peserta or len(daftar_peserta) < 2:
        return False, "Minimal harus ada 2 peserta untuk membagi tagihan."

    if len(set(p.strip().lower() for p in daftar_peserta)) != len(daftar_peserta):
        return False, "Nama peserta tidak boleh duplikat."

    if not daftar_item:
        return False, "Daftar item tagihan masih kosong. Tambahkan minimal 1 item."

    for idx, item in enumerate(daftar_item, start=1):
        if not item.get("nama", "").strip():
            return False, f"Nama item ke-{idx} tidak boleh kosong."
        if item.get("harga", 0) <= 0:
            return False, f"Harga item '{item.get('nama', idx)}' harus lebih dari Rp 0."
        if not item.get("penanggung"):
            return False, f"Item '{item.get('nama', idx)}' belum memiliki penanggung."

    if pajak_persen < 0 or layanan_persen < 0 or diskon_persen < 0:
        return False, "Persentase pajak, biaya layanan, dan diskon tidak boleh negatif."

    if diskon_persen > 100:
        return False, "Persentase diskon tidak boleh melebihi 100%."

    return True, "Valid"


def jumlah_total(daftar_angka: List[float]) -> float:
    """
    Menghitung total penjumlahan dari sebuah list angka menggunakan fungsi REKURSIF.
    """
    if not daftar_angka:
        return 0.0
    return daftar_angka[0] + jumlah_total(daftar_angka[1:])


def format_rupiah(nominal: float) -> str:
    """Mengubah angka float/int menjadi format mata uang Rupiah (contoh: Rp 25.000)."""
    negatif = nominal < 0
    nilai_bulat = round(abs(nominal))
    formatted = f"{nilai_bulat:,}".replace(",", ".")
    return f"-Rp {formatted}" if negatif else f"Rp {formatted}"


class Tagihan:
    """
    Kelas induk (Base Class) untuk pengelolaan tagihan patungan.
    """

    def __init__(
        self,
        nama_peserta_list: List[str],
        daftar_item: List[Dict[str, Any]],
        pajak_persen: float = 0.0,
        layanan_persen: float = 0.0,
        diskon_persen: float = 0.0,
        pembayaran: Dict[str, float] | None = None,
    ):
        self.peserta_map: Dict[str, Peserta] = {
            nama.strip(): Peserta(nama.strip()) for nama in nama_peserta_list
        }
        self.daftar_item = daftar_item
        self.pajak_persen = pajak_persen
        self.layanan_persen = layanan_persen
        self.diskon_persen = diskon_persen
        self.pembayaran = pembayaran or {}

        # Set nominal yang sudah dibayar masing-masing peserta
        for nama, nominal in self.pembayaran.items():
            if nama in self.peserta_map:
                self.peserta_map[nama].sudah_bayar = float(nominal)

    def hitung_subtotal_keseluruhan(self) -> float:
        """Menggunakan fungsi rekursif jumlah_total untuk menghitung total harga semua item."""
        harga_items = [float(item["harga"]) for item in self.daftar_item]
        return jumlah_total(harga_items)

    def _terapkan_komponen_tambahan(self) -> None:
        """
        Menghitung pajak, biaya layanan, dan diskon secara proporsional
        berdasarkan subtotal item tiap peserta.
        """
        for peserta in self.peserta_map.values():
            sub = peserta.subtotal_item
            # Diskon dihitung dari subtotal item
            diskon_rp = sub * (self.diskon_persen / 100.0)
            setelah_diskon = max(0.0, sub - diskon_rp)

            # Pajak dan biaya layanan dihitung dari nominal setelah diskon
            pajak_rp = setelah_diskon * (self.pajak_persen / 100.0)
            layanan_rp = setelah_diskon * (self.layanan_persen / 100.0)

            peserta.diskon = round(diskon_rp, 2)
            peserta.pajak = round(pajak_rp, 2)
            peserta.biaya_layanan = round(layanan_rp, 2)
            peserta.total_tagihan = round(setelah_diskon + pajak_rp + layanan_rp, 2)

    def hitung_bagian(self) -> List[Peserta]:
        """Method utama yang akan di-override oleh kelas turunan (Polymorphism)."""
        raise NotImplementedError("Subkelas harus mengimplementasikan method hitung_bagian().")

    def hitung_pelunasan(self) -> List[Dict[str, Any]]:
        """
        Menyederhanakan transaksi pelunasan utang (siapa transfer berapa ke siapa)
        menggunakan algoritma greedy pencocokan debitur dan kreditur terbesar.
        """
        debitur = []   # Harus membayar (saldo < 0)
        kreditur = []  # Harus menerima (saldo > 0)

        for p in self.peserta_map.values():
            saldo = p.saldo
            if saldo < -1.0:  # Toleransi pembulatan Rp 1
                debitur.append([p.nama, abs(saldo)])
            elif saldo > 1.0:
                kreditur.append([p.nama, saldo])

        # Urutkan dari nominal terbesar ke terkecil
        debitur.sort(key=lambda x: x[1], reverse=True)
        kreditur.sort(key=lambda x: x[1], reverse=True)

        daftar_transfer = []
        i, j = 0, 0

        while i < len(debitur) and j < len(kreditur):
            nama_pembayar, utang = debitur[i]
            nama_penerima, piutang = kreditur[j]

            nominal_transfer = min(utang, piutang)
            if nominal_transfer >= 1.0:
                daftar_transfer.append(
                    {
                        "Dari": nama_pembayar,
                        "Kepada": nama_penerima,
                        "Nominal": round(nominal_transfer),
                        "Nominal Format": format_rupiah(nominal_transfer),
                        "Keterangan": f"{nama_pembayar} transfer {format_rupiah(nominal_transfer)} ke {nama_penerima}",
                    }
                )

            debitur[i][1] -= nominal_transfer
            kreditur[j][1] -= nominal_transfer

            if debitur[i][1] < 1.0:
                i += 1
            if kreditur[j][1] < 1.0:
                j += 1

        return daftar_transfer


class TagihanBagiRata(Tagihan):
    """
    Kelas turunan (Inheritance) dari Tagihan untuk mode pembagian rata
    ke seluruh peserta yang terdaftar.
    """

    def hitung_bagian(self) -> List[Peserta]:
        total_subtotal = self.hitung_subtotal_keseluruhan()
        jumlah_orang = len(self.peserta_map)

        if jumlah_orang > 0:
            bagian_rata = total_subtotal / jumlah_orang
            for peserta in self.peserta_map.values():
                peserta.subtotal_item = round(bagian_rata, 2)

        self._terapkan_komponen_tambahan()
        return list(self.peserta_map.values())


class TagihanPerItem(Tagihan):
    """
    Kelas turunan (Inheritance) dari Tagihan untuk mode pembagian spesifik
    sesuai item yang dipesan/ditanggung oleh masing-masing peserta.
    """

    def hitung_bagian(self) -> List[Peserta]:
        # Reset subtotal terlebih dahulu
        for peserta in self.peserta_map.values():
            peserta.subtotal_item = 0.0

        # Distribusikan harga setiap item ke para penanggungnya
        for item in self.daftar_item:
            harga = float(item["harga"])
            penanggung_list = [p for p in item["penanggung"] if p in self.peserta_map]
            if penanggung_list:
                bagian_per_orang = harga / len(penanggung_list)
                for nama in penanggung_list:
                    self.peserta_map[nama].subtotal_item += bagian_per_orang

        for peserta in self.peserta_map.values():
            peserta.subtotal_item = round(peserta.subtotal_item, 2)

        self._terapkan_komponen_tambahan()
        return list(self.peserta_map.values())


def uji_pembagian() -> Dict[str, Any]:
    """
    Fungsi pengujian unit (Unit Test) sederhana untuk memverifikasi akurasi
    perhitungan pembagian tagihan dan pelunasan utang.
    """
    peserta_test = ["Agung", "Budi", "Citra"]
    item_test = [
        {"nama": "Nasi Goreng Spesial", "harga": 30000, "penanggung": ["Agung"]},
        {"nama": "Ayam Bakar", "harga": 35000, "penanggung": ["Budi"]},
        {"nama": "Mie Ayam", "harga": 25000, "penanggung": ["Citra"]},
        {"nama": "Es Teh Teko (Sharing)", "harga": 30000, "penanggung": ["Agung", "Budi", "Citra"]},
    ]
    pembayaran_test = {"Agung": 132000, "Budi": 0, "Citra": 0}

    tagihan = TagihanPerItem(
        nama_peserta_list=peserta_test,
        daftar_item=item_test,
        pajak_persen=10.0,
        layanan_persen=0.0,
        diskon_persen=0.0,
        pembayaran=pembayaran_test,
    )
    hasil_peserta = tagihan.hitung_bagian()
    hasil_transfer = tagihan.hitung_pelunasan()

    total_cek = jumlah_total([p.total_tagihan for p in hasil_peserta])
    assert round(total_cek) == 132000, f"Total seharusnya 132000, didapat {total_cek}"
    assert len(hasil_transfer) == 2, "Seharusnya ada 2 transaksi pelunasan ke Agung"

    return {
        "status": "PASSED",
        "total_tagihan": format_rupiah(total_cek),
        "jumlah_transaksi": len(hasil_transfer),
        "detail_transfer": [t["Keterangan"] for t in hasil_transfer],
    }


if __name__ == "__main__":
    print("Menjalankan pengujian logika SplitKu...")
    print(uji_pembagian())
