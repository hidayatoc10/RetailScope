"""Integrasi hasil Pandas/CSV/Plotly terhadap berkas asli yang sudah diproses."""
from io import BytesIO
import json
from pathlib import Path

import pandas as pd
import pytest

from src.analytics import country_sales, kpis, monthly_sales, quality_export, to_csv_bytes
from src.cache_store import read_prepared
from src.data_loader import DEFAULT_DATASET
from src.visualization import country_chart, trend_chart

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"


@pytest.mark.skipif(not (PROCESSED / "ringkasan.json").exists() or not (PROCESSED / "audit_workbook.json").exists(),
                    reason="Jalankan scripts/process_data.py dan siapkan audit workbook terlebih dahulu")
def test_actual_metrics_and_exports_match_artifacts():
    loaded = read_prepared(DEFAULT_DATASET, PROCESSED)
    assert loaded is not None
    result, metadata = loaded
    summary = json.loads((PROCESSED / "ringkasan.json").read_text(encoding="utf-8"))
    audit = json.loads((PROCESSED / "audit_workbook.json").read_text(encoding="utf-8"))
    actual = kpis(result.sales)
    assert metadata["load_mode"] == "processed"
    assert len(result.sales) == summary["quality"]["valid_rows"] == audit["valid_rows"]
    assert int(result.sales["CustomerID"].isna().sum()) == summary["quality"]["missing_customer_valid_sales"]
    assert actual["invoices"] == summary["metrics"]["invoices"] == audit["invoices"]
    assert actual["gross_sales_gbp"] == pytest.approx(summary["metrics"]["gross_sales_gbp"], abs=0.01)
    assert actual["gross_sales_gbp"] == pytest.approx(audit["gross_sales_gbp"], abs=0.01)

    monthly = monthly_sales(result.sales)
    countries = country_sales(result.sales)
    assert sum(trend_chart(monthly).data[0].y) == pytest.approx(actual["gross_sales_gbp"], abs=0.01)
    assert sum(country_chart(countries, limit=len(countries)).data[0].x) == pytest.approx(actual["gross_sales_gbp"], abs=0.01)
    for table in (monthly, countries, quality_export(result.quality)):
        exported = pd.read_csv(BytesIO(to_csv_bytes(table)))
        assert len(exported) == len(table)
        assert list(exported.columns) == list(table.columns)
