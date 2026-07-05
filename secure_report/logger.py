from __future__ import annotations

import logging
from pathlib import Path


def setup_logger(log_file: str | Path = "logs/audit.log") -> logging.Logger:
    """Create audit logger without leaking plaintext, key, or password."""
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("secure_report")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    # Avoid duplicated handlers when tests import many times.
    for handler in list(logger.handlers):
        logger.removeHandler(handler)

    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)
    return logger
