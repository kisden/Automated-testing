# -*- coding: utf-8 -*-
"""C 组：商品详情与加购（6 条）。

覆盖：详情页信息展示（2 条）、数量计数器边界（2 条）、颜色选择带入购物车、加购后角标数量。
"""
import allure
import pytest

from core.assertions import UIAssert
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.product_page import ProductPage

BACKPACK = "Sauce Labs Backpack"
FLEECE_JACKET = "Sauce Labs Fleece Jacket"


@allure.feature("商品详情与加购")
class TestProductDetail:

    @allure.story("详情展示")
    @allure.title("C01 进入 Sauce Labs Backpack 详情页：标题/价格/描述/颜色/默认数量/加购按钮正常")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_backpack_detail_shows_info(self, catalog):
        product = catalog.open_product(BACKPACK)
        UIAssert.visible(product, ProductPage.PAGE_MARKER)
        UIAssert.text_equals(product, product.HEADER_TITLE, BACKPACK)
        UIAssert.text_equals(product, ProductPage.PRICE, "$29.99")
        UIAssert.text_contains(product, ProductPage.DESCRIPTION, "carry.allTheThings()")
        UIAssert.visible(product, ProductPage.HIGHLIGHTS)
        UIAssert.count(product, ProductPage.COLOR_CIRCLES, 4, message="Backpack 提供 4 种颜色")
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "1", message="默认数量为 1")
        UIAssert.enabled(product, ProductPage.ADD_TO_CART)

    @allure.story("详情展示")
    @allure.title("C02 进入 Sauce Labs Fleece Jacket 详情页：标题/价格/描述/颜色数量正确")
    @allure.severity(allure.severity_level.NORMAL)
    def test_fleece_jacket_detail_shows_info(self, catalog):
        product = catalog.open_product(FLEECE_JACKET)
        UIAssert.visible(product, ProductPage.PAGE_MARKER)
        UIAssert.text_equals(product, product.HEADER_TITLE, FLEECE_JACKET)
        UIAssert.text_equals(product, ProductPage.PRICE, "$49.99")
        UIAssert.text_contains(product, ProductPage.DESCRIPTION, "quarter-zip fleece jacket")
        UIAssert.count(product, ProductPage.COLOR_CIRCLES, 1, message="Fleece Jacket 仅 1 种颜色")

    @allure.story("数量计数器")
    @allure.title("C03 数量计数器：默认 1，点击 + 两次为 3，再点击 - 一次为 2")
    @allure.severity(allure.severity_level.NORMAL)
    def test_quantity_counter_increase_and_decrease(self, catalog):
        product = catalog.open_product(BACKPACK)
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "1")
        product.increase(2)
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "3")
        product.decrease(1)
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "2")

    @allure.story("数量计数器")
    @allure.title("C04 数量减到 0 时 Add To Cart 按钮禁用，数量恢复到 1 后重新可用")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_quantity_zero_disables_add_to_cart(self, catalog):
        product = catalog.open_product(BACKPACK)
        product.decrease(1)
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "0")
        UIAssert.disabled(product, ProductPage.ADD_TO_CART, message="数量为 0 时禁止加购")
        UIAssert.attribute_equals(product, ProductPage.ADD_TO_CART, "enabled", "false", message="数量为 0")

        product.increase(1)
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "1")
        UIAssert.enabled(product, ProductPage.ADD_TO_CART, message="数量恢复为 1 后可加购")
        UIAssert.attribute_equals(product, ProductPage.ADD_TO_CART, "enabled", "true", message="数量恢复为 1")

    @allure.story("颜色选择")
    @allure.title("C05 选择蓝色后加购，购物车行展示所选颜色（blue circle）")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_selected_color_is_carried_to_cart(self, catalog):
        product = catalog.open_product(BACKPACK)
        UIAssert.visible(product, ProductPage.COLOR_CIRCLE.format(color="blue"))
        product.select_color("blue")
        product.add_to_cart()
        product.press_back()

        catalog = CatalogPage(product.driver).wait_loaded()
        cart = catalog.open_cart()
        UIAssert.count(cart, CartPage.ROWS, 1)
        UIAssert.texts_equal(cart, CartPage.LABELS, [BACKPACK])
        UIAssert.visible(cart, "~blue circle", message="购物车展示所选蓝色")

    @allure.story("加入购物车")
    @allure.title("C06 详情页选择数量 3 加入购物车，详情页与首页角标均显示 3")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_add_to_cart_updates_badge_by_quantity(self, catalog):
        product = catalog.open_product(BACKPACK)
        product.increase(2)
        UIAssert.text_equals(product, ProductPage.COUNTER_VALUE, "3")
        product.add_to_cart()
        UIAssert.text_equals(product, product.CART_BADGE_TEXT, "3", message="详情页角标显示 3")

        product.press_back()
        catalog = CatalogPage(product.driver).wait_loaded()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.text_equals(catalog, catalog.CART_BADGE_TEXT, "3", message="首页角标显示 3")
