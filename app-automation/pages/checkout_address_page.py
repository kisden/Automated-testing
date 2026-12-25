# -*- coding: utf-8 -*-
"""结算第一步：收货地址页页面对象。"""
from __future__ import annotations

import time
from typing import Dict

from pages.app_page import AppPage

# 字段 key -> 输入框定位器（content-desc = "<label> input field"）
FIELD_LOCATORS: Dict[str, str] = {
    "full_name": "~Full Name* input field",
    "address_line1": "~Address Line 1* input field",
    "address_line2": "~Address Line 2 input field",
    "city": "~City* input field",
    "state": "~State/Region input field",
    "zip": "~Zip Code* input field",
    "country": "~Country* input field",
}

# 必填字段 key -> 输入框标签（用于拼接错误提示的 content-desc： "<label>-error-message"）
REQUIRED_LABELS: Dict[str, str] = {
    "full_name": "Full Name*",
    "address_line1": "Address Line 1*",
    "city": "City*",
    "zip": "Zip Code*",
    "country": "Country*",
}

# 表单填写顺序
FIELD_ORDER = ["full_name", "address_line1", "address_line2", "city", "state", "zip", "country"]


class CheckoutAddressPage(AppPage):
    PAGE_MARKER = "~checkout address screen"

    SUBMIT = "~To Payment button"
    SUBTITLE = "text=Enter a shipping address"

    @staticmethod
    def field_locator(key: str) -> str:
        return FIELD_LOCATORS[key]

    @staticmethod
    def error_locator(key: str) -> str:
        """必填项错误提示（仅当该校验失败时对应的 TextView 才存在）。"""
        label = REQUIRED_LABELS[key]
        return f'xpath=//*[@content-desc="{label}-error-message"]/android.widget.TextView'

    # ---------------- 交互 ----------------
    def fill_field(self, key: str, value: str) -> "CheckoutAddressPage":
        self.input(self.field_locator(key), value)
        return self

    def fill_address(self, address: dict) -> "CheckoutAddressPage":
        """按表单顺序填写地址，None/空字符串的字段跳过（用于负向场景）。"""
        for key in FIELD_ORDER:
            value = address.get(key)
            if value not in (None, ""):
                self.input(self.field_locator(key), value)
        return self

    def clear_field(self, key: str) -> "CheckoutAddressPage":
        self.clear_text(self.field_locator(key))
        time.sleep(0.3)
        return self

    def field_value(self, key: str) -> str:
        return self.text(self.field_locator(key))

    def submit(self):
        """点击 To Payment；校验通过进入支付页，否则停留当前页并显示错误。"""
        self.click(self.SUBMIT)
        time.sleep(0.5)
