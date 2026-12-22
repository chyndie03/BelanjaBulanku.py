import streamlit as st
from datetime import date
import json
import os

st.set_page_config(
    page_title="BelanjaBulanKu",
    page_icon="🛒",
    layout="wide"
)

# File penyimpanan
FILE_DATA = "data_belanja.json"


def baca_data():
    if os.path.exists(FILE_DATA):
        with open(FILE_DATA, "r", encoding="utf-8") as file:
            return json.load(file)

    return {
        "belanja": [],
        "jadwal": [],
        "id_barang": 1
    }


def simpan_data():
    data_simpan = {
        "belanja": st.session_state.belanja,
        "jadwal": st.session_state.jadwal,
        "id_barang": st.session_state.id_barang
    }

    with open(FILE_DATA, "w", encoding="utf-8") as file:
        json.dump(data_simpan, file, indent=4, ensure_ascii=False)


# Membaca data saat aplikasi dibuka
if "data_dimuat" not in st.session_state:
    data_awal = baca_data()

    st.session_state.belanja = data_awal["belanja"]
    st.session_state.jadwal = data_awal["jadwal"]
    st.session_state.id_barang = data_awal["id_barang"]
    st.session_state.data_dimuat = True


# Penyimpanan sementara
for kunci, awal in {
    "belanja": [],
    "jadwal": [],
    "id_barang": 1
}.items():
    st.session_state.setdefault(kunci, awal)

DAFTAR_KATEGORI = [
    "Sembako & Dapur",
    "Alat Mandi & Cuci",
    "Makanan & Minuman",
    "Lainnya"
]

data = st.session_state.belanja


# Fungsi estimasi
def hitung_estimasi(data):
    total = 0

    for barang in data:
        total += barang["harga"] * barang["jumlah"]

    return total


# Menu sidebar
with st.sidebar:
    st.title("🛒 BelanjaBulanKu")
    st.caption("Menu Navigasi")
    st.divider()

    menu = st.radio(
        "Pilih Menu:",
        [
            "🏠 Beranda",
            "📝 Daftar Belanja",
            "📁 Kategori Belanja",
            "📅 Jadwal Belanja"
        ]
    )


# Header
st.title("🛒 BelanjaBulanKu")
st.caption("Aplikasi Pencatat Kebutuhan dan Jadwal Belanja Bulanan")
st.divider()


# Menu 1: Beranda
if menu == "🏠 Beranda":
    st.subheader("Ringkasan Belanja Bulan Ini")
    st.write("Pantau status belanjaanmu agar tidak ada kebutuhan yang terlewat.")

    total = len(data)
    sudah = sum(b["status"] for b in data)
    estimasi_biaya = hitung_estimasi(data)

    ringkasan = [
        ("Total Item", f"{total} Barang"),
        ("Sudah Dibeli", f"{sudah} Barang"),
        ("Belum Dibeli", f"{total - sudah} Barang"),
        ("Estimasi Total", f"Rp {estimasi_biaya:,}")
    ]

    for kolom, (label, nilai) in zip(st.columns(4), ringkasan):
        kolom.metric(label, nilai)

    st.divider()
    st.subheader("Daftar Kebutuhan Saat Ini")

    if total > 0:
        with st.container(border=True):
            for b in data:
                col_a, col_b, col_c = st.columns([3, 2, 2])

                col_a.write(f"**{b['nama']}** ({b['jumlah']} pcs)")
                col_b.write(f"Kategori: {b['kategori']}")

                col_c.write(
                    "✅ Sudah Dibeli" if b["status"] else "⏳ Belum Dibeli"
                )
    else:
        st.info("Belum ada daftar belanja. Silakan tambah barang di menu 'Daftar Belanja'.")


# Menu 2: Daftar Belanja
elif menu == "📝 Daftar Belanja":
    st.subheader("Kelola Daftar Belanja")

    with st.expander("➕ Tambah Barang Baru", expanded=True):
        with st.form("form_tambah_barang", clear_on_submit=True):
            col1, col2 = st.columns(2)

            nama_barang = col1.text_input(
                "Nama Barang",
                placeholder="Contoh: Beras 5kg"
            )

            kategori_barang = col1.selectbox("Kategori", DAFTAR_KATEGORI)

            jumlah_barang = col2.number_input(
                "Jumlah (pcs/pack)",
                min_value=1,
                value=1,
                step=1
            )

            harga_barang = col2.number_input(
                "Perkiraan Harga Satuan (Rp)",
                min_value=0,
                value=10000,
                step=1000
            )

            if st.form_submit_button("Simpan ke Daftar"):
                if nama_barang.strip() != "":
                    data.append({
                        "id": st.session_state.id_barang,
                        "nama": nama_barang,
                        "kategori": kategori_barang,
                        "jumlah": jumlah_barang,
                        "harga": harga_barang,
                        "status": False
                    })

                    st.session_state.id_barang += 1
                    simpan_data()

                    st.success(f"Berhasil menambahkan '{nama_barang}'!")
                else:
                    st.warning("Nama barang tidak boleh kosong!")

    st.divider()
    st.subheader("Ceklis & Hapus Barang")

    if len(data) > 0:
        for i, item in enumerate(data):
            with st.container(border=True):
                c1, c2, c3, c4 = st.columns([3, 2, 2, 1])

                item["status"] = c1.checkbox(
                    f"{item['nama']} ({item['jumlah']}x)",
                    value=item["status"],
                    key=f"cek_{item['id']}"
                )

                simpan_data()

                c2.write(f"📁 {item['kategori']}")
                c3.write(f"Rp {item['harga'] * item['jumlah']:,}")

                if c4.button("Hapus", key=f"hapus_{item['id']}"):
                    data.pop(i)
                    simpan_data()
                    st.rerun()
    else:
        st.info("Daftar belanja masih kosong.")


# Menu 3: Kategori Belanja
elif menu == "📁 Kategori Belanja":
    st.subheader("Filter Berdasarkan Kategori")

    pilih_kategori = st.selectbox(
        "Pilih kategori yang ingin ditampilkan:",
        DAFTAR_KATEGORI,
        key="filter_kat"
    )

    st.write(f"Menampilkan barang untuk kategori **{pilih_kategori}**:")

    cocok = [b for b in data if b["kategori"] == pilih_kategori]

    with st.container(border=True):
        for b in cocok:
            tanda = "✅" if b["status"] else "⬜"

            st.write(
                f"{tanda} **{b['nama']}** — "
                f"Jumlah: {b['jumlah']} | "
                f"Estimasi: Rp {b['harga'] * b['jumlah']:,}"
            )

        if not cocok:
            st.write("Tidak ada barang di kategori ini.")


# Menu 4: Jadwal Belanja
elif menu == "📅 Jadwal Belanja":
    st.subheader("Jadwal & Pengingat Belanja")

    col_kiri, col_kanan = st.columns([1, 2])

    with col_kiri:
        with st.container(border=True):
            st.write("**Buat Jadwal Baru**")

            tgl_belanja = st.date_input(
                "Tanggal Belanja",
                min_value=date.today()
            )

            tempat_belanja = st.text_input(
                "Tempat / Toko",
                placeholder="Contoh: Supermarket / Pasar"
            )

            catatan = st.text_area(
                "Catatan Tambahan",
                placeholder="Contoh: Jangan lupa bawa tas belanja"
            )

            if st.button("Tambah Jadwal"):
                if tempat_belanja.strip() != "":
                    st.session_state.jadwal.append({
                        "tanggal": str(tgl_belanja),
                        "tempat": tempat_belanja,
                        "catatan": catatan
                    })

                    simpan_data()
                    st.success("Jadwal tersimpan!")
                else:
                    st.warning("Nama tempat harus diisi.")

    with col_kanan:
        st.write("**Daftar Jadwal Mendatang**")

        if len(st.session_state.jadwal) > 0:
            for idx, j in enumerate(st.session_state.jadwal):
                with st.container(border=True):
                    col_info, col_aksi = st.columns([4, 1])

                    col_info.write(
                        f"📅 **Tanggal:** {j['tanggal']} | "
                        f"📍 **Lokasi:** {j['tempat']}"
                    )

                    if j["catatan"] != "":
                        col_info.caption(f"Catatan: {j['catatan']}")

                    if col_aksi.button("Selesai", key=f"del_jadwal_{idx}"):
                        st.session_state.jadwal.pop(idx)
                        simpan_data()
                        st.rerun()
        else:
            st.info("Belum ada jadwal belanja yang dibuat.")