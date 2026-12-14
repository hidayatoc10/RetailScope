# Hasil Analisis Aktual RetailScope

Dokumen ini dihasilkan dari `scripts/process_data.py` dan dataset `Online Retail.xlsx`. SHA-256 sumber: `43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d`. Hasil Pandas telah dicocokkan dengan `data/processed/audit_workbook.json` untuk berkas yang sama.

## Skala dan kualitas data

| Metrik | Hasil |
|---|---:|
| Baris mentah | 541.909 |
| Kolom mentah | 8 |
| Ukuran berkas | 23.715.344 byte |
| Baris penjualan positif | 530.104 |
| Baris dikecualikan | 11.805 |
| Kemungkinan duplikasi mentah, tetap dipertahankan | 5.268 |
| Kemungkinan duplikasi setelah klasifikasi | 5.226 |
| Penjualan valid dengan CustomerID kosong | 132.220 |
| Penanda invoice pembatalan C | 9.288 |
| Baris dengan kuantitas negatif, termasuk invoice C | 10.624 |

### Missing value

| Kolom | Mentah | Pada penjualan valid |
|---|---:|---:|
| InvoiceNo | 0 | 0 |
| StockCode | 0 | 0 |
| Description | 1.454 | 0 |
| Quantity | 0 | 0 |
| InvoiceDate | 0 | 0 |
| UnitPrice | 0 | 0 |
| CustomerID | 135.080 | 132.220 |
| Country | 0 | 0 |

### Status pengolahan

| Status utama | Baris |
|---|---:|
| penjualan valid | 530.104 |
| invoice pembatalan | 9.288 |
| kuantitas negatif retur | 1.336 |
| harga tidak positif | 1.181 |

Status utama saling eksklusif menurut urutan aturan cleaning. Penanda invoice C dan kuantitas negatif dapat tumpang tindih.

## Metrik penjualan bruto

| Metrik | Hasil |
|---|---:|
| Invoice unik | 19.960 |
| StockCode unik | 3.922 |
| Pelanggan teridentifikasi | 4.338 |
| Negara | 38 |
| Penjualan bruto | £10.666.684,54 |
| Unit terjual | 5.588.376 |
| Rata-rata nilai per invoice | £534,40 |

## Temuan deskriptif

- Bulan dengan penjualan bruto tertinggi: **November 2011**, £1.509.496,33.
- Negara dengan nilai tertinggi: **United Kingdom**, £9.025.222,08.
- StockCode dengan nilai tertinggi: **DOT — DOTCOM POSTAGE**, £206.248,77. Beberapa StockCode adalah biaya pengiriman atau item nonbarang; ranking ini harus dibaca sesuai deskripsi sumber.

Nilai di atas adalah jumlah `Quantity × UnitPrice` dari baris penjualan positif. Retur dan pembatalan tidak dikurangkan, sehingga angka tersebut **bukan penjualan neto atau laba**. Kemungkinan duplikasi tidak dihapus otomatis. Uraian metodologi ada di `docs/draf_laporan.md`.

Pembacaan Excel saat pemrosesan: **480.49 detik**. Cleaning dan transformasi: **4.13 detik**. Waktu membuka aplikasi dari artefak hasil proses ditampilkan secara terpisah di halaman Data Quality.

Sumber: Chen, D. (2015), [Online Retail — UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online%2Bretail), DOI [10.24432/C5BW33](https://doi.org/10.24432/C5BW33), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
