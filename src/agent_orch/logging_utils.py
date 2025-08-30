from __future__ import annotations

import logging
import sys
from typing import Optional


def setup_logger(name: str, level: str = "INFO", stream = sys.stdout) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        logger.setLevel(level)
        return logger
    logger.setLevel(level)
    handler = logging.StreamHandler(stream)
    fmt = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    return logger


def kv(msg: str, **fields) -> str:
    if not fields:
        return msg
    parts = [f"{k}={v}" for k, v in fields.items()]
    return f"{msg} | " + " ".join(parts)

