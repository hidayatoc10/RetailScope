"""Jalankan pipeline secara mandiri dan tulis artefak analisis terverifikasi."""
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.analytics import kpis  # noqa: E402
from src.cache_store import file_sha256, save_prepared  # noqa: E402
from src.data_loader import DEFAULT_DATASET, read_dataset, source_metadata  # noqa: E402
from src.preprocessing import process_data  # noqa: E402
from src.reporting import render_results  # noqa: E402


def main():
    start = time.perf_counter()
    raw = read_dataset(DEFAULT_DATASET)
    load_seconds = time.perf_counter() - start
    metadata = source_metadata(DEFAULT_DATASET, raw)
    metadata["load_seconds"] = load_seconds
    result = process_data(raw)
    audit_matched = False
    audit_path = ROOT / "data" / "processed" / "audit_workbook.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        if audit.get("sha256") == file_sha256(DEFAULT_DATASET):
            check = kpis(result.sales)
            expected = {"raw_rows": len(raw), "valid_rows": len(result.sales),
                        "invoices": check["invoices"], "products": check["products"],
                        "customers": check["customers"], "countries": check["countries"],
                        "units": check["units"],
                        "possible_duplicates": result.quality["possible_duplicates"],
                        "missing_customer_valid_sales": result.quality["missing_customer_valid_sales"],
                        "cancellation_marker_rows": result.quality["cancellation_marker_rows"],
                        "negative_quantity_rows": result.quality["negative_quantity_rows"]}
            mismatches = {key: (value, audit.get(key)) for key, value in expected.items() if value != audit.get(key)}
            if abs(check["gross_sales_gbp"] - audit["gross_sales_gbp"]) > 0.01:
                mismatches["gross_sales_gbp"] = (check["gross_sales_gbp"], audit["gross_sales_gbp"])
            if mismatches:
                raise RuntimeError(f"Hasil Pandas berbeda dari audit workbook untuk file yang sama: {mismatches}")
            audit_matched = True
            print("Pemeriksaan silang terhadap audit workbook: cocok.")
    output = ROOT / "data" / "processed"
    summary = save_prepared(DEFAULT_DATASET, output, result, metadata, audit_matched=audit_matched)
    quality = summary["quality"]
    (ROOT / "docs" / "hasil_analisis.md").write_text(render_results(summary, result.sales), encoding="utf-8")
    print(f"Selesai. {quality['raw_rows']:,} baris mentah, {quality['valid_rows']:,} baris penjualan valid.")
    print(f"Artefak: {output / 'ringkasan.json'}, {output / 'penjualan_valid.csv.gz'}, docs/hasil_analisis.md")


if __name__ == "__main__":
    main()
