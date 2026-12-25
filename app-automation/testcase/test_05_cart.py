# -*- coding: utf-8 -*-
"""E 组：购物车（6 条）。

覆盖：单商品行展示与合计、行内加减数量、减到 0 自动移除、多商品多行合计、
移除其中一行保留另一行、Remove Item 清空购物车回到空态。
"""
import allure
import pytest

from core.assertions import UIAssert
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.shop_flow import add_to_cart, prepare_cart

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@allure.feature("购物车")
class TestCart:

    @allure.story("购物车列表")
    @allure.title("E01 加购 1 件 Backpack：购物车展示 1 行商品，数量/合计/角标正确")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_cart_single_item_shows_row_and_totals(self, catalog):
        add_to_cart(catalog.driver, BACKPACK)
        cart = CatalogPage(catalog.driver).wait_loaded().open_cart()

        UIAssert.visible(cart, CartPage.PAGE_MARKER)
        UIAssert.text_equals(cart, cart.HEADER_TITLE, "My Cart")
        UIAssert.count(cart, CartPage.ROWS, 1)
        UIAssert.texts_equal(cart, CartPage.LABELS, [BACKPACK])
        UIAssert.texts_equal(cart, CartPage.PRICES, ["$29.99"])
        UIAssert.texts_equal(cart, CartPage.COUNTER_VALUES, ["1"])
        UIAssert.text_equals(cart, CartPage.TOTAL_NUMBER, "1 item")
        UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$29.99")
        UIAssert.text_equals(cart, cart.CART_BADGE_TEXT, "1")

    @allure.story("数量增减")
    @allure.title("E02 购物车内点击 + 号：数量 1→2，合计 $29.99→$59.98，角标同步为 2")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_cart_increase_quantity_updates_totals_and_badge(self, catalog):
        cart = prepare_cart(catalog.driver, [(BACKPACK, 1)])
        UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$29.99")

        cart.increase_item(0)
        UIAssert.texts_equal(cart, CartPage.COUNTER_VALUES, ["2"])
        UIAssert.text_equals(cart, CartPage.TOTAL_NUMBER, "2 items")
        UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$59.98")
        UIAssert.text_equals(cart, cart.CART_BADGE_TEXT, "2")

    @allure.story("数量增减")
    @allure.title("E03 购物车内点击 - 号将数量减到 0：该行自动移除并展示空态")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_cart_decrease_quantity_to_zero_removes_row(self, catalog):
        cart = prepare_cart(catalog.driver, [(BACKPACK, 1)])

        cart.decrease_item(0)
        UIAssert.text_equals(cart, cart.HEADER_TITLE, "No Items")
        UIAssert.count(cart, CartPage.ROWS, 0)
        UIAssert.visible(cart, CartPage.GO_SHOPPING)

    @allure.story("购物车列表")
    @allure.title("E04 加购 Backpack×2 与 Bike Light×1：两行商品按加购顺序展示，合计 3 件 $69.97")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_cart_multiple_products_show_rows_and_total(self, catalog):
        cart = prepare_cart(catalog.driver, [(BACKPACK, 2), (BIKE_LIGHT, 1)])

        UIAssert.count(cart, CartPage.ROWS, 2)
        UIAssert.texts_equal(cart, CartPage.LABELS, [BACKPACK, BIKE_LIGHT])
        UIAssert.texts_equal(cart, CartPage.PRICES, ["$29.99", "$9.99"])
        UIAssert.texts_equal(cart, CartPage.COUNTER_VALUES, ["2", "1"])
        UIAssert.text_equals(cart, CartPage.TOTAL_NUMBER, "3 items")
        UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$69.97")
        UIAssert.text_equals(cart, cart.CART_BADGE_TEXT, "3")

    @allure.story("移除商品")
    @allure.title("E05 购物车有两行商品时点击 Remove Item 移除第一行，仅保留第二行且合计更新")
    @allure.severity(allure.severity_level.NORMAL)
    def test_cart_remove_one_item_keeps_other(self, catalog):
        cart = prepare_cart(catalog.driver, [(BACKPACK, 1), (BIKE_LIGHT, 1)])

        cart.remove_item(0)
        UIAssert.count(cart, CartPage.ROWS, 1)
        UIAssert.texts_equal(cart, CartPage.LABELS, [BIKE_LIGHT])
        UIAssert.text_equals(cart, CartPage.TOTAL_NUMBER, "1 item")
        UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$9.99")

    @allure.story("移除商品")
    @allure.title("E06 购物车仅 1 件商品时点击 Remove Item：清空购物车并隐藏角标")
    @allure.severity(allure.severity_level.NORMAL)
    def test_cart_remove_last_item_shows_empty_state(self, catalog):
        cart = prepare_cart(catalog.driver, [(BACKPACK, 1)])

        cart.remove_item(0)
        UIAssert.count(cart, CartPage.ROWS, 0)
        UIAssert.text_equals(cart, cart.HEADER_TITLE, "No Items")
        UIAssert.visible(cart, CartPage.GO_SHOPPING)
        UIAssert.not_visible(cart, cart.CART_BADGE_TEXT, message="清空后角标数字消失")
