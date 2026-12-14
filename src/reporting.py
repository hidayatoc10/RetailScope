"""Draf hasil numerik yang diturunkan dari artefak, tanpa angka ketik manual."""
import pandas as pd

from src.analytics import country_sales, monthly_sales, product_sales
from src.utils import format_month


def _integer(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _money(value: float) -> str:
    return "£" + f"{value:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")


def render_results(summary: dict, sales: pd.DataFrame) -> str:
    source, quality, metric = summary["source"], summary["quality"], summary["metrics"]
    monthly = monthly_sales(sales)
    top_month = monthly.loc[monthly["nilai_penjualan_gbp"].idxmax()]
    top_product = product_sales(sales, "nilai_penjualan_gbp", 1).iloc[0]
    top_country = country_sales(sales).iloc[0]
    missing = "\n".join(f"| {column} | {_integer(count)} | {_integer(quality['missing_after'][column])} |"
                        for column, count in quality["missing_before"].items())
    statuses = "\n".join(f"| {status.replace('_', ' ')} | {_integer(count)} |"
                         for status, count in quality["status_counts"].items())
    audit_text = ("Hasil Pandas telah dicocokkan dengan `data/processed/audit_workbook.json` untuk berkas yang sama."
                  if summary.get("audit_matched") else
                  "Audit independen perlu dijalankan ulang jika berkas sumber berbeda dari hash audit yang tersedia.")
    return f"""# Hasil Analisis Aktual RetailScope

Dokumen ini dihasilkan dari `scripts/process_data.py` dan dataset `{source['file_name']}`. SHA-256 sumber: `{source['sha256']}`. {audit_text}

## Skala dan kualitas data

| Metrik | Hasil |
|---|---:|
| Baris mentah | {_integer(quality['raw_rows'])} |
| Kolom mentah | {_integer(source['raw_columns'])} |
| Ukuran berkas | {_integer(source['file_size_bytes'])} byte |
| Baris penjualan positif | {_integer(quality['valid_rows'])} |
| Baris dikecualikan | {_integer(quality['excluded_rows'])} |
| Kemungkinan duplikasi mentah, tetap dipertahankan | {_integer(quality['possible_duplicates'])} |
| Kemungkinan duplikasi setelah klasifikasi | {_integer(quality['possible_duplicates_after'])} |
| Penjualan valid dengan CustomerID kosong | {_integer(quality['missing_customer_valid_sales'])} |
| Penanda invoice pembatalan C | {_integer(quality['cancellation_marker_rows'])} |
| Baris dengan kuantitas negatif, termasuk invoice C | {_integer(quality['negative_quantity_rows'])} |

### Missing value

| Kolom | Mentah | Pada penjualan valid |
|---|---:|---:|
{missing}

### Status pengolahan

| Status utama | Baris |
|---|---:|
{statuses}

Status utama saling eksklusif menurut urutan aturan cleaning. Penanda invoice C dan kuantitas negatif dapat tumpang tindih.

## Metrik penjualan bruto

| Metrik | Hasil |
|---|---:|
| Invoice unik | {_integer(metric['invoices'])} |
| StockCode unik | {_integer(metric['products'])} |
| Pelanggan teridentifikasi | {_integer(metric['customers'])} |
| Negara | {_integer(metric['countries'])} |
| Penjualan bruto | {_money(metric['gross_sales_gbp'])} |
| Unit terjual | {_integer(metric['units'])} |
| Rata-rata nilai per invoice | {_money(metric['average_invoice_gbp'])} |

## Temuan deskriptif

- Bulan dengan penjualan bruto tertinggi: **{format_month(top_month['bulan'])}**, {_money(top_month['nilai_penjualan_gbp'])}.
- Negara dengan nilai tertinggi: **{top_country['Country']}**, {_money(top_country['nilai_penjualan_gbp'])}.
- StockCode dengan nilai tertinggi: **{top_product['StockCode']} — {top_product['Description']}**, {_money(top_product['nilai_penjualan_gbp'])}. Beberapa StockCode adalah biaya pengiriman atau item nonbarang; ranking ini harus dibaca sesuai deskripsi sumber.

Nilai di atas adalah jumlah `Quantity × UnitPrice` dari baris penjualan positif. Retur dan pembatalan tidak dikurangkan, sehingga angka tersebut **bukan penjualan neto atau laba**. Kemungkinan duplikasi tidak dihapus otomatis. Uraian metodologi ada di `docs/draf_laporan.md`.

Pembacaan Excel saat pemrosesan: **{source['load_seconds']:.2f} detik**. Cleaning dan transformasi: **{summary['processing_seconds']:.2f} detik**. Waktu membuka aplikasi dari artefak hasil proses ditampilkan secara terpisah di halaman Data Quality.

Sumber: Chen, D. (2015), [Online Retail — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online%2Bretail), DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
"""
