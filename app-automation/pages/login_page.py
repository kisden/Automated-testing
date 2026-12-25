# -*- coding: utf-8 -*-
"""登录页页面对象。"""
from __future__ import annotations

import time

from pages.app_page import AppPage


class LoginPage(AppPage):
    PAGE_MARKER = "~login screen"

    USERNAME = "~Username input field"
    PASSWORD = "~Password input field"
    LOGIN_BUTTON = "~Login button"

    AUTOFILL_STANDARD = "~bob@example.com-autofill"
    AUTOFILL_LOCKED = "~alice@example.com (locked out)-autofill"

    # 错误提示：容器（ViewGroup）始终存在，真正的文案在子 TextView 中；无错误时子节点不存在
    _ERROR_XPATH = 'xpath=//*[@content-desc="{desc}"]/android.widget.TextView'
    USERNAME_ERROR = _ERROR_XPATH.format(desc="Username-error-message")
    PASSWORD_ERROR = _ERROR_XPATH.format(desc="Password-error-message")
    GENERIC_ERROR = _ERROR_XPATH.format(desc="generic-error-message")

    SUBTITLE = "text=Select a username and password from the list below, or click on the usernames to automatically populate the username and password."

    # ---------------- 输入与提交 ----------------
    def fill_username(self, username: str) -> "LoginPage":
        self.input(self.USERNAME, username)
        return self

    def fill_password(self, password: str) -> "LoginPage":
        self.input(self.PASSWORD, password)
        return self

    def submit(self) -> "LoginPage":
        self.click(self.LOGIN_BUTTON)
        time.sleep(0.5)
        return self

    def login(self, username: str, password: str):
        """输入账号密码并点击登录。调用方根据来源决定断言跳转到的页面（商品列表或收货地址页）。"""
        self.fill_username(username)
        self.fill_password(password)
        return self.submit()

    def autofill_standard(self) -> "LoginPage":
        self.click(self.AUTOFILL_STANDARD)
        time.sleep(0.3)
        return self

    def autofill_locked(self) -> "LoginPage":
        self.click(self.AUTOFILL_LOCKED)
        time.sleep(0.3)
        return self

    # ---------------- 读取 ----------------
    def username_value(self) -> str:
        return self.text(self.USERNAME)

    def password_value(self) -> str:
        return self.text(self.PASSWORD)
