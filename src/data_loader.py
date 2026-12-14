"""Ingestion dan validasi berkas Online Retail asli."""
from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = (
    "InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate",
    "UnitPrice", "CustomerID", "Country",
)
DEFAULT_DATASET = Path(__file__).resolve().parents[1] / "data" / "raw" / "Online Retail.xlsx"


class DatasetError(ValueError):
    """Berkas input tidak dapat digunakan sebagai dataset Online Retail."""


def read_dataset(path: Path = DEFAULT_DATASET) -> pd.DataFrame:
    path = Path(path)
    if not path.is_file():
        raise DatasetError(
            f"Dataset tidak ditemukan: {path}. Jalankan python scripts/download_data.py "
            "atau simpan Online Retail.xlsx dari UCI di data/raw/."
        )
    if path.suffix.lower() != ".xlsx":
        raise DatasetError("Format dataset harus .xlsx (Online Retail.xlsx dari UCI).")
    try:
        frame = pd.read_excel(path, engine="openpyxl", dtype={"InvoiceNo": "string", "StockCode": "string", "CustomerID": "string"})
    except Exception as exc:
        raise DatasetError(f"Gagal membaca berkas Excel: {exc}") from exc
    missing = set(REQUIRED_COLUMNS) - set(frame.columns)
    if missing:
        raise DatasetError(f"Kolom wajib tidak tersedia: {', '.join(sorted(missing))}")
    if frame.empty:
        raise DatasetError("Dataset kosong.")
    return frame.loc[:, list(REQUIRED_COLUMNS)].copy()


def source_metadata(path: Path, frame: pd.DataFrame) -> dict:
    return {
        "file_name": Path(path).name,
        "file_size_bytes": Path(path).stat().st_size,
        "raw_rows": len(frame),
        "raw_columns": len(frame.columns),
        "raw_dtypes": {column: str(dtype) for column, dtype in frame.dtypes.items()},
    }
