# -*- coding: utf-8 -*-
"""A 组：启动与导航（3 条）。

覆盖：冷启动首页展示、侧边菜单 12 项及返回、空购物车空态与 Go Shopping 返回。
"""
import allure
import pytest

from core.assertions import UIAssert
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage


@allure.feature("启动与导航")
class TestNavigation:

    @allure.story("首页启动")
    @allure.title("A01 冷启动进入商品列表页：标题/排序/购物车入口/商品卡片展示正常")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_app_launch_shows_catalog_home(self, catalog):
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.text_equals(catalog, catalog.HEADER_TITLE, "Products")
        UIAssert.visible(catalog, CatalogPage.SORT_BUTTON)
        UIAssert.visible(catalog, catalog.CART_BADGE)
        UIAssert.visible(catalog, CatalogPage.PRODUCT_NAMES)
        UIAssert.not_visible(catalog, catalog.CART_BADGE_TEXT, message="空购物车不显示角标数字")

    @allure.story("侧边菜单")
    @allure.title("A02 侧边菜单展示 12 个菜单项，点击 Catalog 返回商品列表")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_menu_drawer_shows_all_items_and_catalog_returns(self, catalog):
        menu = catalog.open_menu()
        UIAssert.visible(menu, menu.PAGE_MARKER, message="抽屉菜单已展开")
        for key in menu.item_keys():
            UIAssert.visible(menu, menu.ITEMS[key], message=f"菜单项 {key}")
        for label in menu.LABELS.values():
            UIAssert.source_contains(catalog, label, message=f"菜单文案 {label}")

        catalog = menu.open_catalog()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.not_visible(catalog, menu.PAGE_MARKER, message="抽屉菜单已关闭")
        UIAssert.text_equals(catalog, catalog.HEADER_TITLE, "Products")

    @allure.story("购物车入口")
    @allure.title("A03 空购物车展示空态，点击 Go Shopping 返回商品列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_empty_cart_shows_empty_state_and_go_shopping(self, catalog):
        cart = catalog.open_cart()
        UIAssert.visible(cart, CartPage.PAGE_MARKER)
        UIAssert.text_equals(cart, cart.HEADER_TITLE, "No Items")
        UIAssert.count(cart, CartPage.ROWS, 0, message="空购物车无商品行")
        UIAssert.visible(cart, CartPage.GO_SHOPPING)
        UIAssert.not_visible(cart, CartPage.PROCEED, message="空购物车不展示去结算按钮")
        UIAssert.source_contains(cart, "Oh no! Your cart is empty.")

        catalog = cart.go_shopping()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.text_equals(catalog, catalog.HEADER_TITLE, "Products")
