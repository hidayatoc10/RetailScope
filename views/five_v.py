"""Pemetaan bukti implementasi ke karakteristik Big Data 5V."""
import pandas as pd
import streamlit as st

from components.ui import card, header, insight, section
from src.analytics import country_sales, kpis, monthly_sales, product_sales
from src.utils import format_month


def render(result, metadata):
    data, q = result.sales, result.quality
    header("04 / Konteks akademis", "Big Data 5V Analysis", "Hubungan karakteristik Big Data dengan bukti konkret dari dataset dan pipeline RetailScope.")
    insight("RetailScope adalah prototipe analitik batch pada satu komputer. Dataset ratusan ribu baris membantu mempraktikkan 5V, tetapi bukan bukti infrastruktur Big Data berskala industri.")
    metrics = kpis(data)
    monthly = monthly_sales(data)
    country = country_sales(data)
    products = product_sales(data, "nilai_penjualan_gbp", 1)
    section("01 — Volume")
    card("Skala data yang diproses", f"{q['raw_rows']:,} baris awal dalam {metadata['file_size_bytes']/1024/1024:,.1f} MiB file Excel. "
         f"Pipeline batch menghasilkan {q['valid_rows']:,} baris penjualan positif. Aplikasi membuka artefak tervalidasi saat tersedia dan memakai cache untuk interaksi.")
    section("02 — Velocity")
    card("Pemrosesan batch historis", f"Data mencakup transaksi historis, bukan stream real-time. "
         f"Pembacaan Excel terukur {metadata['load_seconds']:.2f} detik dan cleaning/transformasi {result.duration_seconds:.2f} detik pada mesin ini. "
         "Filter dan grafik dihitung ulang dari data yang sudah ada di memori.")
    section("03 — Variety")
    card("Ragam atribut dalam data terstruktur", "Delapan kolom memuat identitas/kategori (InvoiceNo, StockCode, CustomerID, Country), "
         "teks (Description), angka (Quantity, UnitPrice), dan waktu (InvoiceDate). "
         "Sumber tetap satu file Excel terstruktur, sehingga keragaman formatnya terbatas.")
    st.dataframe(pd.DataFrame({"kolom": list(metadata["raw_dtypes"].keys()), "tipe_saat_baca": list(metadata["raw_dtypes"].values())}), hide_index=True, width="stretch")
    section("04 — Veracity")
    card("Kualitas dan ketertelusuran", f"{q['excluded_rows']:,} baris dikecualikan dari metrik penjualan positif; "
         f"{q['possible_duplicates']:,} kemungkinan duplikasi dilaporkan tanpa dihapus; "
         f"{q['missing_customer_valid_sales']:,} penjualan valid dengan CustomerID kosong dipertahankan. "
         "Setiap pengecualian memiliki alasan utama yang dapat diaudit di halaman Data Quality.")
    section("05 — Value")
    if data.empty:
        card("Informasi untuk keputusan", "Belum ada penjualan valid untuk dihitung.")
    else:
        top_month = monthly.loc[monthly["nilai_penjualan_gbp"].idxmax()]
        card("Hasil yang dapat digunakan", f"Penjualan bruto £{metrics['gross_sales_gbp']:,.2f} dari {metrics['invoices']:,} invoice unik. "
             f"Bulan tertinggi {format_month(top_month['bulan'])}; negara dengan nilai tertinggi {country.iloc[0]['Country']}; "
             f"StockCode tertinggi berdasarkan nilai adalah {products.iloc[0]['Description']} ({products.iloc[0]['StockCode']}). "
             "Informasi ini dapat membantu prioritas produk, wilayah, dan perencanaan persediaan; bukan perhitungan laba.")
    st.caption("Semua angka di halaman ini mengacu pada keseluruhan dataset, tanpa filter pengguna.")
