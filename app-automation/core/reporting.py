# -*- coding: utf-8 -*-
"""Allure 报告辅助：截图、page_source、logcat 附件与环境信息写入。"""
from __future__ import annotations

import os
from datetime import datetime

import allure

from core.config import CONFIG


def attach_screenshot(page, name: str = "截图") -> None:
    """把当前屏幕截图附加到 Allure（page 为 BasePage 实例）。"""
    try:
        allure.attach(page.screenshot(), name=name, attachment_type=allure.attachment_type.PNG)
    except Exception:
        pass


def attach_page_source(page, name: str = "page_source") -> None:
    """把当前页面 XML 结构附加到 Allure。"""
    try:
        allure.attach(page.page_source()[:200000], name=name, attachment_type=allure.attachment_type.XML)
    except Exception:
        pass


def attach_logcat(driver, name: str = "logcat(尾部)", lines: int = 150) -> None:
    """把设备 logcat 末尾若干行附加到 Allure；获取失败静默忽略。"""
    try:
        entries = driver.get_log("logcat") or []
        tail = "\n".join(str(e.get("message", e)) for e in entries[-lines:])
        if tail.strip():
            allure.attach(tail, name=name, attachment_type=allure.attachment_type.TEXT)
    except Exception:
        pass


def attach_text(name: str, content: str) -> None:
    try:
        allure.attach(content, name=name, attachment_type=allure.attachment_type.TEXT)
    except Exception:
        pass


def write_environment(allure_results_dir: str, extra: dict | None = None) -> None:
    """在 Allure 结果目录写入 environment.properties，报告首页 Environment 面板可见。"""
    try:
        os.makedirs(allure_results_dir, exist_ok=True)
        device = CONFIG["device"]
        entries = {
            "App": f"{device['app_package']} (My Demo App RN 1.3.0)",
            "Platform": f"{device.get('platform_name')} {device.get('platform_version')}",
            "Automation": f"Appium + {device.get('automation_name')}",
            "Device": str(device.get("udid") or "auto"),
            "Framework": "pytest + Appium-Python-Client + Allure",
            "ResetMode": str(CONFIG.get("reset", {}).get("mode")),
            "RunAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        if extra:
            entries.update(extra)
        with open(os.path.join(allure_results_dir, "environment.properties"), "w", encoding="utf-8") as f:
            for key, value in entries.items():
                f.write(f"{key}={value}\n")
    except Exception:
        pass
