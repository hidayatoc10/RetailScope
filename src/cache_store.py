"""Artefak lokal untuk membuka dashboard tanpa membaca ulang seluruh Excel."""
import hashlib
import json
from pathlib import Path
import time

import pandas as pd

from src.analytics import kpis
from src.preprocessing import ProcessingResult

SCHEMA_VERSION = 1
CSV_NAME = "penjualan_valid.csv.gz"
SUMMARY_NAME = "ringkasan.json"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_prepared(raw_path: Path, output_dir: Path, result: ProcessingResult, metadata: dict,
                  audit_matched: bool = False) -> dict:
    """Simpan hasil proses; JSON terakhir ditulis agar artefak parsial tidak dipakai."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / CSV_NAME
    temp_csv = output_dir / (CSV_NAME + ".tmp")
    result.sales.to_csv(temp_csv, index=False, compression="gzip")
    temp_csv.replace(csv_path)
    source = dict(metadata)
    source["sha256"] = file_sha256(raw_path)
    quality = {key: value for key, value in result.quality.items() if key not in ("raw_preview", "clean_preview")}
    summary = {
        "schema_version": SCHEMA_VERSION,
        "source": source,
        "processed": {"file_name": CSV_NAME, "sha256": file_sha256(csv_path), "rows": len(result.sales)},
        "quality": quality,
        "raw_preview": json.loads(result.quality["raw_preview"].to_json(orient="records", date_format="iso")),
        "metrics": kpis(result.sales),
        "audit_matched": audit_matched,
        "processing_seconds": result.duration_seconds,
    }
    temp_summary = output_dir / (SUMMARY_NAME + ".tmp")
    temp_summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    temp_summary.replace(output_dir / SUMMARY_NAME)
    return summary


def read_prepared(raw_path: Path, output_dir: Path) -> tuple[ProcessingResult, dict] | None:
    """Kembalikan None bila artefak hilang, kedaluwarsa, atau rusak."""
    start = time.perf_counter()
    raw_path, output_dir = Path(raw_path), Path(output_dir)
    csv_path, summary_path = output_dir / CSV_NAME, output_dir / SUMMARY_NAME
    if not csv_path.is_file() or not summary_path.is_file():
        return None
    try:
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        if summary["schema_version"] != SCHEMA_VERSION:
            return None
        if summary["source"]["sha256"] != file_sha256(raw_path):
            return None
        if summary["processed"]["sha256"] != file_sha256(csv_path):
            return None
        sales = pd.read_csv(
            csv_path, compression="gzip", keep_default_na=False,
            na_values={"CustomerID": [""]},
            dtype={key: "string" for key in ("InvoiceNo", "StockCode", "Description", "CustomerID", "Country", "status_pengolahan", "hari_minggu")},
            parse_dates=["InvoiceDate", "bulan"],
        )
        sales["tanggal"] = pd.to_datetime(sales["tanggal"], errors="raise").dt.date
        if len(sales) != summary["processed"]["rows"] or len(sales) != summary["quality"]["valid_rows"]:
            return None
        if abs(float(sales["nilai_baris_gbp"].sum()) - summary["metrics"]["gross_sales_gbp"]) > 0.01:
            return None
        quality = dict(summary["quality"])
        quality["raw_preview"] = pd.DataFrame(summary["raw_preview"])
        quality["clean_preview"] = sales.head(8)
        metadata = dict(summary["source"])
        metadata["startup_seconds"] = time.perf_counter() - start
        metadata["load_mode"] = "processed"
        return ProcessingResult(sales, pd.DataFrame(), quality, summary["processing_seconds"]), metadata
    except (OSError, ValueError, KeyError, TypeError):
        return None
