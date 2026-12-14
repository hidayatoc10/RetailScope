from datetime import date

import pandas as pd
import pytest

from src.analytics import country_sales, filter_sales, kpis, monthly_sales, product_sales, quality_export, to_csv_bytes
from src.data_loader import DatasetError, read_dataset
from src.preprocessing import process_data
from src.visualization import country_chart, product_chart, trend_chart


def test_cleaning_and_metrics(sample_raw):
    result = process_data(sample_raw)
    q = result.quality
    assert q["raw_rows"] == 8
    assert q["valid_rows"] == 4
    assert q["possible_duplicates"] == 1
    assert q["status_counts"]["invoice_pembatalan"] == 1
    assert q["status_counts"]["kuantitas_negatif_retur"] == 1
    assert q["status_counts"]["harga_tidak_positif"] == 1
    assert q["status_counts"]["tanggal_tidak_valid"] == 1
    assert q["missing_customer_valid_sales"] == 1
    metrics = kpis(result.sales)
    assert metrics["gross_sales_gbp"] == 45
    assert metrics["invoices"] == 2  # 4 baris, hanya 2 invoice unik
    assert metrics["average_invoice_gbp"] == 22.5
    assert metrics["units"] == 8
    assert metrics["customers"] == 2


def test_filters_aggregates_charts_and_export(sample_raw):
    sales = process_data(sample_raw).sales
    filtered = filter_sales(sales, date(2011, 2, 1), date(2011, 2, 28), ["France"], "A")
    assert len(filtered) == 1
    assert kpis(filtered)["gross_sales_gbp"] == 15
    assert monthly_sales(filtered)["jumlah_invoice"].tolist() == [1]
    assert product_sales(filtered, "units")["units"].tolist() == [3]
    assert country_sales(filtered)["Country"].tolist() == ["France"]
    assert list(trend_chart(monthly_sales(filtered)).data[0].y) == [15]
    assert list(product_chart(product_sales(filtered)).data[0].x) == [3]
    assert list(country_chart(country_sales(filtered)).data[0].x) == [15]
    assert "France" in to_csv_bytes(country_sales(filtered)).decode("utf-8-sig")
    assert not quality_export(process_data(sample_raw).quality).empty
    assert filter_sales(sales, date(2012, 1, 1)).empty
    assert kpis(sales.iloc[0:0])["average_invoice_gbp"] == 0


def test_input_validation(tmp_path, sample_raw):
    with pytest.raises(DatasetError, match="tidak ditemukan"):
        read_dataset(tmp_path / "missing.xlsx")
    invalid = tmp_path / "invalid.xlsx"
    pd.DataFrame({"foo": [1]}).to_excel(invalid, index=False)
    with pytest.raises(DatasetError, match="Kolom wajib"):
        read_dataset(invalid)
    valid = tmp_path / "valid.xlsx"
    sample_raw.to_excel(valid, index=False)
    assert len(read_dataset(valid)) == 8
