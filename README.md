# RetailScope

**Implementasi Konsep Big Data melalui Dashboard Analisis Data Penjualan E-Commerce**  
Project UAS Data Raya dan Pemrograman · Ilmu Komputer 2025, Universitas Negeri Jakarta.

RetailScope adalah prototipe dashboard analitik batch berbasis Streamlit. Aplikasi membaca dataset transaksi nyata **Online Retail** dari UCI, mengaudit kualitasnya, memisahkan penjualan positif dari pembatalan/retur, lalu menyajikan ringkasan, eksplorasi, dan kaitannya dengan konsep Big Data 5V. Ini bukan marketplace atau sistem Big Data produksi.

## Instalasi dari awal di Windows

Prasyarat: Python 3.10+ dan koneksi internet untuk memasang paket. Setelah `git clone`, buka PowerShell di folder `RetailScope` dan jalankan:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\download_data.py
.\.venv\Scripts\python.exe scripts\process_data.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Buka **http://localhost:8501** di Chrome setelah Streamlit menampilkan URL lokal. Tidak perlu aktivasi virtual environment karena setiap perintah memakai Python di `.venv`. Untuk menjalankan ulang, cukup jalankan perintah Streamlit terakhir. Hentikan server dengan `Ctrl+C` di terminal.

### Dataset setelah clone

Repository Git berisi **kode, dokumentasi, dan ringkasan audit kecil**. Berkas Excel asli (23.715.344 byte) dan CSV hasil proses tidak dimasukkan ke Git agar repository tetap ringan dan tidak menyimpan dua salinan data. Setiap anggota mengunduh dataset dari [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail) dengan `scripts\download_data.py`, lalu menjalankan `scripts\process_data.py` untuk membuat `data/processed/penjualan_valid.csv.gz` dan `ringkasan.json` secara lokal.

Jika unduhan otomatis gagal, buka halaman UCI tersebut, pilih **Download**, ekstrak ZIP, lalu salin **Online Retail.xlsx** ke `data/raw/Online Retail.xlsx`. Untuk pengumpulan kelompok lewat Google Drive, sertakan file Excel asli secara terpisah beserta source code dan draf laporan; anggota cukup menaruhnya pada path yang sama. Jangan mengganti dataset dengan sampel tes. Sumber, DOI, dan lisensinya ada di bagian akhir README ini.

Setelah data tersedia, `process_data.py` memvalidasi kolom, menghitung kualitas dan metrik, membandingkan angka utama dengan `data/processed/audit_workbook.json` bila hash Excel sama, lalu membuat hasil analisis aktual. Jika data sumber berubah, jalankan ulang skrip tersebut sebelum memakai dashboard atau laporan.

`python scripts\audit_workbook.py` adalah audit independen opsional dengan pustaka bawaan Python. Audit ini membaca seluruh Excel dan dapat memakan waktu lebih lama; dashboard tetap menggunakan pipeline Pandas.

## Halaman

1. **Overview Dashboard** — KPI, tren bulanan, produk/negara teratas, ringkasan kualitas, insight hasil hitungan; filter tanggal dan negara serta reset.
2. **Sales Analytics** — filter tanggal, negara, dan StockCode; grafik penjualan, invoice unik, top produk, negara; tabel dan unduhan CSV.
3. **Data Quality & Processing** — ukuran dan tipe data, missing value, kemungkinan duplikasi, alasan pengecualian, retur/pembatalan, preview, durasi proses, dan ekspor statistik.
4. **Big Data 5V Analysis** — bukti implementasi Volume, Velocity, Variety, Veracity, Value dan keterbatasannya.

Semua nilai mata uang adalah **GBP**. Metrik penjualan merupakan **nilai penjualan bruto** pada baris dengan Quantity > 0, UnitPrice > 0, invoice bukan pembatalan, dan kolom wajib valid. Retur dipisahkan, tidak dikurangkan dari angka bruto. Dataset tidak memuat biaya sehingga tidak ada perhitungan laba.

## Struktur kode

| Lokasi | Tanggung jawab |
|---|---|
| `app.py` | Konfigurasi Streamlit, navigasi, cache pipeline berdasarkan ukuran dan waktu perubahan file |
| `src/data_loader.py` | Membaca Excel dan memvalidasi 8 kolom |
| `src/preprocessing.py` | Audit missing/duplikasi, konversi tipe, klasifikasi baris, atribut waktu |
| `src/cache_store.py` | Memvalidasi hash dan membaca artefak proses untuk pembukaan aplikasi yang cepat |
| `src/analytics.py` | Filter, KPI, agregasi, CSV |
| `src/visualization.py` | Grafik Plotly |
| `src/reporting.py` | Menghasilkan dokumen hasil numerik aktual |
| `components/ui.py` | Gaya dan elemen UI bersama |
| `views/` | Empat halaman aplikasi |
| `scripts/download_data.py` | Unduhan ZIP dari URL resmi UCI |
| `scripts/process_data.py` | Pipeline mandiri; membuat `data/processed/ringkasan.json`, CSV gzip, dan `docs/hasil_analisis.md` |
| `scripts/audit_workbook.py` | Audit XLSX independen tanpa paket pihak ketiga untuk pemeriksaan silang angka utama |
| `tests/` | Pengujian fixture kecil dan smoke test aplikasi dengan dataset asli |

Jika artefak hasil proses valid, aplikasi membuka CSV terkompresi dan **tidak membaca ulang seluruh Excel**. Hash Excel dan CSV diperiksa sebelum dipakai; perubahan atau kerusakan membuat aplikasi kembali membaca Excel asli. Hasilnya disimpan dalam `st.cache_resource` selama proses Streamlit berjalan, sehingga navigasi dan filter tidak mengulang pembacaan berkas. Perubahan pada artefak juga membatalkan cache agar hasil baru dipakai. Dashboard hanya menampilkan agregat dan beberapa baris preview. Pembukaan artefak terukur sekitar 2,34 detik pada mesin pengujian; waktu baca Excel penuh bervariasi sesuai beban mesin dan dicatat pada [hasil analisis aktual](docs/hasil_analisis.md).

## Pengujian

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

`test_app_smoke.py` membuka keempat halaman saat dataset asli tersedia dan memeriksa filter, reset, grafik, tombol ekspor, serta cache navigasi. Tes lain memeriksa nilai baris, invoice unik, retur/pembatalan, CustomerID kosong, kondisi kosong, CSV, validasi file, integritas Excel, dan invalidasi artefak. Status tes yang benar-benar dijalankan tercatat di [docs/hasil_pengujian.md](docs/hasil_pengujian.md).

## Sumber dataset dan lisensi

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. DOI: [10.24432/C5BW33](https://doi.org/10.24432/C5BW33). Dataset berlisensi [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Sumber resmi: [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online%2Bretail). Penggunaan dan adaptasi mensyaratkan atribusi kepada pembuatnya.

Panduan metodologi, metrik, dan demonstrasi ada di [docs/draf_laporan.md](docs/draf_laporan.md); status tes yang benar-benar dijalankan ada di [docs/hasil_pengujian.md](docs/hasil_pengujian.md). Draf laporan ini **bukan format resmi dosen**.
