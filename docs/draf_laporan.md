# Draf Bahan Laporan UAS — RetailScope

> Ini bahan isi laporan. Struktur dan format akhir perlu disesuaikan dengan template resmi dosen setelah tersedia. Nama anggota, tanggal, dan hasil proses pada komputer kelompok perlu dilengkapi berdasarkan fakta.

## 1. Judul dan tujuan

**Implementasi Konsep Big Data melalui Dashboard Analisis Data Penjualan E-Commerce.** RetailScope bertujuan mengubah data transaksi menjadi informasi tentang tren, produk, wilayah, dan kualitas data, serta memberi contoh penerapan Volume, Velocity, Variety, Veracity, dan Value secara jujur dalam prototipe batch.

## 2. Latar belakang

Data transaksi baris per item sulit dibaca langsung untuk keputusan bisnis. Satu invoice dapat mempunyai beberapa baris, sementara pembatalan, retur, CustomerID kosong, dan kemungkinan duplikasi dapat mengubah makna agregat. Dashboard menggabungkan validasi, cleaning, perhitungan, dan visualisasi agar hasil lebih mudah ditelusuri.

## 3. Dasar teori

Big Data sering dijelaskan melalui lima karakteristik: **Volume** (jumlah data), **Velocity** (kecepatan data mengalir atau perlu diproses), **Variety** (ragam sumber/tipe), **Veracity** (keandalan data), dan **Value** (manfaat informasi). [IBM](https://www.ibm.com/think/topics/big-data) menjelaskan kerangka 5V; [NIST](https://www.nist.gov/publications/nist-big-data-interoperability-framework-volume-1-big-data-definitions-version-2) membahas definisi Big Data dan kebutuhan arsitektur skalabel. RetailScope menggunakan kerangka tersebut sebagai cara menganalisis dataset, **bukan** klaim bahwa satu file Excel di satu komputer sudah menjadi sistem Big Data produksi.

## 4. Dataset

Sumber: Chen, D. (2015), [*Online Retail*, UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/352/online%2Bretail), [DOI 10.24432/C5BW33](https://doi.org/10.24432/C5BW33). Lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); atribusi wajib dipertahankan. UCI menyebut 541.909 baris data transaksi, periode 1 Desember 2010–9 Desember 2011, dengan 8 kolom: InvoiceNo, StockCode, Description, Quantity, InvoiceDate, UnitPrice, CustomerID, Country. UCI menyatakan invoice yang diawali huruf `C` menandakan pembatalan. File yang disertakan di `data/raw` cocok dengan struktur dan jumlah baris tersebut; ukurannya diukur aplikasi dari berkas aktual.

## 5. Arsitektur dan alur

```text
Online Retail.xlsx (UCI)
    ↓ baca + validasi skema
DataFrame mentah → audit missing / duplikasi / tipe
    ↓ konversi tanggal & angka, klasifikasi status
Baris penjualan positif + baris dikecualikan
    ↓ transformasi nilai baris dan atribut waktu
CSV gzip + ringkasan JSON (hash sumber dan artefak)
    ↓ validasi artefak / cache Streamlit
Agregasi metrik → grafik Plotly / tabel / CSV → 4 halaman Streamlit
```

`app.py` mengelola halaman dan cache. `src/data_loader.py` menangani input, `src/preprocessing.py` menangani kualitas dan transformasi, `src/analytics.py` menghitung metrik, `src/visualization.py` membentuk grafik, `src/cache_store.py` memvalidasi dan membuka artefak proses, dan `views/` menampilkan antarmuka. `scripts/process_data.py` menghasilkan ringkasan JSON, data penjualan positif terkompresi, dan berkas hasil analisis aktual.

## 6. Metodologi cleaning

1. Catat jumlah baris/kolom, ukuran file, tipe, missing value, dan baris identik mentah.
2. Konversi tanggal dan angka dengan `errors="coerce"` sehingga input rusak menjadi missing yang dapat diaudit.
3. Beri **satu alasan utama per baris** dalam urutan: identitas transaksi/produk hilang, tanggal tidak valid, angka tidak valid, invoice berawalan `C`, kuantitas negatif, kuantitas nol, harga tidak positif. Urutan membuat status saling eksklusif; penanda invoice C dan kuantitas negatif juga dihitung terpisah karena dapat tumpang tindih.
4. Penjualan positif adalah sisa baris dengan invoice/produk/tanggal valid, Quantity > 0, UnitPrice > 0, dan invoice bukan pembatalan. Baris lain disimpan terpisah sebagai hasil klasifikasi, bukan dihapus diam-diam.
5. CustomerID kosong **tetap masuk** analisis nilai penjualan, unit, dan invoice. Ia tidak masuk jumlah pelanggan teridentifikasi. Description kosong diberi label `Tanpa deskripsi`; Country kosong diberi label `Tidak diketahui` agar nilai tetap tercatat.
6. Baris identik hanya dilaporkan sebagai **kemungkinan** duplikasi. Tidak dihapus otomatis karena tanpa identitas baris sumber, dua baris identik dapat mewakili dua unit/entri sah. Jika sebenarnya salah catat, total bruto bisa terlalu tinggi; ini keterbatasan yang perlu disebutkan.

## 7. Definisi metrik

| Metrik | Definisi |
|---|---|
| Nilai baris GBP | `Quantity × UnitPrice` pada tiap baris penjualan positif |
| Penjualan bruto GBP | Jumlah nilai baris positif; **belum dikurangi retur**, diskon tak tercatat, maupun biaya |
| Unit terjual | Jumlah Quantity pada baris penjualan positif |
| Invoice unik | `nunique(InvoiceNo)` pada himpunan hasil filter, bukan jumlah baris |
| Rata-rata nilai invoice | Penjualan bruto / invoice unik pada himpunan hasil filter |
| Produk unik | `nunique(StockCode)` |
| Pelanggan teridentifikasi | `nunique(CustomerID)` tanpa missing |
| Negara | `nunique(Country)` setelah missing diberi label `Tidak diketahui` |
| Tren bulanan | Jumlah nilai baris dan invoice unik per bulan kalender dari baris terfilter |
| Top produk | Agregasi per StockCode, diurutkan menurut unit atau penjualan bruto; nama memakai deskripsi yang paling sering untuk kode tersebut |

Jumlah invoice bulanan bisa dijumlahkan untuk gambaran aktivitas per bulan, tetapi totalnya tidak selalu identik dengan invoice unik keseluruhan jika invoice yang sama muncul di lebih dari satu bulan. Dataset tidak memuat biaya, jadi **laba/keuntungan tidak dihitung**.

## 8. Fitur dan hubungan dengan 5V

| Karakteristik | Bukti dalam RetailScope | Batasan |
|---|---|---|
| Volume | Baris dan ukuran file aktual, pembacaan ter-cache, agregasi tanpa merender semua baris | Satu komputer dan satu file Excel |
| Velocity | Durasi baca dan proses diukur; filter interaktif atas data dalam memori | Data historis, batch; tidak ada streaming real-time |
| Variety | Teks, kategori, angka, dan tanggal dari 8 atribut | Satu sumber terstruktur; belum multimodal |
| Veracity | Audit missing, kemungkinan duplikasi, pembatalan, retur, validasi tipe, aturan cleaning | Tidak dapat memastikan apakah setiap baris identik benar-benar salah |
| Value | Tren bulanan, produk/negara teratas, metrik invoice dan unit | Temuan deskriptif, bukan prediksi atau kausalitas |

## 9. Hasil analisis aktual

Pipeline Pandas dan audit independen terhadap workbook asli telah menghasilkan angka aktual yang cocok. Hasil utama, kualitas data, dan durasi proses tersedia di [hasil_analisis.md](hasil_analisis.md); data audit berada di `data/processed/audit_workbook.json`. `python scripts/process_data.py` menulis ulang dokumen hasil dari dataset yang dipakai. Sertakan screenshot dashboard saat menyusun laporan final dan jangan mengisi hasil berdasarkan perkiraan.

## 10. Pengujian

Perintah: `python -m pytest -q`. Fixture sintetis kecil dipisahkan di `tests/` dan dipakai hanya untuk memeriksa aturan. Tes memeriksa hasil perkalian nilai baris, invoice unik, status pembatalan/retur, CustomerID kosong, filter, agregasi, koordinat grafik, ekspor CSV, input rusak, dan kondisi tanpa data. Smoke test membuka empat halaman dengan file UCI asli. Pengujian terakhir menghasilkan **8 tes lulus**; rincian lingkungan dan batas pemeriksaan visual ada di [hasil_pengujian.md](hasil_pengujian.md).

## 11. Keterbatasan

Pemrosesan satu file Excel historis menggunakan Pandas di memori; belum ada penyimpanan terdistribusi, stream real-time, pipeline terjadwal, atau prediksi. Penjualan bruto mengecualikan retur dan pembatalan sehingga bukan penjualan neto. Ketidakkonsistenan deskripsi produk diringkas berdasarkan modus dan kemungkinan duplikasi tetap ada. Beberapa StockCode mewakili ongkos kirim, bukan barang fisik, sehingga ranking item harus diinterpretasikan sesuai kode sumber. Negara berasal langsung dari Country pada sumber. Hasil bergantung pada isi file dan aturan cleaning di atas.

## 12. Kesimpulan sementara

RetailScope menerapkan ingestion, audit kualitas, cleaning terdokumentasi, transformasi, agregasi, dan visualisasi untuk menunjukkan relevansi 5V pada data transaksi. Kesimpulan numerik akhir harus diambil dari hasil proses aktual di `docs/hasil_analisis.md` dan dibahas sesuai batasan metrik.

## 13. Panduan demonstrasi ke dosen

1. Tunjukkan sumber UCI, atribusi, dan jumlah baris mentah di **Data Quality & Processing**.
2. Jelaskan status pembatalan/retur, CustomerID kosong, dan keputusan mempertahankan kemungkinan duplikasi.
3. Buka **Overview Dashboard** untuk KPI, tren, dan insight otomatis. Ubah negara/periode lalu tekan reset.
4. Buka **Sales Analytics**, filter satu negara dan produk, tunjukkan KPI/grafik/tabel berubah, lalu unduh CSV.
5. Buka **Big Data 5V Analysis** untuk menunjukkan bukti dan batasan setiap V. Tekankan data historis diproses batch dan nilai yang ditampilkan bukan laba.
6. Jelaskan file `src/` sebagai pipeline, `views/` sebagai halaman, dan perintah `pytest` untuk validasi.

## Referensi

- Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
- National Institute of Standards and Technology. (2018). *NIST Big Data Interoperability Framework: Volume 1, Big Data Definitions (Version 2).* https://doi.org/10.6028/NIST.SP.1500-1r1
- IBM. *What is Big Data?* https://www.ibm.com/think/topics/big-data
