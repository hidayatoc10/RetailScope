"""Audit kualitas dan keputusan pengolahan untuk seluruh dataset."""
import pandas as pd
import streamlit as st

from components.ui import card, header, section
from src.analytics import quality_export, to_csv_bytes
from src.visualization import quality_chart


REASONS = {
    "identitas_transaksi_hilang": "InvoiceNo atau StockCode kosong; baris tidak dapat dihubungkan ke transaksi/produk.",
    "tanggal_tidak_valid": "Tanggal kosong atau gagal diparse; baris tidak dapat dianalisis menurut waktu.",
    "angka_tidak_valid": "Quantity atau UnitPrice kosong, bukan angka, atau tidak hingga.",
    "invoice_pembatalan": "InvoiceNo diawali C; pembatalan dikeluarkan dari penjualan bruto.",
    "kuantitas_negatif_retur": "Kuantitas negatif tanpa penanda C; dipisah sebagai kemungkinan retur.",
    "kuantitas_nol": "Tidak ada unit terjual.",
    "harga_tidak_positif": "Harga nol/negatif bukan penjualan positif menurut definisi metrik.",
}


def render(result, metadata):
    q = result.quality
    header("03 / Transparansi", "Data Quality & Processing", "Audit data sumber, aturan cleaning, dan jejak perubahan sebelum analisis.")
    st.info("Angka di halaman ini berlaku untuk **seluruh dataset**, tanpa mengikuti filter di halaman penjualan.")
    a, b, c, d = st.columns(4)
    a.metric("Baris awal", f"{q['raw_rows']:,}")
    b.metric("Baris penjualan valid", f"{q['valid_rows']:,}")
    c.metric("Dikecualikan", f"{q['excluded_rows']:,}")
    d.metric("Ukuran file", f"{metadata['file_size_bytes']/1024/1024:,.1f} MiB")
    st.caption(f"Berkas: {metadata['file_name']} · {metadata['raw_columns']} kolom mentah")
    st.plotly_chart(quality_chart(q["raw_rows"], q["valid_rows"], q["excluded_rows"]), width="stretch", key="quality_flow")
    section("Sumber dan waktu pengolahan")
    card("Dataset resmi UCI", "Online Retail · Daqing Chen (2015) · DOI: 10.24432/C5BW33 · lisensi CC BY 4.0.")
    st.link_button("Buka halaman dataset UCI", "https://archive.ics.uci.edu/dataset/352/online%2Bretail")
    t1, t2, t3 = st.columns(3)
    t1.metric("Baca Excel saat pemrosesan", f"{metadata['load_seconds']:.2f} detik")
    t2.metric("Cleaning dan transformasi", f"{result.duration_seconds:.2f} detik")
    t3.metric("Pembukaan saat ini", f"{metadata['startup_seconds']:.2f} detik")
    st.caption("Sumber pembukaan: artefak hasil proses" if metadata["load_mode"] == "processed" else "Sumber pembukaan: Excel asli")
    section("Alur data")
    st.code("Excel UCI  →  validasi 8 kolom  →  audit missing/duplikasi  →  konversi tipe  →  klasifikasi baris  →  penjualan positif  →  agregasi & grafik", language=None)
    section("Kolom dan tipe data mentah")
    st.dataframe(pd.DataFrame([{"kolom": k, "tipe_mentah": v} for k, v in metadata["raw_dtypes"].items()]), hide_index=True, width="stretch")
    l, r = st.columns(2)
    with l:
        section("Missing value sebelum")
        st.dataframe(pd.DataFrame([{"kolom": k, "baris_kosong": v} for k, v in q["missing_before"].items()]), hide_index=True, width="stretch")
    with r:
        section("Missing value pada penjualan valid")
        st.dataframe(pd.DataFrame([{"kolom": k, "baris_kosong": v} for k, v in q["missing_after"].items()]), hide_index=True, width="stretch")
    section("Status dan keputusan baris")
    reasons = pd.DataFrame([{"status": k.replace("_", " ").capitalize(), "jumlah_baris": v,
                             "keputusan": REASONS.get(k, "Masuk analisis penjualan bruto.")} for k, v in q["status_counts"].items()])
    st.dataframe(reasons, hide_index=True, width="stretch")
    st.caption("Alasan utama saling eksklusif sesuai urutan validasi. Jumlah invoice berawalan C dan kuantitas negatif di bawah adalah hitungan penanda yang dapat saling tumpang tindih.")
    a, b, c = st.columns(3)
    a.metric("Penanda invoice C", f"{q['cancellation_marker_rows']:,}")
    b.metric("Kuantitas negatif", f"{q['negative_quantity_rows']:,}")
    c.metric("CustomerID kosong, tetap valid", f"{q['missing_customer_valid_sales']:,}")
    st.warning(f"{q['possible_duplicates']:,} baris mentah identik terdeteksi sebagai kemungkinan duplikasi. Baris tersebut tidak dihapus otomatis karena bisa mewakili item yang sah; total penjualan dapat terpengaruh bila sumber memang memuat duplikasi pencatatan.")
    st.caption(f"Kemungkinan duplikasi di antara baris penjualan valid setelah klasifikasi: {q['possible_duplicates_after']:,}. Baris tetap dipertahankan.")
    st.caption("Baris dengan deskripsi kosong diberi label 'Tanpa deskripsi'; negara kosong diberi label 'Tidak diketahui'. CustomerID kosong tetap masuk penjualan, tetapi tidak menambah jumlah pelanggan teridentifikasi.")
    section("Preview data")
    before, after = st.tabs(["Sebelum cleaning", "Sesudah cleaning"])
    with before:
        st.dataframe(q["raw_preview"], hide_index=True, width="stretch")
    with after:
        st.dataframe(q["clean_preview"], hide_index=True, width="stretch")
    st.download_button("Unduh statistik kualitas (CSV)", to_csv_bytes(quality_export(q)), "retailscope_kualitas_data.csv", "text/csv")
