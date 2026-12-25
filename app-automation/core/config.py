# -*- coding: utf-8 -*-
"""配置加载模块。

职责：
1. 读取 config/config.yaml，进程内缓存；
2. 支持环境变量覆盖（APPIUM_URL / APP_UDID / APP_PATH），方便 CI 或真机临时切换；
3. 提供项目内相对路径 -> 绝对路径的统一入口。
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = PROJECT_ROOT / "config" / "config.yaml"


@lru_cache(maxsize=1)
def load_config() -> dict:
    """加载并缓存配置。返回的 dict 可被 conftest 按命令行参数原地修改。"""
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}

    appium = cfg.setdefault("appium", {})
    device = cfg.setdefault("device", {})
    # 环境变量优先级高于配置文件，便于命令行/CI 临时覆盖
    if os.getenv("APPIUM_URL"):
        appium["server_url"] = os.environ["APPIUM_URL"]
    if os.getenv("APP_UDID"):
        device["udid"] = os.environ["APP_UDID"]
    if os.getenv("APP_PATH"):
        device["app_path"] = os.environ["APP_PATH"]
    return cfg


def project_path(*parts: str) -> str:
    """拼接项目根目录下的绝对路径。"""
    return str(PROJECT_ROOT.joinpath(*parts))


CONFIG = load_config()
