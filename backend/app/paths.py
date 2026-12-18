"""Filesystem locations shared across the backend. Uploaded PDFs and the
frontend page live under the repo root (data/, frontend/), not inside
backend/, so they survive reorganizing or redeploying the backend code on
its own.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = ROOT / "frontend"
DATA_DIR = ROOT / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
