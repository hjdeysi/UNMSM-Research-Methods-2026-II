"""Download OULAD from the UCI Machine Learning Repository and verify it.

Source: Kuzilek, Hlosta & Zdrahal (2015), UCI ML Repository, DOI 10.24432/C5KK69,
licence CC BY 4.0. The Open University's own download page no longer serves the
file (checked 13 Dec 2026), so the UCI copy donated by the same authors is used.
Raw data are never committed to Git (see ../.gitignore).
"""
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

URL = "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip"
MD5 = "ea9f1293b549c3a93b70b8d349b442e2"   # zip downloaded from UCI on 13 Dec 2026
EXPECTED = ["assessments.csv", "courses.csv", "studentAssessment.csv", "studentInfo.csv",
            "studentRegistration.csv", "studentVle.csv", "vle.csv"]

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def md5(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(zip_path: str | None = None) -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    target = Path(zip_path) if zip_path else RAW / "oulad.zip"
    if not target.exists():
        print("Downloading", URL)
        urllib.request.urlretrieve(URL, target)
    digest = md5(target)
    if digest != MD5:
        sys.exit(f"MD5 mismatch: got {digest}, expected {MD5}. The UCI file changed; "
                 "do not continue without reviewing the new version.")
    with zipfile.ZipFile(target) as z:
        z.extractall(RAW)
    missing = [f for f in EXPECTED if not (RAW / f).exists()]
    if missing:
        sys.exit(f"Missing files after extraction: {missing}")
    print("OULAD verified (MD5", digest + ") and extracted to", RAW)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
