# -*- coding: utf-8 -*-
"""商品列表（首页）页面对象。"""
from __future__ import annotations

import time
import xml.etree.ElementTree as ET
from typing import Dict, List

from pages.app_page import AppPage


class CatalogPage(AppPage):
    """商品列表页：展示 6 个商品卡片，支持 4 种排序方式。"""

    PAGE_MARKER = "~products screen"

    SORT_BUTTON = "~sort button"
    # 排序弹窗在 Android 端没有整体 testID，用弹窗标题 "Sort by:" 作为可见性标识
    SORT_MODAL = "text=Sort by:"
    SORT_OPTIONS = {
        "name_asc": "~nameAsc",
        "name_desc": "~nameDesc",
        "price_asc": "~priceAsc",
        "price_desc": "~priceDesc",
    }
    SORT_LABELS = {
        "name_asc": "Name - Ascending",
        "name_desc": "Name - Descending",
        "price_asc": "Price - Ascending",
        "price_desc": "Price - Descending",
    }

    PRODUCT_NAMES = "~store item text"
    PRODUCT_PRICES = "~store item price"
    STORE_ITEMS = "~store item"

    # ---------------- 排序 ----------------
    def open_sort_modal(self) -> "CatalogPage":
        self.click(self.SORT_BUTTON)
        self.wait_visible(self.SORT_MODAL)
        return self

    def sort_by(self, key: str) -> "CatalogPage":
        """打开排序弹窗并选择排序方式；key 见 SORT_OPTIONS。"""
        self.open_sort_modal()
        self.click(self.SORT_OPTIONS[key])
        self.wait_gone(self.SORT_MODAL)
        time.sleep(0.6)
        return self

    # ---------------- 商品卡片 ----------------
    @staticmethod
    def _cards_from_source(source: str) -> List[Dict[str, str]]:
        """从页面 XML 中解析每个商品卡片（store item）的名称与价格。"""
        cards: List[Dict[str, str]] = []
        try:
            root = ET.fromstring(source)
        except ET.ParseError:
            return cards
        for node in root.iter():
            if node.attrib.get("content-desc") != "store item":
                continue
            name = price = ""
            for sub in node.iter():
                desc = sub.attrib.get("content-desc")
                if desc == "store item text":
                    name = sub.attrib.get("text") or ""
                elif desc == "store item price":
                    price = sub.attrib.get("text") or ""
            if name or price:
                cards.append({"name": name, "price": price})
        return cards

    def product_cards(self, total: int = 6, max_swipes: int = 4) -> List[Dict[str, str]]:
        """收集全部商品卡片（名称 + 价格），兼容 FlatList 虚拟化：屏幕放不下时自动上滑采集。

        返回顺序与页面展示顺序一致（按名称去重合并，因为商品名唯一而价格可能重复）。
        """
        order: List[str] = []
        cards: Dict[str, Dict[str, str]] = {}

        def absorb() -> None:
            for card in self._cards_from_source(self.page_source()):
                name, price = card["name"], card["price"]
                if name and name not in cards:
                    order.append(name)
                    cards[name] = {"name": name, "price": price}
                elif name and not cards[name]["price"] and price:
                    cards[name] = {"name": name, "price": price}

        absorb()
        for _ in range(max_swipes):
            if len(order) >= total and all(c["price"] for c in cards.values()):
                break
            self.swipe_up(0.45)
            time.sleep(0.6)
            absorb()

        # 回到列表顶部，避免影响后续点击
        for _ in range(max_swipes):
            self.swipe_down(0.6)
            time.sleep(0.35)
        return [cards[name] for name in order]

    def product_names(self, total: int = 6) -> List[str]:
        return [c["name"] for c in self.product_cards(total=total)]

    def product_prices(self, total: int = 6) -> List[str]:
        return [c["price"] for c in self.product_cards(total=total)]

    def visible_product_names(self) -> List[str]:
        """当前屏幕可见的商品名称（不做滚动）。"""
        return self.texts(self.PRODUCT_NAMES)

    def visible_product_prices(self) -> List[str]:
        return self.texts(self.PRODUCT_PRICES)

    # ---------------- 跳转 ----------------
    def scroll_to_top(self) -> "CatalogPage":
        for _ in range(2):
            self.swipe_down(0.6)
            time.sleep(0.3)
        return self

    def open_product(self, name: str):
        """点击商品名称进入商品详情页；商品在屏幕外时自动滑动查找。"""
        from pages.product_page import ProductPage

        locator = f"text={name}"
        if not self.is_visible(locator):
            self.scroll_to_top()
            for _ in range(4):
                if self.is_visible(locator):
                    break
                self.swipe_up(0.45)
                time.sleep(0.5)
        self.click(locator)
        return ProductPage(self.driver).wait_loaded()
