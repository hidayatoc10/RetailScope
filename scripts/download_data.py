"""Unduh ZIP resmi UCI dan ekstrak hanya berkas Online Retail.xlsx."""
from pathlib import Path
import shutil
import tempfile
from urllib.request import Request, urlopen
from urllib.error import URLError
from zipfile import ZipFile

URL = "https://archive.ics.uci.edu/static/public/352/online%2Bretail.zip"
TARGET = Path(__file__).resolve().parents[1] / "data" / "raw" / "Online Retail.xlsx"


def download():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    if TARGET.exists() and TARGET.stat().st_size > 1_000_000:
        print(f"Dataset sudah tersedia: {TARGET}")
        return
    request = Request(URL, headers={"User-Agent": "RetailScope academic project (Python urllib)"})
    try:
        with tempfile.TemporaryFile() as archive_file:
            with urlopen(request, timeout=90) as response:
                shutil.copyfileobj(response, archive_file)
            archive_file.seek(0)
            with ZipFile(archive_file) as archive:
                matches = [name for name in archive.namelist() if Path(name).name.lower() == "online retail.xlsx"]
                if len(matches) != 1:
                    raise RuntimeError("ZIP UCI tidak berisi tepat satu Online Retail.xlsx")
                with archive.open(matches[0]) as source, TARGET.open("wb") as output:
                    shutil.copyfileobj(source, output)
    except URLError as exc:
        raise SystemExit("Unduhan UCI gagal karena akses jaringan. Unduh ZIP dari halaman dataset UCI, "
                         "ekstrak Online Retail.xlsx, lalu simpan di data/raw/. Detail: " + str(exc)) from exc
    print(f"Dataset tersimpan: {TARGET} ({TARGET.stat().st_size:,} byte)")


if __name__ == "__main__":
    download()
