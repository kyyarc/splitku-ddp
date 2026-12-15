"""
Modul logika perhitungan pembagian tagihan patungan (SplitKu).

Konsep DDP yang diterapkan:
- Variabel, operator aritmatika & logika, percabangan (if/elif/else), perulangan (for/while)
- Struktur data: list dan dictionary (list of dictionary)
- Fungsi, serta fungsi REKURSIF (jumlah_total)
- Pemrograman Berorientasi Objek (OOP): class Peserta dan class Tagihan,
  serta pewarisan (inheritance) pada TagihanBagiRata dan TagihanPerItem
"""

import math
from typing import Any, Dict, List, Optional, Tuple

# Toleransi selisih pembulatan dalam Rupiah.
# Selisih di bawah nilai ini dianggap "impas" dan tidak perlu ditransfer.
TOLERANSI_RP = 1.0


class Peserta:
    """Merepresentasikan satu peserta dalam patungan tagihan."""

    def __init__(self, nama: str):
        self.nama = nama.strip()
        self.subtotal_item: float = 0.0   # jumlah harga item yang menjadi bagian peserta ini
        self.pajak: float = 0.0           # pajak/PB1 untuk peserta ini
        self.biaya_layanan: float = 0.0   # biaya layanan (service) untuk peserta ini
        self.diskon: float = 0.0          # diskon yang didapat peserta ini
        self.total_tagihan: float = 0.0   # total yang harus dibayar peserta ini
        self.sudah_bayar: float = 0.0     # uang yang sudah ia serahkan ke kasir

    @property
    def saldo(self) -> float:
        """
        Selisih antara uang yang sudah dibayar dan total tagihan.
        Saldo positif (> 0): peserta berhak menerima uang (kreditur).
        Saldo negatif (< 0): peserta harus membayar uang (debitur).
        """
        return round(self.sudah_bayar - self.total_tagihan, 2)

    def to_dict(self) -> Dict[str, Any]:
        """Mengubah objek Peserta menjadi dictionary (berguna untuk tabel)."""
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


def _angka_valid(nilai: Any) -> bool:
    """Mengecek apakah nilai bisa diubah menjadi bilangan real yang berhingga (bukan NaN/inf)."""
    try:
        return math.isfinite(float(nilai))
    except (TypeError, ValueError):
        return False


def validasi_input(
    daftar_peserta: List[str],
    daftar_item: List[Dict[str, Any]],
    pajak_persen: float,
    layanan_persen: float,
    diskon_persen: float,
    pembayaran: Optional[Dict[str, float]] = None,
) -> Tuple[bool, str]:
    """
    Memvalidasi seluruh input pengguna sebelum perhitungan dilakukan.
    Mengembalikan tuple (is_valid, pesan).
    """
    # 1. Validasi peserta
    nama_bersih = [str(p).strip() for p in daftar_peserta]

    if len(nama_bersih) < 2:
        return False, "Minimal harus ada 2 peserta untuk membagi tagihan."
    if any(nama == "" for nama in nama_bersih):
        return False, "Nama peserta tidak boleh kosong."
    if len({nama.lower() for nama in nama_bersih}) != len(nama_bersih):
        return False, "Nama peserta tidak boleh duplikat."

    # 2. Validasi item tagihan
    if not daftar_item:
        return False, "Daftar item tagihan masih kosong. Tambahkan minimal 1 item."

    for idx, item in enumerate(daftar_item, start=1):
        nama_item = str(item.get("nama", "")).strip()
        if not nama_item:
            return False, f"Nama item ke-{idx} tidak boleh kosong."

        harga = item.get("harga")
        if not _angka_valid(harga) or float(harga) <= 0:
            return False, f"Harga item '{nama_item}' harus berupa angka lebih dari Rp 0."

        penanggung = item.get("penanggung") or []
        if not penanggung:
            return False, f"Item '{nama_item}' belum memiliki penanggung."

        # Pastikan semua penanggung memang terdaftar sebagai peserta
        tidak_dikenal = [p for p in penanggung if str(p).strip() not in nama_bersih]
        if tidak_dikenal:
            return False, f"Penanggung item '{nama_item}' tidak terdaftar: {', '.join(tidak_dikenal)}."

    # 3. Validasi persentase
    for label, nilai in (
        ("pajak", pajak_persen),
        ("biaya layanan", layanan_persen),
        ("diskon", diskon_persen),
    ):
        if not _angka_valid(nilai):
            return False, f"Nilai persentase {label} tidak valid."
        if nilai < 0:
            return False, f"Persentase {label} tidak boleh negatif."
        if nilai > 100:
            return False, f"Persentase {label} tidak boleh melebihi 100%."

    # 4. Validasi nominal pembayaran
    if pembayaran:
        for nama, nominal in pembayaran.items():
            if not _angka_valid(nominal):
                return False, f"Nominal pembayaran {nama} tidak valid."
            if float(nominal) < 0:
                return False, f"Nominal pembayaran {nama} tidak boleh negatif."

    return True, "Valid"


def jumlah_total(daftar_angka: List[float]) -> float:
    """
    Menjumlahkan semua angka dalam list menggunakan FUNGSI REKURSIF.
    Cara kerja: jumlah(list) = elemen pertama + jumlah(sisa list).
    Catatan: rekursi Python dibatasi kedalamannya, sehingga cocok untuk
    jumlah item yang wajar (ratusan), bukan ribuan.
    """
    if not daftar_angka:          # kasus dasar (base case)
        return 0.0
    return daftar_angka[0] + jumlah_total(daftar_angka[1:])


def format_rupiah(nominal: float) -> str:
    """Mengubah angka menjadi format Rupiah, contoh: 25000 menjadi 'Rp 25.000'."""
    negatif = nominal < 0
    nilai_bulat = round(abs(nominal))
    teks = f"{nilai_bulat:,}".replace(",", ".")
    return f"-Rp {teks}" if negatif else f"Rp {teks}"


class Tagihan:
    """
    Kelas induk (base class) untuk perhitungan tagihan patungan.
    Kelas turunan wajib meng-override method hitung_bagian().
    """

    def __init__(
        self,
        nama_peserta_list: List[str],
        daftar_item: List[Dict[str, Any]],
        pajak_persen: float = 0.0,
        layanan_persen: float = 0.0,
        diskon_persen: float = 0.0,
        pembayaran: Optional[Dict[str, float]] = None,
    ):
        # Dictionary: nama peserta -> objek Peserta
        self.peserta_map: Dict[str, Peserta] = {
            nama.strip(): Peserta(nama.strip()) for nama in nama_peserta_list
        }
        self.daftar_item = daftar_item
        self.pajak_persen = float(pajak_persen)
        self.layanan_persen = float(layanan_persen)
        self.diskon_persen = float(diskon_persen)
        self.pembayaran = pembayaran or {}

        # Isi uang yang sudah dibayar tiap peserta
        for nama, nominal in self.pembayaran.items():
            if nama in self.peserta_map:
                self.peserta_map[nama].sudah_bayar = float(nominal)

    def hitung_subtotal_keseluruhan(self) -> float:
        """Total harga semua item (sebelum pajak, layanan, dan diskon), dihitung dengan rekursi."""
        return jumlah_total([float(item["harga"]) for item in self.daftar_item])

    def _terapkan_komponen_tambahan(self) -> None:
        """
        Menghitung diskon, pajak, dan biaya layanan untuk setiap peserta
        secara proporsional, berdasarkan subtotal item masing-masing.

        Urutan perhitungan:
        1. Diskon dihitung dari subtotal item.
        2. Pajak dan biaya layanan dihitung dari nominal setelah diskon.
        """
        for peserta in self.peserta_map.values():
            sub = peserta.subtotal_item

            diskon_rp = sub * (self.diskon_persen / 100.0)
            setelah_diskon = max(0.0, sub - diskon_rp)

            pajak_rp = setelah_diskon * (self.pajak_persen / 100.0)
            layanan_rp = setelah_diskon * (self.layanan_persen / 100.0)

            peserta.diskon = round(diskon_rp, 2)
            peserta.pajak = round(pajak_rp, 2)
            peserta.biaya_layanan = round(layanan_rp, 2)
            peserta.total_tagihan = round(setelah_diskon + pajak_rp + layanan_rp, 2)

    def hitung_bagian(self) -> List[Peserta]:
        """Method utama yang di-override oleh kelas turunan (polimorfisme)."""
        raise NotImplementedError("Kelas turunan harus mengimplementasikan hitung_bagian().")

    def hitung_pelunasan(self) -> List[Dict[str, Any]]:
        """
        Menyederhanakan utang antar peserta menjadi sedikit mungkin transfer.

        Algoritma greedy:
        - Debitur (harus bayar) dan kreditur (harus menerima) diurutkan dari nominal terbesar.
        - Setiap langkah, debitur terbesar membayar kreditur terbesar sejumlah
          nilai terkecil dari keduanya. Lalu salah satu (atau keduanya) lunas dan pindah.
        """
        debitur: List[List[Any]] = []   # [nama, nominal yang harus dibayar]
        kreditur: List[List[Any]] = []  # [nama, nominal yang harus diterima]

        for p in self.peserta_map.values():
            if p.saldo < -TOLERANSI_RP:
                debitur.append([p.nama, -p.saldo])
            elif p.saldo > TOLERANSI_RP:
                kreditur.append([p.nama, p.saldo])

        debitur.sort(key=lambda x: x[1], reverse=True)
        kreditur.sort(key=lambda x: x[1], reverse=True)

        daftar_transfer: List[Dict[str, Any]] = []
        i, j = 0, 0

        while i < len(debitur) and j < len(kreditur):
            nama_bayar, utang = debitur[i]
            nama_terima, piutang = kreditur[j]

            # Nominal transfer dibulatkan ke rupiah utuh
            nominal = round(min(utang, piutang))

            if nominal >= 1:
                daftar_transfer.append(
                    {
                        "Dari": nama_bayar,
                        "Kepada": nama_terima,
                        "Nominal": nominal,
                        "Nominal Format": format_rupiah(nominal),
                        "Keterangan": f"{nama_bayar} transfer {format_rupiah(nominal)} ke {nama_terima}",
                    }
                )

            # Kurangi sisa utang dan piutang; lalu pindah ke peserta berikutnya bila sudah lunas
            debitur[i][1] = round(utang - nominal, 2)
            kreditur[j][1] = round(piutang - nominal, 2)

            if debitur[i][1] < TOLERANSI_RP:
                i += 1
            if kreditur[j][1] < TOLERANSI_RP:
                j += 1

        return daftar_transfer


class TagihanBagiRata(Tagihan):
    """
    Turunan (inheritance) dari Tagihan untuk mode bagi rata:
    total subtotal dibagi sama rata ke semua peserta.
    """

    def hitung_bagian(self) -> List[Peserta]:
        total_subtotal = self.hitung_subtotal_keseluruhan()
        jumlah_orang = len(self.peserta_map)

        # Validasi di app memastikan jumlah_orang >= 2, jadi pembagian aman dari nol
        bagian_rata = total_subtotal / jumlah_orang if jumlah_orang > 0 else 0.0
        for peserta in self.peserta_map.values():
            peserta.subtotal_item = round(bagian_rata, 2)

        self._terapkan_komponen_tambahan()
        return list(self.peserta_map.values())


class TagihanPerItem(Tagihan):
    """
    Turunan (inheritance) dari Tagihan untuk mode per item:
    tiap item dibagi hanya ke peserta yang menanggungnya.
    """

    def hitung_bagian(self) -> List[Peserta]:
        # Reset subtotal setiap peserta
        for peserta in self.peserta_map.values():
            peserta.subtotal_item = 0.0

        # Bagikan harga setiap item ke penanggungnya secara merata
        for item in self.daftar_item:
            harga = float(item["harga"])
            penanggung_valid = [p.strip() for p in item["penanggung"] if p.strip() in self.peserta_map]
            if penanggung_valid:
                bagian_per_orang = harga / len(penanggung_valid)
                for nama in penanggung_valid:
                    self.peserta_map[nama].subtotal_item += bagian_per_orang

        for peserta in self.peserta_map.values():
            peserta.subtotal_item = round(peserta.subtotal_item, 2)

        self._terapkan_komponen_tambahan()
        return list(self.peserta_map.values())


def uji_pembagian() -> Dict[str, Any]:
    """
    Unit test sederhana. Mengembalikan status PASSED atau FAILED,
    tanpa menggunakan assert agar UI tidak crash bila hasilnya berbeda.

    Perhitungan manual untuk verifikasi:
    - Agung: 30.000 + 10.000 (sharing) = 40.000, pajak 10% = 44.000
    - Budi: 35.000 + 10.000 = 45.000, pajak 10% = 49.500
    - Citra: 25.000 + 10.000 = 35.000, pajak 10% = 38.500
    - Total = 132.000. Agung sudah bayar 132.000, jadi Budi dan Citra harus mentransfer ke Agung.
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
    total_seharusnya = 132000

    lulus = round(total_cek) == total_seharusnya and len(hasil_transfer) == 2

    return {
        "status": "PASSED" if lulus else "FAILED",
        "total_tagihan": format_rupiah(total_cek),
        "jumlah_transaksi": len(hasil_transfer),
        "detail_transfer": [t["Keterangan"] for t in hasil_transfer],
    }


if __name__ == "__main__":
    print("Menjalankan pengujian logika SplitKu...")
    print(uji_pembagian())