"""Artefak hasil proses harus cocok dengan Excel dan aman dari file basi/rusak."""
from src.analytics import kpis
from src.cache_store import read_prepared, save_prepared
from src.data_loader import source_metadata
from src.preprocessing import process_data


def test_prepared_roundtrip_and_invalidation(tmp_path, sample_raw):
    raw_file = tmp_path / "Online Retail.xlsx"
    sample_raw.to_excel(raw_file, index=False)
    result = process_data(sample_raw)
    metadata = source_metadata(raw_file, sample_raw)
    metadata["load_seconds"] = 0.25
    output = tmp_path / "processed"

    summary = save_prepared(raw_file, output, result, metadata)
    loaded = read_prepared(raw_file, output)
    assert loaded is not None
    cached_result, cached_metadata = loaded
    assert cached_metadata["load_mode"] == "processed"
    assert summary["source"]["sha256"]
    assert kpis(cached_result.sales)["gross_sales_gbp"] == kpis(result.sales)["gross_sales_gbp"]
    assert cached_result.sales["tanggal"].tolist() == result.sales["tanggal"].tolist()
    assert int(cached_result.sales["CustomerID"].isna().sum()) == 1
    assert cached_result.quality["missing_customer_valid_sales"] == 1
    assert len(cached_result.quality["raw_preview"]) == len(sample_raw)

    with (output / "penjualan_valid.csv.gz").open("ab") as stream:
        stream.write(b"corrupt")
    assert read_prepared(raw_file, output) is None

    save_prepared(raw_file, output, result, metadata)
    with raw_file.open("ab") as stream:
        stream.write(b"changed")
    assert read_prepared(raw_file, output) is None
