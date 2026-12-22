# 💸 SplitKu — Aplikasi Pembagi Tagihan Patungan

**SplitKu** adalah aplikasi web berbasis **Python** dan **Streamlit** untuk membagi tagihan patungan bersama (makan bareng, belanja kelompok, atau kegiatan mahasiswa) secara cepat, proporsional, dan adil.

---

## ✨ Fitur Utama

1. **Kelola Peserta & Item Tagihan**
   - Menambah, **mengedit** (nama, harga, dan penanggung item), dan menghapus daftar peserta maupun item.
   - Menggunakan struktur data `list of dictionary` lengkap dengan validasi input.

2. **Perhitungan Pembagian Fleksibel**
   - **Mode Per Item:** Menghitung tagihan sesuai menu yang dipesan masing-masing peserta (termasuk item _sharing_ yang ditanggung bersama).
   - **Mode Bagi Rata:** Membagi total tagihan sama rata ke seluruh peserta.
   - Mendukung **Diskon (%)**, **Pajak / PB1 (%)**, dan **Biaya Layanan (%)** secara proporsional.

3. **Pencatatan Pembayaran & Pelunasan**
   - Menghitung saldo masing-masing peserta secara otomatis.
   - Menyederhanakan transaksi transfer antar peserta (_"A transfer Rp X ke B"_).

4. **Ringkasan & Berbagi**
   - Menampilkan tabel rincian tagihan menggunakan `pandas` dengan format Rupiah.
   - Dilengkapi fitur salin teks ringkasan yang siap dikirim ke grup WhatsApp.

---

## 🧠 Konsep Dasar-Dasar Pemrograman (DDP)

- **Dasar Pemrograman:** Variabel, operator, percabangan (`if/elif/else`), dan perulangan (`for/while`).
- **Struktur Data:** `list` dan `dictionary` (`list of dictionary`).
- **Fungsi & Rekursif:** Fungsi `jumlah_total()` menggunakan rekursi untuk menjumlahkan nominal tagihan.
- **Modularisasi:** Pemisahan logika perhitungan (`logika.py`) dan antarmuka pengguna (`app.py`).
- **OOP (Pemrograman Berorientasi Objek):** Implementasi `class Peserta`, `class Tagihan`, serta pewarisan (_inheritance_) pada `TagihanBagiRata` dan `TagihanPerItem`.

---
## 📂 Dokumentasi & Lampiran

- **Google Drive Proyek:** [Folder Google Drive SplitKu](https://drive.google.com/drive/folders/1n7odn9Xu5t_UUXUgP_A9IgjXhibsnHzt)

---

## 🚀 Cara Menjalankan Aplikasi

1. **Clone repositori**

   ```bash
   git clone [https://github.com/kyyarc/splitku-ddp.git](https://github.com/kyyarc/splitku-ddp.git)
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
---

## ?? Dokumentasi & Lampiran

- **Google Drive Proyek:** https://drive.google.com/drive/folders/1n7odn9Xu5t_UUXUgP_A9IgjXhibsnHzt
