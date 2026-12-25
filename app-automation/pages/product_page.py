# -*- coding: utf-8 -*-
"""商品详情页页面对象。"""
from __future__ import annotations

import time

from pages.app_page import AppPage


class ProductPage(AppPage):
    PAGE_MARKER = "~product screen"

    PRICE = "~product price"
    DESCRIPTION = "~product description"
    HIGHLIGHTS = "text=Product Highlights"

    COUNTER_VALUE = 'xpath=//*[@content-desc="counter amount"]/android.widget.TextView'
    COUNTER_PLUS = "~counter plus button"
    COUNTER_MINUS = "~counter minus button"
    ADD_TO_CART = "~Add To Cart button"

    COLOR_CIRCLES = "xpath=//*[contains(@content-desc,' circle')]"
    COLOR_CIRCLE = "~{color} circle"

    # 未知商品（深链 ID 不存在）缺省态
    UNKNOWN_TIP = "textContains=We can't find"
    GO_TO_CATALOG = "~Go to Catalog button"

    # ---------------- 信息读取 ----------------
    def title(self) -> str:
        return self.header_title()

    def price(self) -> str:
        return self.text(self.PRICE)

    def description(self) -> str:
        return self.text(self.DESCRIPTION)

    def counter(self) -> int:
        return int(self.text(self.COUNTER_VALUE))

    def color_count(self) -> int:
        return len(self.find_all(self.COLOR_CIRCLES))

    # ---------------- 交互 ----------------
    def increase(self, times: int = 1) -> "ProductPage":
        for _ in range(times):
            self.click(self.COUNTER_PLUS)
            time.sleep(0.15)
        return self

    def decrease(self, times: int = 1) -> "ProductPage":
        for _ in range(times):
            self.click(self.COUNTER_MINUS)
            time.sleep(0.15)
        return self

    def select_color(self, color: str) -> "ProductPage":
        """选择颜色圆圈，color 取值：black / blue / gray / red。"""
        self.click(self.COLOR_CIRCLE.format(color=color))
        time.sleep(0.2)
        return self

    def add_to_cart(self) -> "ProductPage":
        self.click(self.ADD_TO_CART)
        time.sleep(0.4)
        return self

    def is_add_to_cart_enabled(self) -> bool:
        return self.is_enabled(self.ADD_TO_CART)
