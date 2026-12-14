"""Aturan cleaning yang eksklusif dan dapat diaudit."""
from dataclasses import dataclass
import time

import numpy as np
import pandas as pd


@dataclass
class ProcessingResult:
    sales: pd.DataFrame
    excluded: pd.DataFrame
    quality: dict
    duration_seconds: float


def process_data(raw: pd.DataFrame) -> ProcessingResult:
    start = time.perf_counter()
    data = raw.copy()
    missing_before = {col: int(data[col].isna().sum()) for col in raw.columns}
    duplicates = int(data.duplicated().sum())

    for col in ("InvoiceNo", "StockCode", "Description", "Country", "CustomerID"):
        data[col] = data[col].astype("string").str.strip()
        data[col] = data[col].replace("", pd.NA)
    data["Quantity"] = pd.to_numeric(data["Quantity"], errors="coerce")
    data["UnitPrice"] = pd.to_numeric(data["UnitPrice"], errors="coerce")
    data["InvoiceDate"] = pd.to_datetime(data["InvoiceDate"], errors="coerce")

    # Satu alasan utama per baris; urutan ini mencegah penghitungan ganda.
    reason = pd.Series("penjualan_valid", index=data.index, dtype="string")
    def assign(mask: pd.Series, label: str) -> None:
        reason.loc[(reason == "penjualan_valid") & mask.fillna(False)] = label

    assign(data["InvoiceNo"].isna() | data["StockCode"].isna(), "identitas_transaksi_hilang")
    assign(data["InvoiceDate"].isna(), "tanggal_tidak_valid")
    assign(data["Quantity"].isna() | data["UnitPrice"].isna() |
           ~np.isfinite(data["Quantity"]) | ~np.isfinite(data["UnitPrice"]), "angka_tidak_valid")
    cancellation = data["InvoiceNo"].str.upper().str.startswith("C").fillna(False)
    assign(cancellation, "invoice_pembatalan")
    assign(data["Quantity"] < 0, "kuantitas_negatif_retur")
    assign(data["Quantity"] == 0, "kuantitas_nol")
    assign(data["UnitPrice"] <= 0, "harga_tidak_positif")
    data["status_pengolahan"] = reason
    data["nilai_baris_gbp"] = data["Quantity"] * data["UnitPrice"]
    data["Country"] = data["Country"].fillna("Tidak diketahui")
    data["Description"] = data["Description"].fillna("Tanpa deskripsi")

    sales = data.loc[data["status_pengolahan"] == "penjualan_valid"].copy()
    sales["tanggal"] = sales["InvoiceDate"].dt.date
    sales["bulan"] = sales["InvoiceDate"].dt.to_period("M").dt.to_timestamp()
    sales["tahun"] = sales["InvoiceDate"].dt.year
    sales["hari_minggu"] = sales["InvoiceDate"].dt.day_name()
    excluded = data.loc[data["status_pengolahan"] != "penjualan_valid"].copy()
    counts = {str(k): int(v) for k, v in data["status_pengolahan"].value_counts().items()}
    quality = {
        "raw_rows": len(raw), "valid_rows": len(sales), "excluded_rows": len(excluded),
        "missing_before": missing_before,
        "missing_after": {col: int(sales[col].isna().sum()) for col in raw.columns},
        "possible_duplicates": duplicates,
        "possible_duplicates_after": int(sales.duplicated(subset=list(raw.columns)).sum()),
        "status_counts": counts,
        "cancellation_marker_rows": int(cancellation.sum()),
        "negative_quantity_rows": int((data["Quantity"] < 0).sum()),
        "missing_customer_valid_sales": int(sales["CustomerID"].isna().sum()),
        "raw_preview": raw.head(8), "clean_preview": sales.head(8),
    }
    return ProcessingResult(sales, excluded, quality, time.perf_counter() - start)
