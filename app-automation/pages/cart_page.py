# -*- coding: utf-8 -*-
"""购物车页面对象。"""
from __future__ import annotations

import time
from typing import List

from pages.app_page import AppPage
from pages.catalog_page import CatalogPage


class CartPage(AppPage):
    PAGE_MARKER = "~cart screen"

    ROWS = "~product row"
    LABELS = "~product label"
    PRICES = "~product price"
    REMOVE_ITEMS = "~remove item"

    COUNTER_VALUES = 'xpath=//*[@content-desc="counter amount"]/android.widget.TextView'
    PLUS_BUTTONS = "~counter plus button"
    MINUS_BUTTONS = "~counter minus button"

    TOTAL_NUMBER = "~total number"
    TOTAL_PRICE = "~total price"
    PROCEED = "~Proceed To Checkout button"
    GO_SHOPPING = "~Go Shopping button"

    # ---------------- 读取 ----------------
    def row_count(self) -> int:
        return len(self.find_all(self.ROWS))

    def item_names(self) -> List[str]:
        return self.texts(self.LABELS)

    def item_prices(self) -> List[str]:
        return self.texts(self.PRICES)

    def quantities(self) -> List[int]:
        """每个商品行的数量（Counter 组件内 TextView 的数字）。"""
        return [int(t) for t in self.current_texts(self.COUNTER_VALUES)]

    def total_items_text(self) -> str:
        return self.text(self.TOTAL_NUMBER)

    def total_price_text(self) -> str:
        return self.text(self.TOTAL_PRICE)

    # ---------------- 交互 ----------------
    def increase_item(self, index: int = 0) -> "CartPage":
        """点击第 index 个商品行的 + 号（数量 +1）。"""
        self.find_all(self.PLUS_BUTTONS)[index].click()
        time.sleep(0.4)
        return self

    def decrease_item(self, index: int = 0) -> "CartPage":
        """点击第 index 个商品行的 - 号（数量 -1，数量为 1 时移除该行）。"""
        self.find_all(self.MINUS_BUTTONS)[index].click()
        time.sleep(0.4)
        return self

    def remove_item(self, index: int = 0) -> "CartPage":
        """点击第 index 个商品行的 Remove Item，整行移除。"""
        self.find_all(self.REMOVE_ITEMS)[index].click()
        time.sleep(0.5)
        return self

    def proceed_to_checkout(self):
        """点击 Proceed To Checkout：未登录进入登录页，已登录进入收货地址页。"""
        self.click(self.PROCEED)
        time.sleep(0.5)

    def go_shopping(self) -> CatalogPage:
        self.click(self.GO_SHOPPING)
        return CatalogPage(self.driver).wait_loaded()
