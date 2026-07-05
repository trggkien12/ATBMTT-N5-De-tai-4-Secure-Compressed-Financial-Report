from __future__ import annotations

import json
from pathlib import Path

from .errors import ReplayDetectedError


class ReplayCache:
    """Small JSON cache for package IDs already accepted by receiver."""

    def __init__(self, path: str | Path = "data/processed_packages.json") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _load(self) -> set[str]:
        if not self.path.exists():
            return set()
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = []
        return set(data)

    def _save(self, values: set[str]) -> None:
        self.path.write_text(json.dumps(sorted(values), ensure_ascii=False, indent=2), encoding="utf-8")

    def check_and_mark(self, package_id: str) -> None:
        values = self._load()
        if package_id in values:
            raise ReplayDetectedError(f"Replay detected for package_id={package_id}")
        values.add(package_id)
        self._save(values)
