# -*- coding: utf-8 -*-
"""侧边抽屉菜单页面对象。"""
from __future__ import annotations

import time
from typing import List

from core.base_page import BasePage

# 原生 AlertDialog 按钮（Android 系统资源 id）：button1=确认，button2=取消
ALERT_POSITIVE = "id=android:id/button1"
ALERT_NEGATIVE = "id=android:id/button2"
RESET_SUCCESS_TEXT = "text=App State has been reset."
RESET_CONFIRM_MESSAGE = "Are you sure you sure you want to reset the app state?"


class MenuDrawer(BasePage):
    """从左侧滑出的抽屉菜单（Android 端共 12 个菜单项）。"""

    PAGE_MARKER = "~menu item catalog"

    # 菜单项 key -> 定位器（testID 即 content-desc）
    ITEMS = {
        "catalog": "~menu item catalog",
        "webview": "~menu item webview",
        "qr_code": "~menu item qr code scanner",
        "geo_location": "~menu item geo location",
        "drawing": "~menu item drawing",
        "about": "~menu item about",
        "reset_app": "~menu item reset app",
        "biometrics": "~menu item biometrics",
        "log_in": "~menu item log in",
        "log_out": "~menu item log out",
        "api_calls": "~menu item api calls",
        "sauce_bot": "~menu item sauce bot video",
    }

    # 菜单项 key -> 页面展示文案
    LABELS = {
        "catalog": "Catalog",
        "webview": "Webview",
        "qr_code": "QR Code Scanner",
        "geo_location": "Geo Location",
        "drawing": "Drawing",
        "about": "About",
        "reset_app": "Reset App State",
        "biometrics": "FingerPrint",
        "log_in": "Log In",
        "log_out": "Log Out",
        "api_calls": "Api Calls",
        "sauce_bot": "Sauce Bot Video",
    }

    def wait_opened(self) -> "MenuDrawer":
        self.wait_visible(self.PAGE_MARKER)
        return self

    def item_locator(self, key: str) -> str:
        return self.ITEMS[key]

    @classmethod
    def item_keys(cls) -> List[str]:
        return list(cls.ITEMS.keys())

    def open_catalog(self):
        from pages.catalog_page import CatalogPage

        self.click(self.ITEMS["catalog"])
        return CatalogPage(self.driver).wait_loaded()

    def open_login(self):
        from pages.login_page import LoginPage

        self.click(self.ITEMS["log_in"])
        return LoginPage(self.driver).wait_loaded()

    def open_about(self):
        from pages.info_pages import AboutPage

        self.click(self.ITEMS["about"])
        return AboutPage(self.driver).wait_loaded()

    def open_webview(self):
        from pages.info_pages import WebviewSelectionPage

        self.click(self.ITEMS["webview"])
        return WebviewSelectionPage(self.driver).wait_loaded()

    def open_drawing(self):
        from pages.info_pages import DrawingPage

        self.click(self.ITEMS["drawing"])
        return DrawingPage(self.driver).wait_loaded()

    # ---------------- Reset App State ----------------
    def reset_app_state(self, confirm: bool = True) -> None:
        """点击 Reset App State：先弹出确认框，确认后提示 App State has been reset. 并关闭。"""
        self.click(self.ITEMS["reset_app"])
        self.wait_visible(ALERT_POSITIVE)
        if not confirm:
            self.click(ALERT_NEGATIVE)
            self.wait_gone(ALERT_NEGATIVE)
            return
        self.click(ALERT_POSITIVE)
        # 成功提示弹窗
        self.wait_visible(RESET_SUCCESS_TEXT)
        self.click(ALERT_POSITIVE)
        self.wait_gone(RESET_SUCCESS_TEXT)
        time.sleep(0.3)
