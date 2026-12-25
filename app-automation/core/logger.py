# -*- coding: utf-8 -*-
"""日志模块：控制台 + logs/run_YYYYMMDD.log 双输出。"""
from __future__ import annotations

import logging
import sys
from datetime import datetime

from core.config import project_path


def get_logger(name: str = "app_automation") -> logging.Logger:
    logger = logging.getLogger(name)
    if getattr(logger, "_configured", False):
        return logger

    logger.setLevel(logging.INFO)
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-5s | %(message)s", "%H:%M:%S"
    )

    stream = logging.StreamHandler(sys.stdout)
    stream.setFormatter(formatter)
    logger.addHandler(stream)

    try:
        file_handler = logging.FileHandler(
            project_path("logs", f"run_{datetime.now():%Y%m%d}.log"), encoding="utf-8"
        )
        file_handler.setFormatter(
            logging.Formatter("%(asctime)s | %(levelname)-5s | %(message)s")
        )
        logger.addHandler(file_handler)
    except Exception:  # 日志文件不可写不影响测试执行
        pass

    logger.propagate = False
    logger._configured = True
    return logger
