"""
SplitKu - Aplikasi Pembagi Tagihan Patungan untuk Mahasiswa
Antarmuka web berbasis Streamlit. Logika perhitungan ada di logika.py.
"""

import pandas as pd
import streamlit as st

from logika import (
    Peserta,
    TagihanBagiRata,
    TagihanPerItem,
    format_rupiah,
    jumlah_total,
    validasi_input,
)

# Konstanta nama mode agar tidak menulis string yang sama berulang kali
MODE_ITEM = "Per Item (Sesuai Pesanan)"
MODE_RATA = "Bagi Rata (Semua Peserta)"

# Konfigurasi halaman (harus dipanggil pertama kali sebelum elemen Streamlit lain)
st.set_page_config(
    page_title="SplitKu - Pembagi Tagihan Patungan",
    page_icon="💸",
    layout="wide",
)


# =====================================================================
# BAGIAN 1: MANAJEMEN SESSION STATE
# Catatan penting: gunakan akses dictionary, yaitu st.session_state["nama_key"].
# Jangan memakai st.session_state.items, karena "items" adalah method bawaan
# dan akan menghasilkan error "'method' object is not iterable".
# =====================================================================
def inisialisasi_state() -> None:
    """Menyiapkan nilai awal session_state jika belum ada."""
    if "daftar_peserta" not in st.session_state:
        st.session_state["daftar_peserta"] = ["Agung", "Budi", "Citra"]
    if "daftar_item" not in st.session_state:
        st.session_state["daftar_item"] = []
    if "edit_item_idx" not in st.session_state:
        st.session_state["edit_item_idx"] = None


def hapus_kunci_bayar(nama: str) -> None:
    """
    Menghapus key widget input pembayaran milik satu peserta.
    Key widget dibuat per nama, yaitu 'bayar_<nama>'.
    """
    kunci = f"bayar_{nama}"
    if kunci in st.session_state:
        del st.session_state[kunci]


def reset_data() -> None:
    """Mengosongkan seluruh peserta, item, dan nilai pembayaran."""
    for nama in st.session_state["daftar_peserta"]:
        hapus_kunci_bayar(nama)
    st.session_state["daftar_peserta"] = []
    st.session_state["daftar_item"] = []
    st.session_state["edit_item_idx"] = None


def muat_data_contoh() -> None:
    """
    Memuat skenario makan bersama untuk demo cepat.
    Total item Rp 140.000 + pajak 10% = Rp 154.000 (dibayar penuh oleh Agung).
    """
    reset_data()
    st.session_state["daftar_peserta"] = ["Agung", "Budi", "Citra", "Dina"]
    st.session_state["daftar_item"] = [
        {"nama": "Ayam Geprek Sambal Matah", "harga": 25000.0, "penanggung": ["Agung"]},
        {"nama": "Nasi Goreng Kampung", "harga": 28000.0, "penanggung": ["Budi"]},
        {"nama": "Mie Goreng Jawa", "harga": 22000.0, "penanggung": ["Citra"]},
        {"nama": "Soto Ayam Lamongan", "harga": 25000.0, "penanggung": ["Dina"]},
        {
            "nama": "Kentang Goreng Jumbo (Sharing)",
            "harga": 40000.0,
            "penanggung": ["Agung", "Budi", "Citra", "Dina"],
        },
    ]
    # Mengisi nilai widget pembayaran secara langsung lewat key widget-nya
    st.session_state["bayar_Agung"] = 154000.0
    st.session_state["bayar_Budi"] = 0.0
    st.session_state["bayar_Citra"] = 0.0
    st.session_state["bayar_Dina"] = 0.0


def hapus_peserta(nama: str) -> None:
    """Menghapus peserta, membersihkan penanggungnya dari item, dan menghapus input bayarnya."""
    st.session_state["daftar_peserta"] = [p for p in st.session_state["daftar_peserta"] if p != nama]
    for item in st.session_state["daftar_item"]:
        item["penanggung"] = [p for p in item["penanggung"] if p != nama]
    hapus_kunci_bayar(nama)


def hapus_item(idx: int) -> None:
    """Menghapus satu item berdasarkan indeksnya."""
    daftar = st.session_state["daftar_item"]
    if 0 <= idx < len(daftar):
        st.session_state["daftar_item"] = daftar[:idx] + daftar[idx + 1:]
        # Sesuaikan edit_item_idx agar tidak menunjuk ke item yang salah
        edit_idx = st.session_state["edit_item_idx"]
        if edit_idx == idx:
            st.session_state["edit_item_idx"] = None
        elif edit_idx is not None and edit_idx > idx:
            st.session_state["edit_item_idx"] = edit_idx - 1


def mulai_edit_item(idx: int) -> None:
    """Mengaktifkan mode edit untuk item pada indeks tertentu."""
    st.session_state["edit_item_idx"] = idx


def batal_edit_item() -> None:
    """Menutup mode edit tanpa menyimpan perubahan."""
    st.session_state["edit_item_idx"] = None


# =====================================================================
# BAGIAN 2: TAMPILAN HASIL
# =====================================================================
def tampilkan_rincian(hasil_peserta: list[Peserta], daftar_transfer: list[dict], total_bayar_user: float) -> None:
    """Menampilkan tabel ringkasan, metrik, daftar transfer, dan teks salin WhatsApp."""
    st.subheader("📊 Ringkasan Pembagian Tagihan")

    # Menyusun list of dictionary untuk DataFrame pandas
    data_tabel = []
    for p in hasil_peserta:
        if p.saldo > 1:
            status = f"Terima {format_rupiah(p.saldo)}"
        elif p.saldo < -1:
            status = f"Bayar {format_rupiah(abs(p.saldo))}"
        else:
            status = "Lunas"

        data_tabel.append(
            {
                "Nama Peserta": p.nama,
                "Subtotal Item": format_rupiah(p.subtotal_item),
                "Diskon": format_rupiah(-p.diskon) if p.diskon > 0 else "Rp 0",
                "Pajak": format_rupiah(p.pajak),
                "Biaya Layanan": format_rupiah(p.biaya_layanan),
                "Total Tagihan": format_rupiah(p.total_tagihan),
                "Sudah Bayar": format_rupiah(p.sudah_bayar),
                "Status / Saldo": status,
            }
        )

    st.dataframe(pd.DataFrame(data_tabel), use_container_width=True, hide_index=True)

    # Total tagihan akhir dihitung dengan fungsi rekursif jumlah_total()
    total_keseluruhan = jumlah_total([p.total_tagihan for p in hasil_peserta])

    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Total Tagihan Akhir", format_rupiah(total_keseluruhan))
    col_m2.metric("Total Uang Dibayarkan", format_rupiah(total_bayar_user))

    selisih_kas = round(total_bayar_user - total_keseluruhan)
    pas = abs(selisih_kas) <= 5
    col_m3.metric(
        "Selisih Pembayaran",
        format_rupiah(selisih_kas),
        delta="Pas" if pas else ("Kurang Bayar" if selisih_kas < 0 else "Lebih Bayar"),
        delta_color="normal" if pas else "inverse",
    )

    if not pas:
        st.warning(
            f"⚠️ Total uang yang dicatat ({format_rupiah(total_bayar_user)}) berbeda "
            f"{format_rupiah(abs(selisih_kas))} dari total tagihan ({format_rupiah(total_keseluruhan)}). "
            "Periksa kembali nominal pembayaran agar saldo pelunasan akurat."
        )

    st.divider()
    st.subheader("💸 Daftar Transfer Pelunasan Utang")

    if not daftar_transfer:
        st.success("🎉 Semua tagihan sudah lunas atau impas! Tidak ada transfer yang perlu dilakukan.")
        return

    for idx, trf in enumerate(daftar_transfer, start=1):
        st.info(f"**{idx}. {trf['Keterangan']}**")

    # Teks siap salin untuk grup WhatsApp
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


# =====================================================================
# BAGIAN 3: FUNGSI UTAMA (main)
# =====================================================================
def main() -> None:
    inisialisasi_state()

    st.title("💸 SplitKu — Aplikasi Pembagi Tagihan Patungan")
    st.caption("Solusi cepat, adil, dan transparan untuk patungan makan, belanja kelompok, dan kegiatan mahasiswa.")

    # ---------- SIDEBAR: pengaturan dan aksi cepat ----------
    with st.sidebar:
        st.header("⚙️ Pengaturan Tagihan")
        mode_pembagian = st.radio(
            "Mode Pembagian:",
            options=[MODE_ITEM, MODE_RATA],
            help="'Per Item' jika tiap orang memesan menu berbeda. 'Bagi Rata' untuk membagi total sama rata.",
        )

        st.subheader("Komponen Tambahan (%)")
        pajak_persen = st.number_input("Pajak / PB1 (%)", min_value=0.0, max_value=100.0, value=10.0, step=1.0)
        layanan_persen = st.number_input("Biaya Layanan / Service (%)", min_value=0.0, max_value=100.0, value=0.0, step=1.0)
        diskon_persen = st.number_input("Diskon / Promo (%)", min_value=0.0, max_value=100.0, value=0.0, step=1.0)

        st.divider()
        st.subheader("🚀 Aksi Cepat")
        # on_click memanggil fungsi sebelum script dijalankan ulang, sehingga tidak perlu st.rerun()
        st.button("📝 Muat Data Contoh", use_container_width=True, on_click=muat_data_contoh)
        st.button("🗑️ Reset Semua Data", use_container_width=True, on_click=reset_data)

    # ---------- BAGIAN 1 & 2: peserta dan item ----------
    col_kiri, col_kanan = st.columns([1, 1.5], gap="large")

    # --- Kolom kiri: peserta ---
    with col_kiri:
        st.subheader("1️⃣ Daftar Peserta Patungan")
        with st.form("form_tambah_peserta", clear_on_submit=True):
            nama_baru = st.text_input("Nama Peserta", placeholder="Contoh: Rina")
            submit_peserta = st.form_submit_button("➕ Tambah Peserta", use_container_width=True)

        if submit_peserta:
            nama_bersih = (nama_baru or "").strip()
            daftar_sekarang = st.session_state["daftar_peserta"]
            if not nama_bersih:
                st.error("Nama peserta tidak boleh kosong.")
            elif any(p.lower() == nama_bersih.lower() for p in daftar_sekarang):
                st.warning(f"Peserta '{nama_bersih}' sudah terdaftar.")
            else:
                st.session_state["daftar_peserta"] = daftar_sekarang + [nama_bersih]
                st.rerun()

        daftar_peserta = st.session_state["daftar_peserta"]
        if daftar_peserta:
            st.write(f"**Total Peserta ({len(daftar_peserta)} orang):**")
            for idx, nama in enumerate(daftar_peserta):
                c_nama, c_hapus = st.columns([4, 1])
                c_nama.markdown(f"{idx + 1}. **{nama}**")
                c_hapus.button(
                    "❌",
                    key=f"hapus_peserta_{nama}",
                    help=f"Hapus {nama}",
                    on_click=hapus_peserta,
                    args=(nama,),
                )
        else:
            st.info("Belum ada peserta. Tambahkan minimal 2 peserta.")

    # --- Kolom kanan: item tagihan ---
    with col_kanan:
        st.subheader("2️⃣ Input Item Tagihan")
        daftar_peserta = st.session_state["daftar_peserta"]

        with st.form("form_tambah_item", clear_on_submit=True):
            nama_item = st.text_input("Nama Item / Menu", placeholder="Contoh: Ayam Bakar Madu")
            harga_item = st.number_input("Harga Item (Rp)", min_value=0, step=1000, value=0)

            if mode_pembagian == MODE_ITEM:
                penanggung_item = st.multiselect(
                    "Ditanggung Oleh:",
                    options=daftar_peserta,
                    default=daftar_peserta[:1],
                )
            else:
                st.caption("ℹ️ Mode **Bagi Rata** aktif: item otomatis ditanggung seluruh peserta.")
                penanggung_item = list(daftar_peserta)

            submit_item = st.form_submit_button("➕ Tambah Item ke Daftar", use_container_width=True)

        if submit_item:
            nama_item_bersih = (nama_item or "").strip()
            if not daftar_peserta:
                st.error("Tambahkan peserta terlebih dahulu sebelum mengisi item.")
            elif not nama_item_bersih:
                st.error("Nama item tidak boleh kosong.")
            elif harga_item <= 0:
                st.error("Harga item harus lebih dari Rp 0.")
            elif mode_pembagian == MODE_ITEM and not penanggung_item:
                st.error("Pilih minimal 1 peserta yang menanggung item ini.")
            else:
                st.session_state["daftar_item"] = st.session_state["daftar_item"] + [
                    {
                        "nama": nama_item_bersih,
                        "harga": float(harga_item),
                        "penanggung": list(penanggung_item),
                    }
                ]
                st.rerun()

        daftar_item = st.session_state["daftar_item"]
        if daftar_item:
            st.write("**Daftar Item Tercatat:**")
            for idx, item in enumerate(daftar_item):
                # Jika item ini sedang dalam mode EDIT
                if st.session_state["edit_item_idx"] == idx:
                    with st.container(border=True):
                        c_ed1, c_ed2 = st.columns([2, 1])
                        edit_nama = c_ed1.text_input(
                            "Nama Item",
                            value=item["nama"],
                            key=f"edit_nama_{idx}",
                        )
                        edit_harga = c_ed2.number_input(
                            "Harga (Rp)",
                            min_value=0,
                            step=1000,
                            value=int(item["harga"]),
                            key=f"edit_harga_{idx}",
                        )

                        if mode_pembagian == MODE_ITEM:
                            default_valid = [p for p in item["penanggung"] if p in daftar_peserta]
                            edit_penanggung = st.multiselect(
                                "Ditanggung Oleh:",
                                options=daftar_peserta,
                                default=default_valid,
                                key=f"edit_penanggung_{idx}",
                            )
                        else:
                            st.caption("ℹ️ Mode **Bagi Rata** aktif: item otomatis ditanggung seluruh peserta.")
                            edit_penanggung = list(daftar_peserta)

                        c_simpan, c_batal = st.columns(2)
                        if c_simpan.button("💾 Simpan", key=f"simpan_item_{idx}", type="primary", use_container_width=True):
                            edit_nama_bersih = (edit_nama or "").strip()
                            if not edit_nama_bersih:
                                st.error("Nama item tidak boleh kosong.")
                            elif edit_harga <= 0:
                                st.error("Harga item harus lebih dari Rp 0.")
                            elif mode_pembagian == MODE_ITEM and not edit_penanggung:
                                st.error("Pilih minimal 1 peserta yang menanggung item ini.")
                            else:
                                st.session_state["daftar_item"][idx] = {
                                    "nama": edit_nama_bersih,
                                    "harga": float(edit_harga),
                                    "penanggung": list(edit_penanggung),
                                }
                                st.session_state["edit_item_idx"] = None
                                st.rerun()

                        c_batal.button(
                            "Batal",
                            key=f"batal_item_{idx}",
                            use_container_width=True,
                            on_click=batal_edit_item,
                        )
                # Tampilan normal (dengan tombol Edit & Hapus)
                else:
                    c1, c2, c3, c_edit, c_hapus = st.columns([2.8, 1.8, 2.6, 0.9, 0.9])
                    c1.write(f"**{item['nama']}**")
                    c2.write(format_rupiah(item["harga"]))

                    if mode_pembagian == MODE_RATA:
                        c3.caption("Oleh: Semua Peserta")
                    elif item["penanggung"]:
                        c3.caption(f"Oleh: {', '.join(item['penanggung'])}")
                    else:
                        c3.caption("⚠️ Belum ada penanggung")

                    c_edit.button(
                        "✏️",
                        key=f"edit_item_{idx}",
                        help="Edit item",
                        on_click=mulai_edit_item,
                        args=(idx,),
                    )
                    c_hapus.button(
                        "🗑️",
                        key=f"hapus_item_{idx}",
                        help="Hapus item",
                        on_click=hapus_item,
                        args=(idx,),
                    )

            subtotal_sementara = jumlah_total([i["harga"] for i in daftar_item])
            st.markdown(f"**Subtotal Item (Sebelum Pajak/Diskon): {format_rupiah(subtotal_sementara)}**")
        else:
            st.info("Belum ada item tagihan yang dimasukkan.")

    st.divider()

    # ---------- BAGIAN 3: pencatatan pembayaran ----------
    st.subheader("3️⃣ Pencatatan Pembayaran (Siapa Membayar ke Kasir?)")
    pembayaran: dict[str, float] = {}

    daftar_peserta = st.session_state["daftar_peserta"]
    if daftar_peserta:
        cols_bayar = st.columns(min(len(daftar_peserta), 4))
        for idx, nama in enumerate(daftar_peserta):
            with cols_bayar[idx % len(cols_bayar)]:
                # Tanpa parameter value: nilai diatur lewat key (st.session_state['bayar_<nama>'])
                pembayaran[nama] = st.number_input(
                    f"Dibayar {nama} (Rp)",
                    min_value=0.0,
                    step=5000.0,
                    key=f"bayar_{nama}",
                )
    else:
        st.info("Tambahkan peserta untuk mencatat pembayaran.")

    st.divider()

    # ---------- BAGIAN 4: perhitungan dan hasil ----------
    if st.button("🧮 Hitung Pembagian & Pelunasan", type="primary", use_container_width=True):
        # Susun ulang item sesuai mode yang sedang aktif
        items_hitung = [
            {
                "nama": item["nama"],
                "harga": item["harga"],
                "penanggung": list(daftar_peserta) if mode_pembagian == MODE_RATA else list(item["penanggung"]),
            }
            for item in st.session_state["daftar_item"]
        ]

        valid, pesan = validasi_input(
            daftar_peserta,
            items_hitung,
            pajak_persen,
            layanan_persen,
            diskon_persen,
            pembayaran,
        )

        if not valid:
            st.error(f"❌ Validasi Gagal: {pesan}")
        else:
            kelas_tagihan = TagihanBagiRata if mode_pembagian == MODE_RATA else TagihanPerItem
            objek_tagihan = kelas_tagihan(
                nama_peserta_list=daftar_peserta,
                daftar_item=items_hitung,
                pajak_persen=pajak_persen,
                layanan_persen=layanan_persen,
                diskon_persen=diskon_persen,
                pembayaran=pembayaran,
            )

            hasil_peserta = objek_tagihan.hitung_bagian()
            daftar_transfer = objek_tagihan.hitung_pelunasan()
            total_dibayar = jumlah_total(list(pembayaran.values()))

            tampilkan_rincian(hasil_peserta, daftar_transfer, total_dibayar)


if __name__ == "__main__":
    main()