# 💸 SplitKu — Aplikasi Pembagi Tagihan Patungan untuk Mahasiswa

**SplitKu** adalah aplikasi web berbasis **Python** dan **Streamlit** untuk membagi tagihan patungan bersama (makan bersama, belanja kelompok, atau kegiatan organisasi mahasiswa) secara cepat, proporsional, dan adil.

## ✨ Fitur Utama
1. **Input Peserta & Item Tagihan**: Menyimpan daftar peserta dan item beserta penanggungnya ke dalam struktur data `list of dictionary` lengkap dengan validasi input.
2. **Perhitungan Pembagian Fleksibel**:
   - **Mode Per Item**: Menghitung tagihan sesuai menu yang dipesan masing-masing peserta (termasuk item *sharing* yang ditanggung bersama).
   - **Mode Bagi Rata**: Membagi total tagihan sama rata ke seluruh peserta.
   - Mendukung perhitungan **Diskon (%)**, **Pajak / PB1 (%)**, dan **Biaya Layanan (%)** secara proporsional.
3. **Pencatatan Pembayaran & Pelunasan Utang**: Menghitung saldo masing-masing peserta dan menyederhanakan transaksi transfer (*"A transfer Rp X ke B"*).
4. **Ringkasan Tabel & Format Rupiah**: Menampilkan rincian menggunakan `pandas` serta fitur salin teks ringkasan untuk dibagikan ke grup WhatsApp.

## 🧠 Konsep Dasar-Dasar Pemrograman (DDP) yang Diterapkan
- **Variabel, Operator, Percabangan, & Perulangan**
- **Struktur Data**: `list` dan `dictionary` (`list of dictionary`)
- **Fungsi & Rekursif**: Fungsi `jumlah_total()` menggunakan rekursi untuk menjumlahkan nominal tagihan
- **Modularisasi**: Pemisahan logika bisnis di `logika.py` dan antarmuka di `app.py`
- **Pemrograman Berorientasi Objek (OOP)**: `class Peserta`, `class Tagihan`, serta pewarisan (*inheritance*) pada `TagihanBagiRata` dan `TagihanPerItem`

## 🚀 Cara Menjalankan Aplikasi Secara Lokal

1. **Clone repositori ini**:
   ```bash
   git clone https://github.com/username/splitku-ddp.git
   cd splitku-ddp
   ```

2. **Install dependensi**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan aplikasi Streamlit**:
   ```bash
   streamlit run app.py
   ```
