"""Smoke test terhadap dataset asli bila tersedia."""
from datetime import date
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data" / "raw" / "Online Retail.xlsx"


@pytest.mark.skipif(not DATASET.exists(), reason="Dataset asli belum dipasang")
def test_all_pages_open_and_filters(monkeypatch):
    import streamlit as st
    from streamlit.testing.v1 import AppTest
    import src.cache_store as cache_store

    calls = 0
    original = cache_store.read_prepared

    def counted_read(*args, **kwargs):
        nonlocal calls
        calls += 1
        return original(*args, **kwargs)

    monkeypatch.setattr(cache_store, "read_prepared", counted_read)
    st.cache_resource.clear()

    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=180).run()
    assert not app.exception
    assert len(app.get("plotly_chart")) == 3
    baseline = app.metric[0].value
    assert app.metric[1].value == "19,960"

    app.date_input[0].set_value(date(2011, 1, 1)).run()
    assert not app.exception
    assert app.metric[0].value != baseline
    app.button[0].click().run()
    assert app.metric[0].value == baseline

    app.multiselect[0].set_value(["France"]).run()
    assert not app.exception
    assert app.metric[0].value != baseline
    assert app.metric[1].value == "392"
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[0].value == baseline

    app.sidebar.radio[0].set_value("Sales Analytics").run()
    assert not app.exception
    assert len(app.get("plotly_chart")) == 5
    assert len(app.get("download_button")) == 3
    app.multiselect[0].set_value(["France"]).run()
    assert not app.exception
    assert app.metric[1].value == "392"
    app.selectbox[0].set_value("10002").run()
    assert not app.exception
    assert app.metric[1].value != "392"
    app.selectbox[0].set_value("DOT").run()
    assert not app.exception
    assert "Tidak ada penjualan" in app.info[0].value
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[1].value == "19,960"
    app.date_input[0].set_value(date(2011, 12, 1)).run()
    assert not app.exception
    assert app.metric[1].value != "19,960"

    app.sidebar.radio[0].set_value("Data Quality & Processing").run()
    assert not app.exception
    assert app.metric[0].value == "541,909"
    assert len(app.get("plotly_chart")) == 1
    assert len(app.get("download_button")) == 1

    app.sidebar.radio[0].set_value("Big Data 5V Analysis").run()
    assert not app.exception
    assert app.title[0].value == "Big Data 5V Analysis"
    assert calls == 1  # navigasi dan filter tidak membaca Excel/artefak kembali
