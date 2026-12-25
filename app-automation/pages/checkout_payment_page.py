# -*- coding: utf-8 -*-
"""结算第二步：支付方式页页面对象。"""
from __future__ import annotations

import time
from typing import Dict

from pages.app_page import AppPage

# 字段 key -> 输入框定位器
FIELD_LOCATORS: Dict[str, str] = {
    "cardholder": "~Full Name* input field",
    "card_number": "~Card Number* input field",
    "expiry": "~Expiration Date* input field",
    "cvv": "~Security Code* input field",
}

# 字段 key -> 输入框标签（错误提示 content-desc = "<label>-error-message"）
FIELD_LABELS: Dict[str, str] = {
    "cardholder": "Full Name*",
    "card_number": "Card Number*",
    "expiry": "Expiration Date*",
    "cvv": "Security Code*",
}

FIELD_ORDER = ["cardholder", "card_number", "expiry", "cvv"]


class CheckoutPaymentPage(AppPage):
    PAGE_MARKER = "~checkout payment screen"

    SUBMIT = "~Review Order button"
    BILLING_CHECKBOX = "~checkbox for My billing address is the same as my shipping address."
    SUBTITLE = "text=Enter a payment method"

    @staticmethod
    def field_locator(key: str) -> str:
        return FIELD_LOCATORS[key]

    @staticmethod
    def error_locator(key: str) -> str:
        label = FIELD_LABELS[key]
        return f'xpath=//*[@content-desc="{label}-error-message"]/android.widget.TextView'

    # ---------------- 交互 ----------------
    def fill_field(self, key: str, value: str) -> "CheckoutPaymentPage":
        self.input(self.field_locator(key), value)
        time.sleep(0.2)
        return self

    def fill_card(self, card: dict) -> "CheckoutPaymentPage":
        """按顺序填写支付信息；None/空字符串的字段跳过。卡号、有效期由 App 自动格式化。"""
        for key in FIELD_ORDER:
            value = card.get(key)
            if value not in (None, ""):
                self.input(self.field_locator(key), value)
                time.sleep(0.2)
        return self

    def field_value(self, key: str) -> str:
        return self.text(self.field_locator(key))

    def submit(self):
        """点击 Review Order；校验通过进入订单确认页，否则停留当前页并显示错误。"""
        self.click(self.SUBMIT)
        time.sleep(0.5)
