# -*- coding: utf-8 -*-
"""设备/App 状态管理：每条用例执行前的状态重置。"""
from __future__ import annotations

import os
import shutil
import subprocess
import time

from core.config import CONFIG
from core.logger import get_logger

log = get_logger()


def find_adb() -> str:
    """按 config -> PATH -> ANDROID_HOME/ANDROID_SDK_ROOT 的顺序查找 adb。"""
    candidates = []
    configured = (CONFIG.get("android") or {}).get("adb_path")
    if configured:
        candidates.append(configured)
    candidates.append(shutil.which("adb"))
    exe = "adb.exe" if os.name == "nt" else "adb"
    for env in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        base = os.getenv(env)
        if base:
            candidates.append(os.path.join(base, "platform-tools", exe))
    for c in candidates:
        if c and os.path.isfile(c):
            return c
    raise FileNotFoundError(
        "未找到 adb：请设置环境变量 ANDROID_HOME/ANDROID_SDK_ROOT，或填写 config.yaml -> android.adb_path"
    )


def _adb_pm_clear(package: str, udid: str | None) -> None:
    adb = find_adb()
    cmd = [adb] + (["-s", udid] if udid else []) + ["shell", "pm", "clear", package]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    log.info("adb pm clear %s -> %s %s", package, proc.stdout.strip(), proc.stderr.strip())
    if "Success" not in (proc.stdout or ""):
        raise RuntimeError(f"adb pm clear 失败: {proc.stdout} {proc.stderr}")


def reset_app_state(driver) -> None:
    """重置 App 到「首次安装后」的干净状态并回到首页。

    reset.mode:
      - clear_app: 清空 App 数据（AsyncStorage 中的购物车/登录/地址/排序等）+ 冷启动
      - none     : 仅把 App 切到前台（本地调试单条用例时使用）
    """
    cfg = CONFIG
    package = cfg["device"]["app_package"]
    udid = driver.capabilities.get("udid") or (cfg["device"].get("udid") or None)
    mode = (cfg.get("reset") or {}).get("mode", "clear_app")

    if mode == "clear_app":
        try:
            # UiAutomator2 扩展命令：清除 App 数据并终止进程
            driver.execute_script("mobile: clearApp", {"appId": package})
            log.info("已通过 mobile: clearApp 清空 %s 数据", package)
        except Exception as exc:
            log.warning("mobile: clearApp 不可用（%s），降级为 adb pm clear", exc)
            _adb_pm_clear(package, udid)

    driver.activate_app(package)
    time.sleep(0.5)


def open_deep_link(driver, url: str, package: str | None = None, wait: float = 1.2) -> None:
    """通过 Appium 扩展命令 mobile: deepLink 打开 App 深链（mydemoapprn://...）。

    深链会由 App 的 Linking 逻辑直接跳到目标页面（商品详情 / 购物车 / 订单确认等），
    常用于绕过前置步骤直达目标页，也用于验证深链参数解析是否正确。
    """
    package = package or CONFIG["device"]["app_package"]
    log.info("打开深链: %s", url)
    driver.execute_script("mobile: deepLink", {"url": url, "package": package})
    time.sleep(wait)
