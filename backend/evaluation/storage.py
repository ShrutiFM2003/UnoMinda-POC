"""
Step 8: regression-testing storage. Every scored run is written under
evaluation/runs/<run_id>/ (summary.json + scored_results.json), and each
run's headline numbers + its config snapshot (model/embedding/retrieval
settings, from run_metadata.json written by capture/run_rag.py) are
appended to evaluation/runs/history.json — an append-only log that
evaluation/compare.py reads to diff runs over time. Nothing here calls
app/ or an LLM; this module only reads/writes JSON files under
evaluation/runs/.
"""

from __future__ import annotations

import json
from pathlib import Path

from evaluation import config

HISTORY_PATH = config.RUNS_DIR / "history.json"


def run_dir(run_id: str) -> Path:
    return config.RUNS_DIR / run_id


def load_raw_results(run_id: str) -> list[dict]:
    """Reads raw_results.jsonl, keeping only the LAST line for a given
    question_id. A re-run of capture/run_rag.py against the same run_id
    without --resume (e.g. after an earlier attempt was killed mid-way, as
    happened once during development here) appends a fresh line for every
    question rather than replacing the old one — the file is append-only
    by design, for resumability. The most recently captured_at line for a
    given question_id is always the one from the last (and therefore most
    complete / up-to-date) execution, so it wins; stale duplicates are
    silently dropped rather than double-counted into the metrics."""
    path = run_dir(run_id) / "raw_results.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"No raw_results.jsonl for run {run_id!r} at {path}")
    by_id: dict[str, dict] = {}
    order: list[str] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            qid = record["question_id"]
            if qid not in by_id:
                order.append(qid)
            by_id[qid] = record  # later line for the same id overwrites the earlier one
    return [by_id[qid] for qid in order]


def load_run_metadata(run_id: str) -> dict:
    path = run_dir(run_id) / "run_metadata.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_scored_results(run_id: str, scored_rows: list[dict]) -> Path:
    path = run_dir(run_id) / "scored_results.json"
    path.write_text(json.dumps(scored_rows, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def load_scored_results(run_id: str) -> list[dict]:
    path = run_dir(run_id) / "scored_results.json"
    if not path.exists():
        raise FileNotFoundError(f"No scored_results.json for run {run_id!r} — run evaluation.runner first.")
    return json.loads(path.read_text(encoding="utf-8"))


def save_summary(run_id: str, summary: dict) -> Path:
    path = run_dir(run_id) / "summary.json"
    path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    _append_history(run_id, summary)
    return path


def load_summary(run_id: str) -> dict:
    path = run_dir(run_id) / "summary.json"
    if not path.exists():
        raise FileNotFoundError(f"No summary.json for run {run_id!r} — run evaluation.runner first.")
    return json.loads(path.read_text(encoding="utf-8"))


def _load_history() -> list[dict]:
    if not HISTORY_PATH.exists():
        return []
    return json.loads(HISTORY_PATH.read_text(encoding="utf-8"))


def _append_history(run_id: str, summary: dict) -> None:
    history = _load_history()
    history = [h for h in history if h.get("run_id") != run_id]  # replace if re-scored
    history.append(
        {
            "run_id": run_id,
            "scored_at": summary.get("scored_at"),
            "config": summary.get("config"),
            "headline": summary.get("headline", {}),
        }
    )
    history.sort(key=lambda h: h.get("scored_at") or "")
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_PATH.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")


def list_runs() -> list[dict]:
    return _load_history()
