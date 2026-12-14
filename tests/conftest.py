import pandas as pd
import pytest


@pytest.fixture
def sample_raw():
    return pd.DataFrame([
        ["1001", "A", "Produk A", 2, "2011-01-01 10:00", 5.0, "11", "United Kingdom"],
        ["1001", "B", "Produk B", 1, "2011-01-01 10:00", 10.0, None, "United Kingdom"],
        ["1002", "A", "Produk A", 3, "2011-02-01 10:00", 5.0, "12", "France"],
        ["C1003", "A", "Produk A", -1, "2011-02-02 10:00", 5.0, "12", "France"],
        ["1004", "A", "Produk A", -2, "2011-02-03 10:00", 5.0, "12", "France"],
        ["1005", "A", "Produk A", 1, "2011-02-04 10:00", 0.0, "12", "France"],
        ["1006", "A", "Produk A", 1, "invalid", 5.0, "12", "France"],
        ["1001", "A", "Produk A", 2, "2011-01-01 10:00", 5.0, "11", "United Kingdom"],
    ], columns=["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"])
