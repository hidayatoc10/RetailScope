"""Audit independen XLSX dengan pustaka bawaan saat paket analitik belum tersedia.

Skrip ini memverifikasi file sumber dan angka utama. Dashboard tetap menggunakan
pipeline Pandas di src/; cocokkan ringkasan kedua jalur saat dependensi tersedia.
"""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
import time
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "data" / "raw" / "Online Retail.xlsx"
OUTPUT = ROOT / "data" / "processed" / "audit_workbook.json"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
COLUMNS = ("InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country")


def shared_strings(archive):
    values = []
    with archive.open("xl/sharedStrings.xml") as stream:
        iterator = ET.iterparse(stream, events=("start", "end"))
        _, root = next(iterator)
        for event, elem in iterator:
            if event == "end" and elem.tag == NS + "si":
                values.append("".join(t.text or "" for t in elem.iter(NS + "t")))
                root.clear()
    return values


def rows(archive, strings):
    with archive.open("xl/worksheets/sheet1.xml") as stream:
        iterator = ET.iterparse(stream, events=("start", "end"))
        _, root = next(iterator)
        for event, elem in iterator:
            if event == "end" and elem.tag == NS + "row":
                values = [None] * 8
                for cell in elem.findall(NS + "c"):
                    index = ord(cell.attrib["r"][0]) - ord("A")
                    if index >= 8:
                        continue
                    value = cell.findtext(NS + "v")
                    if value is not None and cell.attrib.get("t") == "s":
                        value = strings[int(value)]
                    values[index] = value
                yield tuple(values)
                root.clear()


def audit():
    start = time.perf_counter()
    missing = Counter()
    status = Counter()
    seen_rows = set()
    duplicate_count = 0
    marker_c = negative_qty = missing_customer_valid = 0
    invoice_value = defaultdict(float)
    product_value = defaultdict(float)
    product_units = defaultdict(float)
    product_names = defaultdict(Counter)
    country_value = defaultdict(float)
    monthly_value = defaultdict(float)
    customers = set()
    min_date = max_date = None
    raw_rows = 0
    with ZipFile(PATH) as archive:
        strings = shared_strings(archive)
        stream = rows(archive, strings)
        header = next(stream)
        if header != COLUMNS:
            raise ValueError(f"Header workbook berbeda: {header}")
        for row in stream:
            raw_rows += 1
            for col, value in zip(COLUMNS, row):
                if value is None or not value.strip():
                    missing[col] += 1
            if row in seen_rows:
                duplicate_count += 1
            else:
                seen_rows.add(row)
            invoice, stock, description, qty_raw, date_raw, price_raw, customer, country = row
            invoice = invoice.strip() if invoice else ""
            stock = stock.strip() if stock else ""
            country = country.strip() if country else "Tidak diketahui"
            if invoice.upper().startswith("C"):
                marker_c += 1
            try:
                qty = float(qty_raw)
                if qty < 0:
                    negative_qty += 1
            except (TypeError, ValueError):
                qty = math.nan
            try:
                price = float(price_raw)
            except (TypeError, ValueError):
                price = math.nan
            try:
                invoice_date = datetime(1899, 12, 30) + timedelta(days=float(date_raw))
            except (TypeError, ValueError, OverflowError):
                invoice_date = None
            if not invoice or not stock:
                label = "identitas_transaksi_hilang"
            elif invoice_date is None:
                label = "tanggal_tidak_valid"
            elif not math.isfinite(qty) or not math.isfinite(price):
                label = "angka_tidak_valid"
            elif invoice.upper().startswith("C"):
                label = "invoice_pembatalan"
            elif qty < 0:
                label = "kuantitas_negatif_retur"
            elif qty == 0:
                label = "kuantitas_nol"
            elif price <= 0:
                label = "harga_tidak_positif"
            else:
                label = "penjualan_valid"
            status[label] += 1
            if label != "penjualan_valid":
                continue
            if not customer:
                missing_customer_valid += 1
            else:
                customers.add(customer.strip())
            value = qty * price
            invoice_value[invoice] += value
            product_value[stock] += value
            product_units[stock] += qty
            product_names[stock][description or "Tanpa deskripsi"] += 1
            country_value[country] += value
            monthly_value[invoice_date.strftime("%Y-%m")] += value
            if min_date is None or invoice_date < min_date:
                min_date = invoice_date
            if max_date is None or invoice_date > max_date:
                max_date = invoice_date
    gross = sum(invoice_value.values())
    top_stock = max(product_value, key=product_value.get)
    top_country = max(country_value, key=country_value.get)
    top_month = max(monthly_value, key=monthly_value.get)
    hasher = hashlib.sha256()
    with PATH.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    digest = hasher.hexdigest()
    result = {
        "file": str(PATH.name), "sha256": digest, "size_bytes": PATH.stat().st_size,
        "raw_rows": raw_rows, "raw_columns": len(COLUMNS), "missing": dict(missing),
        "possible_duplicates": duplicate_count, "status_counts": dict(status),
        "cancellation_marker_rows": marker_c, "negative_quantity_rows": negative_qty,
        "missing_customer_valid_sales": missing_customer_valid,
        "valid_rows": status["penjualan_valid"], "excluded_rows": raw_rows - status["penjualan_valid"],
        "invoices": len(invoice_value), "products": len(product_value), "customers": len(customers),
        "countries": len(country_value), "gross_sales_gbp": round(gross, 2),
        "units": int(sum(product_units.values())),
        "average_invoice_gbp": round(gross / len(invoice_value), 2),
        "first_valid_date": min_date.isoformat(), "last_valid_date": max_date.isoformat(),
        "top_month": top_month, "top_month_gbp": round(monthly_value[top_month], 2),
        "top_product_code": top_stock,
        "top_product_description": product_names[top_stock].most_common(1)[0][0],
        "top_product_gbp": round(product_value[top_stock], 2),
        "top_country": top_country, "top_country_gbp": round(country_value[top_country], 2),
        "audit_seconds": round(time.perf_counter() - start, 2),
    }
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    audit()
