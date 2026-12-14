"""Analisis rinci dengan filter, grafik, tabel, dan ekspor."""
import streamlit as st

from components.ui import empty_state, header, section
from src.analytics import country_sales, filter_sales, kpis, monthly_sales, product_name_map, product_summary, to_csv_bytes
from src.visualization import country_chart, invoice_chart, product_chart, trend_chart


def render(result, metadata):
    data = result.sales
    header("02 / Eksplorasi", "Sales Analytics", "Telusuri perubahan penjualan, transaksi, produk, dan wilayah dengan filter yang saling terhubung.")
    if data.empty:
        empty_state()
        return
    first, last = data["tanggal"].min(), data["tanggal"].max()
    if st.button("Atur ulang filter", key="reset_sales"):
        st.session_state["sa_start"], st.session_state["sa_end"] = first, last
        st.session_state["sa_country"], st.session_state["sa_product"] = [], None
        st.rerun()
    names = product_name_map(data)
    options = [None] + sorted(data["StockCode"].dropna().unique().tolist())
    with st.container(border=True):
        st.markdown("**Filter analisis**")
        a, b, c = st.columns([1, 1, 2])
        with a:
            start = st.date_input("Dari tanggal", first, min_value=first, max_value=last, format="DD/MM/YYYY", key="sa_start")
        with b:
            end = st.date_input("Sampai tanggal", last, min_value=first, max_value=last, format="DD/MM/YYYY", key="sa_end")
        with c:
            countries = st.multiselect("Negara", sorted(data["Country"].unique()), key="sa_country", placeholder="Semua negara")
        product = st.selectbox("Produk", options, format_func=lambda code: "Semua produk" if code is None else f"{code} · {names[code]}", key="sa_product")
    if start > end:
        st.warning("Tanggal awal harus mendahului tanggal akhir.")
        return
    filtered = filter_sales(data, start, end, countries, product)
    st.caption(f"Seluruh KPI, grafik, dan tabel di halaman ini mengikuti filter · {len(filtered):,} baris")
    if filtered.empty:
        empty_state()
        return
    metric = kpis(filtered)
    a, b, c, d = st.columns(4)
    a.metric("Penjualan bruto", f"£{metric['gross_sales_gbp']:,.2f}")
    b.metric("Invoice unik", f"{metric['invoices']:,}")
    c.metric("Unit terjual", f"{metric['units']:,}")
    d.metric("Rata-rata / invoice", f"£{metric['average_invoice_gbp']:,.2f}")
    monthly = monthly_sales(filtered)
    products = product_summary(filtered)
    quantity = products.sort_values("units", ascending=False).head(10).reset_index(drop=True)
    value = products.sort_values("nilai_penjualan_gbp", ascending=False).head(10).reset_index(drop=True)
    countries_table = country_sales(filtered)
    l, r = st.columns(2, gap="large")
    with l:
        section("Penjualan bulanan")
        st.plotly_chart(trend_chart(monthly), width="stretch", key="sa_trend")
    with r:
        section("Jumlah transaksi bulanan", "Invoice unik per bulan; satu invoice lintas bulan dihitung pada bulan terkait.")
        st.plotly_chart(invoice_chart(monthly), width="stretch", key="sa_invoices")
    l, r = st.columns(2, gap="large")
    with l:
        section("Top 10 kode menurut unit", "StockCode sumber, termasuk kode nonbarang.")
        st.plotly_chart(product_chart(quantity), width="stretch", key="sa_quantity")
    with r:
        section("Top 10 kode menurut nilai", "Nilai penjualan bruto dalam GBP.")
        st.plotly_chart(product_chart(value, "nilai_penjualan_gbp"), width="stretch", key="sa_value")
    section("Penjualan antarnegara")
    st.plotly_chart(country_chart(countries_table), width="stretch", key="sa_countries")
    tab1, tab2, tab3 = st.tabs(["Tren bulanan", "Produk", "Negara"])
    with tab1:
        st.dataframe(monthly, hide_index=True, width="stretch")
        st.download_button("Unduh tren bulanan (CSV)", to_csv_bytes(monthly), "retailscope_tren_bulanan.csv", "text/csv")
    with tab2:
        st.dataframe(value, hide_index=True, width="stretch")
        st.download_button("Unduh top produk (CSV)", to_csv_bytes(value), "retailscope_top_produk.csv", "text/csv")
    with tab3:
        st.dataframe(countries_table, hide_index=True, width="stretch")
        st.download_button("Unduh data negara (CSV)", to_csv_bytes(countries_table), "retailscope_negara.csv", "text/csv")
