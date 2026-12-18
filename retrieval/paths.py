"""Расположение данных проекта."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCUMENTS = DATA / "documents"
INDEXES = DATA / "indexes"
MODELS = DATA / "models"
TESSDATA = DATA / "tessdata"
