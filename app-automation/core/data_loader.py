# -*- coding: utf-8 -*-
"""测试数据加载：读取 data/*.yaml。"""
from __future__ import annotations

from typing import Any

import yaml

from core.config import project_path


def load_yaml(relative_path: str) -> Any:
    """读取项目根目录下的 YAML 文件（如 "data/users.yaml"）。"""
    with open(project_path(relative_path), "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
