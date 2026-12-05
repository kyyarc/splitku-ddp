"""
SplitKu - Aplikasi Pembagi Tagihan Patungan untuk Mahasiswa
Antarmuka Web berbasis Streamlit (app.py mengimpor logika.py).
"""

import pandas as pd
import streamlit as st
from logika import (
    Peserta,
    TagihanBagiRata,
    TagihanPerItem,
    format_rupiah,
    jumlah_total,
    uji_pembagian,
    validasi_input,
)

# Konfigurasi Halaman
st.set_page_config(
    page_title="SplitKu - Pembagi Tagihan Patungan",
    page_icon="💸",
    layout="wide",
)


def inisialisasi_state() -> None:
    """Menyiapkan session_state awal agar data tidak hilang saat interaksi widget."""
    if "peserta" not in st.session_state:
        st.session_state.peserta = ["Agung", "Budi", "Citra"]
    if "items" not in st.session_state:
        st.session_state.items = []
    if "pembayaran" not in st.session_state:
        st.session_state.pembayaran = {}


def muat_data_contoh() -> None:
    """Memuat skenario contoh makan bersama mahasiswa untuk demo cepat."""
    st.session_state.peserta = ["Agung", "Budi", "Citra", "Dina"]
    st.session_state.items = [
        {"nama": "Ayam Geprek Sambal Matah", "harga": 25000, "penanggung": ["Agung"]},
        {"nama": "Nasi Goreng Kampung", "harga": 28000, "penanggung": ["Budi"]},
        {"nama": "Mie Goreng Jawa", "harga": 22000, "penanggung": ["Citra"]},
        {"nama": "Soto Ayam Lamongan", "harga": 25000, "penanggung": ["Dina"]},
        {"nama": "Kentang Goreng Jumbo (Sharing)", "harga": 40000, "penanggung": ["Agung", "Budi", "Citra", "Dina"]},
    ]
    st.session_state.pembayaran = {
        "Agung": 154000.0,
        "Budi": 0.0,
        "Citra": 0.0,
        "Dina": 0.0,
    }


def reset_data() -> None:
    """Mengosongkan seluruh input peserta, item, dan pembayaran."""
    st.session_state.peserta = []
    st.session_state.items = []
    st.session_state.pembayaran = {}


def tampilkan_rincian(hasil_peserta: list[Peserta], daftar_transfer: list[dict], total_bayar_user: float) -> None:
    """
    Menampilkan tabel ringkasan pembagian tagihan menggunakan pandas
    dan daftar rekomendasi transfer pelunasan utang.
    """
    st.subheader("📊 Ringkasan Pembagian Tagihan")

    # Susun data untuk DataFrame pandas
    data_tabel = []
    for p in hasil_peserta:
        data_tabel.append(
            {
                "Nama Peserta": p.nama,
                "Subtotal Item": format_rupiah(p.subtotal_item),
                "Diskon": format_rupiah(-p.diskon) if p.diskon > 0 else "Rp 0",
                "Pajak": format_rupiah(p.pajak),
                "Biaya Layanan": format_rupiah(p.biaya_layanan),
                "Total Tagihan": format_rupiah(p.total_tagihan),
                "Sudah Bayar": format_rupiah(p.sudah_bayar),
                "Status / Saldo": (
                    f"Terima {format_rupiah(p.saldo)}"
                    if p.saldo > 1
                    else (f"Bayar {format_rupiah(abs(p.saldo))}" if p.saldo < -1 else "Lunas")
                ),
            }
        )

    df_ringkasan = pd.DataFrame(data_tabel)
    st.dataframe(df_ringkasan, use_container_width=True, hide_index=True)

    # Hitung total keseluruhan menggunakan fungsi rekursif jumlah_total()
    total_keseluruhan = jumlah_total([p.total_tagihan for p in hasil_peserta])

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Total Tagihan Akhir", format_rupiah(total_keseluruhan))
    col_m2.metric("Total Uang Dibayarkan", format_rupiah(total_bayar_user))
    selisih_kas = round(total_bayar_user - total_keseluruhan)
    col_m3.metric(
        "Selisih Pembayaran",
        format_rupiah(selisih_kas),
        delta="Pas" if abs(selisih_kas) <= 5 else ("Kurang Bayar" if selisih_kas < 0 else "Lebih Bayar"),
        delta_color="normal" if abs(selisih_kas) <= 5 else "inverse",
    )

    if abs(selisih_kas) > 5:
        st.warning(
            f"⚠️ Total uang yang dicatat sudah dibayar ({format_rupiah(total_bayar_user)}) "
            f"berbeda sebesar {format_rupiah(abs(selisih_kas))} dari total tagihan akhir ({format_rupiah(total_keseluruhan)}). "
            "Pastikan nominal pembayaran sudah sesuai agar saldo pelunasan akurat."
        )

    st.divider()
    st.subheader("💸 Daftar Transfer Pelunasan Utang")

    if not daftar_transfer:
        st.success("🎉 Semua tagihan sudah lunas atau impas! Tidak ada transfer yang perlu dilakukan.")
    else:
        for idx, trf in enumerate(daftar_transfer, start=1):
            st.info(f"**{idx}. {trf['Keterangan']}**")

        # Fitur salin ringkasan untuk dibagikan ke WhatsApp / Grup Chat
        teks_wa = "*Rincian Patungan - SplitKu*\n"
        teks_wa += f"Total Tagihan: {format_rupiah(total_keseluruhan)}\n\n"
        teks_wa += "*Bagian Masing-Masing:*\n"
        for p in hasil_peserta:
            teks_wa += f"- {p.nama}: {format_rupiah(p.total_tagihan)}\n"
        teks_wa += "\n*Daftar Transfer Pelunasan:*\n"
        for trf in daftar_transfer:
            teks_wa += f"👉 {trf['Keterangan']}\n"

        with st.expander("📋 Salin Teks Ringkasan untuk Grup WhatsApp"):
            st.code(teks_wa, language="text")


def main() -> None:
    inisialisasi_state()

    # Header Utama
    st.title("💸 SplitKu — Aplikasi Pembagi Tagihan Patungan")
    st.caption("Solusi cepat, adil, dan transparan untuk patungan makan, belanja kelompok, dan kegiatan mahasiswa.")

    # Sidebar Pengaturan & Aksi Cepat
    with st.sidebar:
        st.header("⚙️ Pengaturan Tagihan")
        mode_pembagian = st.radio(
            "Mode Pembagian:",
            options=["Per Item (Sesuai Pesanan)", "Bagi Rata (Semua Peserta)"],
            help="Pilih 'Per Item' jika tiap orang memesan menu berbeda, atau 'Bagi Rata' untuk membagi total sama rata.",
        )

        st.subheader("Komponen Tambahan (%)")
        pajak_persen = st.number_input("Pajak / PB1 (%)", min_value=0.0, max_value=100.0, value=10.0, step=1.0)
        layanan_persen = st.number_input("Biaya Layanan / Service (%)", min_value=0.0, max_value=100.0, value=0.0, step=1.0)
        diskon_persen = st.number_input("Diskon / Promo (%)", min_value=0.0, max_value=100.0, value=0.0, step=1.0)

        st.divider()
        st.subheader("🚀 Aksi Cepat")
        if st.button("📝 Muat Data Contoh", use_container_width=True):
            muat_data_contoh()
            st.rerun()

        if st.button("🗑️ Reset Semua Data", use_container_width=True):
            reset_data()
            st.rerun()

        st.divider()
        with st.expander("🧪 Uji Logika (Unit Test)"):
            if st.button("Jalankan Uji Pembagian", use_container_width=True):
                hasil_uji = uji_pembagian()
                st.success(f"Status: {hasil_uji['status']} | Total: {hasil_uji['total_tagihan']}")
                for ket in hasil_uji["detail_transfer"]:
                    st.write(f"- {ket}")

    # Bagian 1 & 2: Input Peserta dan Input Item Tagihan
    col_kiri, col_kanan = st.columns([1, 1.5], gap="large")

    with col_kiri:
        st.subheader("1️⃣ Daftar Peserta Patungan")
        with st.form("form_tambah_peserta", clear_on_submit=True):
            nama_baru = st.text_input("Nama Peserta", placeholder="Contoh: Rina")
            submit_peserta = st.form_submit_button("➕ Tambah Peserta", use_container_width=True)
            if submit_peserta:
                nama_bersih = nama_baru.strip()
                if not nama_bersih:
                    st.error("Nama peserta tidak boleh kosong.")
                elif any(p.lower() == nama_bersih.lower() for p in st.session_state.peserta):
                    st.warning(f"Peserta '{nama_bersih}' sudah terdaftar.")
                else:
                    st.session_state.peserta.append(nama_bersih)
                    st.session_state.pembayaran[nama_bersih] = 0.0
                    st.rerun()

        if st.session_state.peserta:
            st.write(f"**Total Peserta ({len(st.session_state.peserta)} orang):**")
            for idx, nama in enumerate(st.session_state.peserta):
                c_nama, c_hapus = st.columns([4, 1])
                c_nama.markdown(f"{idx + 1}. **{nama}**")
                if c_hapus.button("❌", key=f"hapus_peserta_{idx}", help=f"Hapus {nama}"):
                    st.session_state.peserta.pop(idx)
                    st.session_state.pembayaran.pop(nama, None)
                    # Hapus nama peserta dari daftar penanggung tiap item
                    for item in st.session_state.items:
                        if nama in item["penanggung"]:
                            item["penanggung"].remove(nama)
                    st.rerun()
        else:
            st.info("Belum ada peserta. Tambahkan minimal 2 peserta.")

    with col_kanan:
        st.subheader("2️⃣ Input Item Tagihan")
        with st.form("form_tambah_item", clear_on_submit=True):
            nama_item = st.text_input("Nama Item / Menu", placeholder="Contoh: Ayam Bakar Madu")
            harga_item = st.number_input("Harga Item (Rp)", min_value=0, step=1000, value=0)

            if mode_pembagian == "Per Item (Sesuai Pesanan)":
                penanggung_item = st.multiselect(
                    "Ditanggung Oleh:",
                    options=st.session_state.peserta,
                    default=st.session_state.peserta[:1] if st.session_state.peserta else [],
                )
            else:
                st.caption("ℹ️ Mode **Bagi Rata** aktif: item otomatis ditanggung seluruh peserta.")
                penanggung_item = list(st.session_state.peserta)

            submit_item = st.form_submit_button("➕ Tambah Item ke Daftar", use_container_width=True)
            if submit_item:
                if not st.session_state.peserta:
                    st.error("Tambahkan peserta terlebih dahulu sebelum mengisi item.")
                elif not nama_item.strip():
                    st.error("Nama item tidak boleh kosong.")
                elif harga_item <= 0:
                    st.error("Harga item harus lebih dari Rp 0.")
                elif mode_pembagian == "Per Item (Sesuai Pesanan)" and not penanggung_item:
                    st.error("Pilih minimal 1 peserta yang menanggung item ini.")
                else:
                    daftar_penanggung = (
                        penanggung_item
                        if mode_pembagian == "Per Item (Sesuai Pesanan)"
                        else list(st.session_state.peserta)
                    )
                    st.session_state.items.append(
                        {
                            "nama": nama_item.strip(),
                            "harga": float(harga_item),
                            "penanggung": daftar_penanggung,
                        }
                    )
                    st.rerun()

        # Tabel Daftar Item
        if st.session_state.items:
            st.write("**Daftar Item Tercatat:**")
            for idx, item in enumerate(st.session_state.items):
                c1, c2, c3, c4 = st.columns([3, 2, 3, 1])
                c1.write(f"**{item['nama']}**")
                c2.write(format_rupiah(item["harga"]))
                penanggung_str = (
                    "Semua Peserta"
                    if mode_pembagian == "Bagi Rata (Semua Peserta)"
                    else ", ".join(item["penanggung"])
                )
                c3.caption(f"Oleh: {penanggung_str}")
                if c4.button("🗑️", key=f"hapus_item_{idx}", help="Hapus item"):
                    st.session_state.items.pop(idx)
                    st.rerun()

            subtotal_sementara = jumlah_total([i["harga"] for i in st.session_state.items])
            st.markdown(f"**Subtotal Item (Sebelum Pajak/Diskon): {format_rupiah(subtotal_sementara)}**")
        else:
            st.info("Belum ada item tagihan yang dimasukkan.")

    st.divider()

    # Bagian 3: Pencatatan Siapa Membayar Berapa
    st.subheader("3️⃣ Pencatatan Pembayaran (Siapa Membayar ke Kasir?)")
    if st.session_state.peserta:
        cols_bayar = st.columns(min(len(st.session_state.peserta), 4))
        for idx, nama in enumerate(st.session_state.peserta):
            col_aktif = cols_bayar[idx % len(cols_bayar)]
            nilai_awal = float(st.session_state.pembayaran.get(nama, 0.0))
            nominal_bayar = col_aktif.number_input(
                f"Dibayar {nama} (Rp)",
                min_value=0.0,
                step=5000.0,
                value=nilai_awal,
                key=f"bayar_{nama}",
            )
            st.session_state.pembayaran[nama] = nominal_bayar
    else:
        st.info("Tambahkan peserta untuk mencatat pembayaran.")

    st.divider()

    # Bagian 4: Eksekusi Perhitungan & Output Hasil
    if st.button("🧮 Hitung Pembagian & Pelunasan", type="primary", use_container_width=True):
        # Pastikan untuk mode bagi rata semua item memiliki penanggung seluruh peserta saat ini
        items_untuk_hitung = []
        for item in st.session_state.items:
            items_untuk_hitung.append(
                {
                    "nama": item["nama"],
                    "harga": item["harga"],
                    "penanggung": (
                        list(st.session_state.peserta)
                        if mode_pembagian == "Bagi Rata (Semua Peserta)"
                        else item["penanggung"]
                    ),
                }
            )

        valid, pesan = validasi_input(
            st.session_state.peserta,
            items_untuk_hitung,
            pajak_persen,
            layanan_persen,
            diskon_persen,
        )

        if not valid:
            st.error(f"❌ Validasi Gagal: {pesan}")
        else:
            if mode_pembagian == "Bagi Rata (Semua Peserta)":
                objek_tagihan = TagihanBagiRata(
                    nama_peserta_list=st.session_state.peserta,
                    daftar_item=items_untuk_hitung,
                    pajak_persen=pajak_persen,
                    layanan_persen=layanan_persen,
                    diskon_persen=diskon_persen,
                    pembayaran=st.session_state.pembayaran,
                )
            else:
                objek_tagihan = TagihanPerItem(
                    nama_peserta_list=st.session_state.peserta,
                    daftar_item=items_untuk_hitung,
                    pajak_persen=pajak_persen,
                    layanan_persen=layanan_persen,
                    diskon_persen=diskon_persen,
                    pembayaran=st.session_state.pembayaran,
                )

            hasil_peserta = objek_tagihan.hitung_bagian()
            daftar_transfer = objek_tagihan.hitung_pelunasan()
            total_dibayar_user = jumlah_total(list(st.session_state.pembayaran.values()))

            tampilkan_rincian(hasil_peserta, daftar_transfer, total_dibayar_user)


if __name__ == "__main__":
    main()
