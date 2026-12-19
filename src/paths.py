"""Paths shared by the Windows, WSL and native Linux entry points."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
DATASET = DATA_DIR / "public-test-cham-diem-phan-hoi-2-files"
SAMPLE = DATASET / "sample_dataset/sample_dataset"
RELEASE = DATASET / "public_test_release/public_test_release"
LEVELS_FILE = DATA_DIR / "t3-feedback/task3_requested_levels.json"
PRIVATE_DIR = DATA_DIR / "private"

RESULTS_DIR = PROJECT_ROOT / "results"
RUNS = RESULTS_DIR / "runs"
SYNTHETIC = RUNS / "v5/synthetic"
