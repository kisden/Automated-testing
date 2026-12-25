# -*- coding: utf-8 -*-
"""I 组：侧边菜单功能（4 条）。

I01 About 页面展示版本信息与官网入口，返回键回到商品列表
I02 Webview 页面输入非法 URL 提示 "Please provide a correct https url."
I03 Reset App State 点击取消：数据保留（购物车角标仍为 1）
I04 Reset App State 点击确认：提示 "App State has been reset."，购物车被清空
"""
import allure

from core.assertions import UIAssert
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.info_pages import AboutPage, WebviewSelectionPage
from pages.menu_drawer import ALERT_NEGATIVE, RESET_SUCCESS_TEXT
from pages.shop_flow import add_to_cart

BACKPACK = "Sauce Labs Backpack"


@allure.feature("侧边菜单功能")
class TestMenuFeatures:

    @allure.story("About")
    @allure.title("I01 About 页面展示版本号与官网链接，按返回键回到商品列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_about_page_shows_version_and_returns_to_catalog(self, catalog):
        about = catalog.open_menu().open_about()
        UIAssert.visible(about, AboutPage.PAGE_MARKER)
        UIAssert.text_matches(about, AboutPage.VERSION_TEXT, r"^V\.1\.3\.0-build \d+ by$", message="版本号格式")
        UIAssert.visible(about, AboutPage.WEBSITE_LINK)

        about.press_back()
        catalog = CatalogPage(about.driver).wait_loaded()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.not_visible(catalog, AboutPage.PAGE_MARKER, message="返回后离开 About 页")

    @allure.story("Webview")
    @allure.title("I02 Webview 页面输入非法 URL 并点击 Go To Site：提示 Please provide a correct https url.")
    @allure.severity(allure.severity_level.NORMAL)
    def test_webview_invalid_url_shows_error(self, catalog):
        webview = catalog.open_menu().open_webview()
        UIAssert.visible(webview, WebviewSelectionPage.PAGE_MARKER)
        UIAssert.text_equals(webview, WebviewSelectionPage.STILL_TIP, "Enter an HTTPS url.")

        webview.input_url("abc")
        webview.go()
        UIAssert.text_equals(webview, WebviewSelectionPage.ERROR_MESSAGE, "Please provide a correct https url.")
        UIAssert.visible(webview, WebviewSelectionPage.PAGE_MARKER, message="URL 非法时停留在选择页")

    @allure.story("Reset App State")
    @allure.title("I03 Reset App State 点击 CANCEL：弹窗关闭，购物车数据保留")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_reset_app_state_cancel_keeps_cart(self, catalog):
        add_to_cart(catalog.driver, BACKPACK)
        catalog = CatalogPage(catalog.driver).wait_loaded()
        UIAssert.text_equals(catalog, catalog.CART_BADGE_TEXT, "1")

        menu = catalog.open_menu()
        menu.reset_app_state(confirm=False)
        UIAssert.not_visible(menu, ALERT_NEGATIVE, message="确认弹窗已关闭")
        UIAssert.not_visible(menu, RESET_SUCCESS_TEXT, message="未执行重置")

        # 取消后抽屉可能仍然展开，统一先收起抽屉回到首页
        if menu.is_visible(menu.PAGE_MARKER):
            catalog = menu.open_catalog()
        else:
            catalog = CatalogPage(menu.driver).wait_loaded()
        UIAssert.text_equals(catalog, catalog.CART_BADGE_TEXT, "1", message="取消重置后购物车数据保留")

    @allure.story("Reset App State")
    @allure.title("I04 Reset App State 点击 RESET APP：提示 App State has been reset.，购物车被清空")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_reset_app_state_confirm_clears_cart(self, catalog):
        add_to_cart(catalog.driver, BACKPACK)
        catalog = CatalogPage(catalog.driver).wait_loaded()
        UIAssert.text_equals(catalog, catalog.CART_BADGE_TEXT, "1")

        menu = catalog.open_menu()
        menu.reset_app_state(confirm=True)
        catalog = CatalogPage(menu.driver).wait_loaded()
        if menu.is_visible(menu.PAGE_MARKER):
            catalog = menu.open_catalog()

        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.not_visible(catalog, catalog.CART_BADGE_TEXT, message="重置后购物车角标清空")
        cart = catalog.open_cart()
        UIAssert.count(cart, CartPage.ROWS, 0, message="重置后购物车为空")
        UIAssert.text_equals(cart, cart.HEADER_TITLE, "No Items")
