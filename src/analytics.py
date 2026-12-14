"""Metrik berbasis baris penjualan positif. Semua fungsi mengikuti filter input."""
from datetime import date

import pandas as pd


def filter_sales(data: pd.DataFrame, start: date | None = None, end: date | None = None,
                 countries: list[str] | None = None, product: str | None = None) -> pd.DataFrame:
    mask = pd.Series(True, index=data.index)
    if start is not None:
        mask &= data["tanggal"] >= start
    if end is not None:
        mask &= data["tanggal"] <= end
    if countries:
        mask &= data["Country"].isin(countries)
    if product:
        mask &= data["StockCode"] == product
    return data.loc[mask]


def kpis(data: pd.DataFrame) -> dict:
    invoice_values = data.groupby("InvoiceNo")["nilai_baris_gbp"].sum() if not data.empty else pd.Series(dtype="float64")
    return {
        "valid_rows": len(data),
        "invoices": int(data["InvoiceNo"].nunique()),
        "products": int(data["StockCode"].nunique()),
        "customers": int(data["CustomerID"].nunique()),
        "countries": int(data["Country"].nunique()),
        "gross_sales_gbp": float(data["nilai_baris_gbp"].sum()),
        "units": int(data["Quantity"].sum()),
        "average_invoice_gbp": float(invoice_values.mean()) if len(invoice_values) else 0.0,
    }


def monthly_sales(data: pd.DataFrame) -> pd.DataFrame:
    if data.empty:
        return pd.DataFrame(columns=["bulan", "nilai_penjualan_gbp", "jumlah_invoice"])
    return (data.groupby("bulan", as_index=False)
            .agg(nilai_penjualan_gbp=("nilai_baris_gbp", "sum"), jumlah_invoice=("InvoiceNo", "nunique"))
            .sort_values("bulan"))


def product_name_map(data: pd.DataFrame) -> pd.Series:
    """Pilih deskripsi paling sering per kode, dengan urutan alfabet sebagai pemutus seri."""
    if data.empty:
        return pd.Series(dtype="string")
    counts = (data.groupby(["StockCode", "Description"], as_index=False)
              .size()
              .sort_values(["StockCode", "size", "Description"], ascending=[True, False, True]))
    return counts.drop_duplicates("StockCode").set_index("StockCode")["Description"]


def product_summary(data: pd.DataFrame) -> pd.DataFrame:
    if data.empty:
        return pd.DataFrame(columns=["StockCode", "Description", "units", "nilai_penjualan_gbp"])
    names = product_name_map(data)
    table = data.groupby("StockCode", as_index=False).agg(units=("Quantity", "sum"), nilai_penjualan_gbp=("nilai_baris_gbp", "sum"))
    table["Description"] = table["StockCode"].map(names)
    return table[["StockCode", "Description", "units", "nilai_penjualan_gbp"]]


def product_sales(data: pd.DataFrame, sort_by: str = "units", limit: int = 10) -> pd.DataFrame:
    return product_summary(data).sort_values(sort_by, ascending=False).head(limit).reset_index(drop=True)


def country_sales(data: pd.DataFrame) -> pd.DataFrame:
    if data.empty:
        return pd.DataFrame(columns=["Country", "nilai_penjualan_gbp", "jumlah_invoice", "units"])
    return (data.groupby("Country", as_index=False)
            .agg(nilai_penjualan_gbp=("nilai_baris_gbp", "sum"), jumlah_invoice=("InvoiceNo", "nunique"), units=("Quantity", "sum"))
            .sort_values("nilai_penjualan_gbp", ascending=False).reset_index(drop=True))


def quality_export(quality: dict) -> pd.DataFrame:
    rows = [{"kategori": "ringkasan", "metrik": k, "nilai": v} for k, v in quality.items() if isinstance(v, (int, float))]
    for group in ("missing_before", "missing_after", "status_counts"):
        rows.extend({"kategori": group, "metrik": k, "nilai": v} for k, v in quality[group].items())
    return pd.DataFrame(rows)


def to_csv_bytes(data: pd.DataFrame) -> bytes:
    return data.to_csv(index=False).encode("utf-8-sig")
