from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture()
def sample_report(tmp_path: Path) -> Path:
    path = tmp_path / "financial_report.csv"
    rows = ["month,revenue,cost,profit,department"]
    for i in range(1, 101):
        rows.append(f"2026-{(i % 12) + 1:02d},{1000000+i*1000},{400000+i*500},{600000+i*500},sales")
    path.write_text("\n".join(rows), encoding="utf-8")
    return path
