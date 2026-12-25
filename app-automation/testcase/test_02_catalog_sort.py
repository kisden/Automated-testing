# -*- coding: utf-8 -*-
"""B 组：商品列表与排序（5 条）。

被测 App 首页为 2 列 FlatList 商品网格（6 个商品）。屏幕高度有限时 FlatList 会虚拟化，
第 5/6 个商品的节点可能不在当前页面源码中，因此「整表顺序」用 CatalogPage.product_cards()
滚动聚合后的完整列表断言；同时再用 UIAssert.texts_sorted 对当前屏幕可见部分做一次有序性校验。
"""
import allure
import pytest

from core.assertions import UIAssert
from core.data_loader import load_yaml
from pages.catalog_page import CatalogPage

CATALOG_DATA = load_yaml("data/catalog.yaml")
ORDERS = CATALOG_DATA["orders"]


def _price(text: str) -> float:
    return float(text.replace("$", ""))


def _cards(catalog):
    return catalog.product_cards(total=len(CATALOG_DATA["products"]))


def _assert_order(catalog, key: str) -> None:
    """断言当前商品列表的名称与价格序列完全等于 YAML 中的期望顺序。"""
    order = ORDERS[key]
    cards = _cards(catalog)
    names = [c["name"] for c in cards]
    prices = [c["price"] for c in cards]
    UIAssert.value_equals(catalog, names, order["names"], f"【{order['option']}】商品名称顺序")
    UIAssert.value_equals(catalog, prices, order["prices"], f"【{order['option']}】商品价格顺序")


@allure.feature("商品列表与排序")
class TestCatalogSort:

    @allure.story("排序弹窗")
    @allure.title("B01 排序弹窗展示 4 种排序方式与当前选中标记，选择后弹窗关闭")
    @allure.severity(allure.severity_level.NORMAL)
    def test_sort_modal_shows_four_options(self, catalog):
        catalog.open_sort_modal()
        UIAssert.visible(catalog, CatalogPage.SORT_MODAL)
        UIAssert.source_contains(catalog, "Sort by:")
        for key, locator in CatalogPage.SORT_OPTIONS.items():
            UIAssert.visible(catalog, locator, message=f"排序选项 {key}")
        for label in CatalogPage.SORT_LABELS.values():
            UIAssert.source_contains(catalog, label, message=f"排序文案 {label}")
        UIAssert.visible(catalog, "~active option", message="当前排序方式标记")

        catalog.click(CatalogPage.SORT_OPTIONS["name_asc"])
        UIAssert.not_visible(catalog, CatalogPage.SORT_MODAL, message="选择后弹窗关闭")

    @allure.story("默认排序")
    @allure.title("B02 默认排序为 Name - Ascending，6 个商品的名称与价格展示正确")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_default_order_is_name_ascending(self, catalog):
        _assert_order(catalog, "name_asc")

    @allure.story("名称排序")
    @allure.title("B03 切换 Name - Descending 后商品名称按名称降序排列")
    @allure.severity(allure.severity_level.NORMAL)
    def test_sort_by_name_descending(self, catalog):
        catalog.sort_by("name_desc")
        _assert_order(catalog, "name_desc")
        UIAssert.texts_sorted(catalog, CatalogPage.PRODUCT_NAMES, descending=True)

    @allure.story("价格排序")
    @allure.title("B04 切换 Price - Ascending 后商品按价格升序排列")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_sort_by_price_ascending(self, catalog):
        catalog.sort_by("price_asc")
        _assert_order(catalog, "price_asc")
        UIAssert.texts_sorted(catalog, CatalogPage.PRODUCT_PRICES, descending=False, parser=_price)

    @allure.story("价格排序")
    @allure.title("B05 切换 Price - Descending 后商品按价格降序排列")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_sort_by_price_descending(self, catalog):
        catalog.sort_by("price_desc")
        _assert_order(catalog, "price_desc")
        UIAssert.texts_sorted(catalog, CatalogPage.PRODUCT_PRICES, descending=True, parser=_price)
