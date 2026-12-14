"""Ringkasan performa pada seluruh penjualan atau subset terfilter."""
import streamlit as st

from components.ui import empty_state, header, insight, section
from src.analytics import country_sales, filter_sales, kpis, monthly_sales, product_sales
from src.visualization import country_chart, product_chart, trend_chart
from src.utils import format_month


def render(result, metadata):
    data, quality = result.sales, result.quality
    header("01 / Ringkasan", "Overview Dashboard", "Gambaran penjualan bruto, produk, wilayah, dan kualitas data Online Retail.")
    if data.empty:
        empty_state()
        return
    first, last = data["tanggal"].min(), data["tanggal"].max()
    if st.button("Atur ulang filter", key="reset_overview"):
        st.session_state["ov_start"], st.session_state["ov_end"], st.session_state["ov_country"] = first, last, []
        st.rerun()
    with st.container(border=True):
        st.markdown("**Filter analisis**")
        a, b, c = st.columns([1, 1, 2])
        with a:
            start = st.date_input("Dari tanggal", value=first, min_value=first, max_value=last, format="DD/MM/YYYY", key="ov_start")
        with b:
            end = st.date_input("Sampai tanggal", value=last, min_value=first, max_value=last, format="DD/MM/YYYY", key="ov_end")
        with c:
            countries = st.multiselect("Negara", sorted(data["Country"].unique()), key="ov_country", placeholder="Semua negara")
    if start > end:
        st.warning("Tanggal awal harus mendahului tanggal akhir.")
        return
    filtered = filter_sales(data, start, end, countries)
    st.caption(f"KPI dan grafik di bawah mengikuti filter · {len(filtered):,} dari {len(data):,} baris penjualan valid")
    if filtered.empty:
        empty_state()
        return
    metrics = kpis(filtered)
    top = st.columns(4)
    top[0].metric("Penjualan bruto", f"£{metrics['gross_sales_gbp']:,.2f}")
    top[1].metric("Invoice unik", f"{metrics['invoices']:,}")
    top[2].metric("Unit terjual", f"{metrics['units']:,}")
    top[3].metric("Rata-rata / invoice", f"£{metrics['average_invoice_gbp']:,.2f}")
    low = st.columns(4)
    low[0].metric("Baris penjualan", f"{metrics['valid_rows']:,}")
    low[1].metric("Produk unik", f"{metrics['products']:,}")
    low[2].metric("Pelanggan teridentifikasi", f"{metrics['customers']:,}")
    low[3].metric("Negara", f"{metrics['countries']:,}")

    monthly = monthly_sales(filtered)
    countries_table = country_sales(filtered)
    products = product_sales(filtered, "nilai_penjualan_gbp")
    if not monthly.empty:
        best = monthly.loc[monthly["nilai_penjualan_gbp"].idxmax()]
        insight(f"Bulan dengan penjualan bruto tertinggi dalam filter: {format_month(best['bulan'])} (£{best['nilai_penjualan_gbp']:,.2f}). "
                f"Negara teratas: {countries_table.iloc[0]['Country']} (£{countries_table.iloc[0]['nilai_penjualan_gbp']:,.2f}).")
    section("Tren penjualan", "Penjumlahan nilai baris positif per bulan; bulan parsial tetap ditampilkan.")
    st.plotly_chart(trend_chart(monthly), width="stretch", key="ov_trend")
    left, right = st.columns(2, gap="large")
    with left:
        section("Produk / kode bernilai tertinggi", "10 StockCode menurut nilai bruto; kode nonbarang seperti ongkos kirim juga tercakup.")
        st.plotly_chart(product_chart(products, "nilai_penjualan_gbp"), width="stretch", key="ov_products")
    with right:
        section("Negara teratas", "10 negara menurut nilai penjualan bruto.")
        st.plotly_chart(country_chart(countries_table), width="stretch", key="ov_countries")
    section("Kualitas dataset keseluruhan")
    q1, q2, q3 = st.columns(3)
    q1.metric("Baris mentah", f"{quality['raw_rows']:,}")
    q2.metric("Baris dikecualikan", f"{quality['excluded_rows']:,}")
    q3.metric("Kemungkinan duplikasi", f"{quality['possible_duplicates']:,}")
    st.caption("Tiga angka kualitas ini selalu mencakup seluruh dataset, tidak mengikuti filter di atas.")
