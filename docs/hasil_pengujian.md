# Hasil Pengujian RetailScope

Tanggal: **14 Desember 2026**. Lingkungan: Windows, Python 3.10.6, Streamlit 1.65.0, Pandas 2.3.3, Plotly 6.9.0, Pytest 8.4.2.

## Hasil otomatis

Perintah:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

**8 tes lulus dalam 38,55 detik** pada pengujian terakhir. Cakupan utama:

| Area | Hasil yang diperiksa |
|---|---|
| Ingestion | Excel fixture terbaca; kolom wajib, file hilang, dan format salah menghasilkan pesan error |
| Cleaning | Pembatalan invoice C, retur kuantitas negatif, harga nol, tanggal tidak valid, kemungkinan duplikasi, dan CustomerID kosong |
| Metrik | `Quantity × UnitPrice`, invoice unik, rata-rata per invoice, unit, pelanggan, negara |
| Filter dan grafik | Periode, negara, produk; agregasi bulanan dan koordinat grafik sesuai data terfilter; kondisi kosong ditangani |
| Ekspor | CSV tren, negara, dan statistik kualitas dapat dibaca kembali dengan kolom/baris yang sesuai |
| Empat halaman | AppTest membuka Overview, Sales, Data Quality, dan 5V tanpa exception; jumlah grafik dan tombol ekspor diperiksa |
| Interaksi UI | Filter tanggal dan negara, filter StockCode, kondisi kosong, dan tombol reset mengubah lalu memulihkan KPI |
| Cache | Navigasi/filter tidak memanggil loader ulang; artefak diterima hanya jika hash Excel dan CSV cocok |
| Dataset asli | Hash dan struktur XLSX valid; metrik dari CSV terproses cocok dengan ringkasan Pandas dan audit independen |

`scripts/process_data.py` juga selesai: **541.909** baris mentah, **530.104** baris penjualan positif, dan pemeriksaan silang dengan audit workbook **cocok**. Berkas `data/processed/ringkasan.json`, `penjualan_valid.csv.gz`, dan `docs/hasil_analisis.md` dihasilkan ulang dari data aktual.

## Performa terukur

Pada mesin ini, proses awal yang dijalankan pengguna mencatat baca Excel **91,24 detik** dan cleaning **7,57 detik**. Proses ulang saat tes lain berjalan bersamaan mencatat baca Excel **480,49 detik** dan cleaning **4,13 detik**; inilah nilai yang tersimpan dalam `ringkasan.json` terbaru. Pembacaan dan validasi artefak setelahnya terukur **2,34 detik**. Interaksi filter negara di Sales Analytics melalui AppTest terukur sekitar **0,72 detik**. Perbedaan waktu Excel menunjukkan pengaruh beban mesin; angka ini bukan janji performa di komputer lain.

Streamlit dijalankan lokal dan melaporkan URL `http://localhost:8501`. AppTest memastikan keempat halaman dapat dieksekusi. Screenshot Chrome headless diperiksa pada keempat halaman dengan viewport **1440 × 900** dan Overview pada **390 × 844**. Penyesuaian ruang atas judul dan format tanggal `DD/MM/YYYY` diverifikasi secara visual; KPI, filter, grafik tren, produk, negara, grafik kualitas, sidebar, dan tata letak ponsel terbaca tanpa tumpang tindih pada area yang tertangkap. Screenshot pemeriksaan disimpan lokal di `data/processed/` dan tidak disertakan ke Git.

## Menjalankan ulang

```powershell
.\.venv\Scripts\python.exe scripts\process_data.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Jika Excel diganti, jalankan `process_data.py` sebelum menguji ulang agar artefak dan draf hasil sesuai dengan file baru.
