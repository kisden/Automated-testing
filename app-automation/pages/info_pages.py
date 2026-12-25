# -*- coding: utf-8 -*-
"""侧边菜单中的功能页面：About / Webview / Drawing。"""
from __future__ import annotations

import time

from pages.app_page import AppPage


class AboutPage(AppPage):
    PAGE_MARKER = "~about screen"

    VERSION_TEXT = "textContains=V.1.3.0-build"
    WEBSITE_LINK = "text=Go to the Sauce Labs website."


class WebviewSelectionPage(AppPage):
    PAGE_MARKER = "~webview selection screen"

    URL_INPUT = "~URL input field"
    GO_BUTTON = "~Go To Site button"
    ERROR_MESSAGE = 'xpath=//*[@content-desc="URL-error-message"]/android.widget.TextView'
    STILL_TIP = "text=Enter an HTTPS url."
    WEBVIEW_SCREEN = "~webview screen"

    def input_url(self, url: str) -> "WebviewSelectionPage":
        self.input(self.URL_INPUT, url)
        return self

    def go(self) -> "WebviewSelectionPage":
        # 先点击页面静态文案让输入框失焦：模拟器用 adb 收起软键盘后，RN 仍可能认为键盘处于展开状态，
        # 导致 ScrollView 把首次点击 Go To Site 当作「收起键盘」吞掉 onPress（要点两次才生效）
        self.click(self.STILL_TIP)
        time.sleep(0.2)
        self.click(self.GO_BUTTON)
        time.sleep(0.6)
        return self


class DrawingPage(AppPage):
    PAGE_MARKER = "~drawing screen"

    CLEAR_BUTTON = "~Clear button"
    SAVE_BUTTON = "~Save button"
