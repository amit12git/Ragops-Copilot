from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

SUPPORTED_EXTENSIONS = {".log", ".txt", ".md", ".json", ".csv"}


def iter_files(root: str) -> Iterable[Path]:
    root_path = Path(root)
    if not root_path.exists():
        return []
    return [p for p in root_path.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS]


def read_text_file(path: Path) -> str:
    if path.suffix.lower() == ".json":
        try:
            return json.dumps(json.loads(path.read_text(encoding="utf-8", errors="ignore")), indent=2)
        except Exception:
            return path.read_text(encoding="utf-8", errors="ignore")
    return path.read_text(encoding="utf-8", errors="ignore")
