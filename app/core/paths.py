from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = STATIC_DIR / "uploads"
HISTOGRAM_DIR = STATIC_DIR / "histograms"
CAPTURE_DIR = STATIC_DIR / "captures"
DATASET_DIR = BASE_DIR / "dataset"
PROCESSED_DIR = BASE_DIR / "processed_dataset"
TEMPLATES_DIR = BASE_DIR / "templates"

for directory in (STATIC_DIR, UPLOAD_DIR, HISTOGRAM_DIR, CAPTURE_DIR, DATASET_DIR, PROCESSED_DIR, TEMPLATES_DIR):
    directory.mkdir(parents=True, exist_ok=True)