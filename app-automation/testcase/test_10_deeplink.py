# -*- coding: utf-8 -*-
"""D 组：深链（Deep Link）直达页面（4 条）。

被测 App 支持 mydemoapprn:// 深链，可在启动后直接跳到指定页面：
D01 product-details/2                      -> 进入商品详情页并展示对应商品信息
D02 product-details/999                    -> 未知商品展示缺省页，可点击 Go to Catalog 返回首页
D03 cart/id=1&amount=2&color=black,id=2&amount=1&color=black -> 购物车按深链参数还原两行商品
D04 checkout-review-order/id=1&amount=2&color=black         -> 订单确认页按深链参数计算合计（含运费）

说明：深链绕过常规前置步骤，用于验证参数解析与直达页面的健壮性；每条用例前 Driver 已重置 App。
"""
import allure

from core.assertions import UIAssert
from core.device import open_deep_link
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.checkout_review_page import CheckoutReviewPage
from pages.product_page import ProductPage


@allure.feature("深链 Deeplink")
class TestDeepLink:

    @allure.story("商品深链")
    @allure.title("D01 深链 product-details/2：直达 Sauce Labs Bike Light 详情页，价格与描述正确")
    @allure.severity(allure.severity_level.NORMAL)
    def test_deeplink_product_detail(self, catalog):
        open_deep_link(catalog.driver, "mydemoapprn://product-details/2")

        product = ProductPage(catalog.driver).wait_loaded()
        UIAssert.visible(product, ProductPage.PAGE_MARKER)
        UIAssert.text_equals(product, product.HEADER_TITLE, "Sauce Labs Bike Light")
        UIAssert.text_equals(product, ProductPage.PRICE, "$9.99")
        UIAssert.text_contains(product, ProductPage.DESCRIPTION, "red light isn't the desired state in testing")
        UIAssert.enabled(product, ProductPage.ADD_TO_CART)

    @allure.story("商品深链")
    @allure.title("D02 深链 product-details/999：未知商品展示缺省提示，点击 Go to Catalog 返回商品列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_deeplink_unknown_product_shows_fallback(self, catalog):
        open_deep_link(catalog.driver, "mydemoapprn://product-details/999")

        product = ProductPage(catalog.driver).wait_loaded()
        UIAssert.visible(product, ProductPage.GO_TO_CATALOG)
        UIAssert.source_contains(product, "We can't find")

        product.click(ProductPage.GO_TO_CATALOG)
        catalog = CatalogPage(product.driver).wait_loaded()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.text_equals(catalog, catalog.HEADER_TITLE, "Products")

    @allure.story("购物车深链")
    @allure.title("D03 深链 cart 带两件商品：购物车还原 2 行（Backpack×2、Bike Light×1），合计 3 件 $69.97")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_deeplink_cart_restores_items(self, catalog):
        url = "mydemoapprn://cart/id=1&amount=2&color=black,id=2&amount=1&color=black"
        open_deep_link(catalog.driver, url)

        cart = CartPage(catalog.driver).wait_loaded()
        UIAssert.visible(cart, CartPage.PAGE_MARKER)
        UIAssert.count(cart, CartPage.ROWS, 2)
        UIAssert.texts_equal(cart, CartPage.LABELS, ["Sauce Labs Backpack", "Sauce Labs Bike Light"])
        UIAssert.texts_equal(cart, CartPage.PRICES, ["$29.99", "$9.99"])
        UIAssert.texts_equal(cart, CartPage.COUNTER_VALUES, ["2", "1"])
        UIAssert.text_equals(cart, CartPage.TOTAL_NUMBER, "3 items")
        UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$69.97")

    @allure.story("订单深链")
    @allure.title("D04 深链 checkout-review-order 数量 2：订单确认页合计 2 件 $65.97（29.99×2 + 5.99 运费）")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_deeplink_review_order_total(self, catalog):
        url = "mydemoapprn://checkout-review-order/id=1&amount=2&color=black"
        open_deep_link(catalog.driver, url)

        review = CheckoutReviewPage(catalog.driver).wait_loaded()
        UIAssert.visible(review, CheckoutReviewPage.PAGE_MARKER)
        UIAssert.texts_equal(review, CheckoutReviewPage.ROW_LABELS, ["Sauce Labs Backpack"])
        UIAssert.text_equals(review, CheckoutReviewPage.TOTAL_NUMBER, "2 items")
        UIAssert.text_equals(review, CheckoutReviewPage.TOTAL_PRICE, "$65.97")
        UIAssert.enabled(review, CheckoutReviewPage.PLACE_ORDER)
