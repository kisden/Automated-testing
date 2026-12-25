# -*- coding: utf-8 -*-
"""Appium 会话工厂：根据 config.yaml 组装 UiAutomator2 能力并创建驱动。"""
from __future__ import annotations

from typing import Optional

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.webdriver import WebDriver

from core.config import CONFIG, project_path
from core.logger import get_logger

log = get_logger()


def build_options(cfg: Optional[dict] = None) -> UiAutomator2Options:
    """把 config.yaml 的 device / appium 配置翻译为 W3C capabilities。"""
    cfg = cfg or CONFIG
    device = cfg["device"]
    appium = cfg["appium"]

    options = UiAutomator2Options()
    options.platform_name = device.get("platform_name", "Android")
    options.automation_name = device.get("automation_name", "UiAutomator2")
    options.device_name = device.get("device_name") or "Android"
    options.platform_version = str(device["platform_version"]) if device.get("platform_version") else None
    if device.get("udid"):
        options.udid = device["udid"]
    options.app_package = device["app_package"]
    options.app_activity = device["app_activity"]
    options.no_reset = bool(device.get("no_reset", True))
    options.auto_grant_permissions = bool(device.get("auto_grant_permissions", True))
    options.new_command_timeout = int(appium.get("new_command_timeout", 180))
    if device.get("language"):
        options.language = device["language"]
    if device.get("locale"):
        options.locale = device["locale"]
    # 首次启动时 UiAutomator2 Server 需要安装/启动，超时适当放宽
    options.adb_exec_timeout = 60000
    options.uiautomator2_server_launch_timeout = 90000
    options.uiautomator2_server_install_timeout = 120000
    # reinstall_app=true 时才下发 app 能力（触发重装）；默认使用设备上已安装的 App
    if device.get("reinstall_app"):
        options.app = project_path(device["app_path"])
    return options


def create_driver(cfg: Optional[dict] = None) -> WebDriver:
    """创建并返回一个 Appium 会话（失败时抛出异常，由 conftest 给出友好提示）。"""
    cfg = cfg or CONFIG
    server_url = cfg["appium"]["server_url"]
    log.info("连接 Appium Server: %s", server_url)
    driver = webdriver.Remote(command_executor=server_url, options=build_options(cfg))
    # 统一使用显式等待；隐式等待设为 0，避免拖慢失败用例
    driver.implicitly_wait(0)
    caps = driver.capabilities or {}
    log.info(
        "会话已建立: device=%s platform=%s app=%s",
        caps.get("deviceModel") or caps.get("deviceName"),
        caps.get("platformVersion"),
        cfg["device"]["app_package"],
    )
    return driver
