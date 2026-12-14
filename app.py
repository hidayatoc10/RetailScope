"""Entry point dashboard RetailScope."""
from pathlib import Path
import time

import streamlit as st

from components.ui import inject_style
from src.cache_store import read_prepared
from src.data_loader import DEFAULT_DATASET, DatasetError, read_dataset, source_metadata
from src.preprocessing import process_data
from views import five_v, overview, quality, sales

st.set_page_config(page_title="RetailScope | Analitik Penjualan", page_icon="📊", layout="wide", initial_sidebar_state="expanded")
inject_style()


@st.cache_resource(show_spinner="Membaca dan mengolah dataset Online Retail...")
def load_pipeline(path: str, file_size: int, file_mtime_ns: int,
                  summary_mtime_ns: int, csv_mtime_ns: int):
    prepared = read_prepared(Path(path), Path(path).resolve().parents[1] / "processed")
    if prepared is not None:
        return prepared
    start = time.perf_counter()
    raw = read_dataset(Path(path))
    load_seconds = time.perf_counter() - start
    metadata = source_metadata(Path(path), raw)
    metadata["load_seconds"] = load_seconds
    result = process_data(raw)
    metadata["startup_seconds"] = time.perf_counter() - start
    metadata["load_mode"] = "excel"
    return result, metadata


with st.sidebar:
    st.markdown('<div class="rs-brand">Retail<span>Scope</span></div><div class="rs-sidecopy">ECOMMERCE INTELLIGENCE</div>', unsafe_allow_html=True)
    page = st.radio("Navigasi", ["Overview Dashboard", "Sales Analytics", "Data Quality & Processing", "Big Data 5V Analysis"], label_visibility="collapsed")
    st.divider()
    st.caption("UAS Data Raya dan Pemrograman  ·  Universitas Negeri Jakarta")
    st.caption("Sumber: UCI Online Retail · CC BY 4.0")

try:
    stat = DEFAULT_DATASET.stat()
    processed_dir = DEFAULT_DATASET.resolve().parents[1] / "processed"
    def modified_at(file_name: str) -> int:
        try:
            return (processed_dir / file_name).stat().st_mtime_ns
        except FileNotFoundError:
            return 0

    result, metadata = load_pipeline(
        str(DEFAULT_DATASET), stat.st_size, stat.st_mtime_ns,
        modified_at("ringkasan.json"), modified_at("penjualan_valid.csv.gz"),
    )
except (OSError, DatasetError) as exc:
    st.error(str(exc))
    st.markdown("**Cara memasang dataset**: jalankan `python scripts/download_data.py`, atau unduh **Online Retail.xlsx** dari [halaman UCI](https://archive.ics.uci.edu/dataset/352/online%2Bretail) lalu simpan di `data/raw/Online Retail.xlsx`.")
    st.stop()
except Exception as exc:
    st.error(f"Pengolahan dataset gagal: {exc}")
    st.stop()

pages = {
    "Overview Dashboard": overview.render,
    "Sales Analytics": sales.render,
    "Data Quality & Processing": quality.render,
    "Big Data 5V Analysis": five_v.render,
}
pages[page](result, metadata)
st.markdown('<div class="rs-footer">RetailScope · Prototipe analitik batch untuk pembelajaran Big Data 5V · Nilai dalam GBP</div>', unsafe_allow_html=True)
