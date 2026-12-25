# -*- coding: utf-8 -*-
"""H 组：结算第三、四步 —— 订单确认与完成（4 条）。

H01 订单确认页商品行、件数与合计（商品价 + $5.99 运费）
H02 收货地址与支付信息区块展示正确（地址按 App 格式合并，支付信息按格式化后卡号与有效期展示）
H03 上滑后展示账单地址（与收货地址相同）与配送方式（DHL Standard Delivery / $5.99）
H04 点击 Place Order 完成下单：进入完成页、购物车角标清空，Continue Shopping 返回首页且购物车为空
"""
import allure
import pytest

from core.assertions import UIAssert
from core.data_loader import load_yaml
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.checkout_complete_page import CheckoutCompletePage
from pages.checkout_review_page import CheckoutReviewPage

ADDRESS = load_yaml("data/address.yaml")["valid"]
PAYMENT = load_yaml("data/payment.yaml")["valid"]

BACKPACK = "Sauce Labs Backpack"


def _formatted_card_number() -> str:
    raw = PAYMENT["card_number"]
    return " ".join(raw[i:i + 4] for i in range(0, len(raw), 4))


@allure.feature("结算-订单确认与完成")
class TestCheckoutReview:

    @allure.story("订单确认")
    @allure.title("H01 订单确认页展示商品行、件数与合计：Backpack 1 件，商品 $29.99 + 运费 $5.99 = $35.98")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_review_page_shows_items_and_totals(self, review_page):
        page = review_page
        UIAssert.visible(page, CheckoutReviewPage.PAGE_MARKER)
        UIAssert.text_equals(page, page.HEADER_TITLE, "Checkout")
        UIAssert.text_equals(page, page.SUBTITLE, "Review your order")
        UIAssert.texts_equal(page, CheckoutReviewPage.ROW_LABELS, [BACKPACK])
        UIAssert.texts_equal(page, CheckoutReviewPage.ROW_PRICES, ["$29.99"])
        UIAssert.text_equals(page, CheckoutReviewPage.TOTAL_NUMBER, "1 item")
        UIAssert.text_equals(page, CheckoutReviewPage.TOTAL_PRICE, "$35.98", message="商品价 + 运费 $5.99")
        UIAssert.enabled(page, CheckoutReviewPage.PLACE_ORDER)

    @allure.story("订单确认")
    @allure.title("H02 订单确认页展示收货地址与支付信息区块，内容与填写数据一致")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_review_page_shows_delivery_address_and_payment_info(self, review_page):
        page = review_page
        expected_address = [
            "Delivery Address",
            ADDRESS["full_name"],
            f'{ADDRESS["address_line1"]}, {ADDRESS["address_line2"]}',
            f'{ADDRESS["city"]}, {ADDRESS["state"]}',
            f'{ADDRESS["country"]}, {ADDRESS["zip"]}',
        ]
        UIAssert.value_equals(page, page.delivery_address_texts(), expected_address, "收货地址区块")

        expected_payment = [
            "Payment Method",
            PAYMENT["cardholder"],
            _formatted_card_number(),
            "Exp: 12/30",
        ]
        UIAssert.value_equals(page, page.payment_info_texts(), expected_payment, "支付信息区块")

    @allure.story("订单确认")
    @allure.title("H03 订单确认页上滑后展示账单地址（同收货地址）与配送方式（DHL Standard Delivery $5.99）")
    @allure.severity(allure.severity_level.NORMAL)
    def test_review_page_shows_billing_and_delivery_details(self, review_page):
        page = review_page.scroll_to_extra_info()
        UIAssert.texts_equal(
            page,
            CheckoutReviewPage.BILLING_ADDRESS,
            ["Billing address is the same as shipping address"],
        )
        UIAssert.texts_equal(
            page,
            CheckoutReviewPage.DELIVERY_DETAILS,
            ["DHL Standard Delivery", "$5.99", "Estimated to arrive within 3 weeks."],
        )

    @allure.story("提交订单")
    @allure.title("H04 点击 Place Order 完成下单：进入完成页、购物车清空，Continue Shopping 返回首页且购物车为空")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_place_order_completes_and_clears_cart(self, review_page):
        complete = review_page.place_order()
        UIAssert.visible(complete, CheckoutCompletePage.PAGE_MARKER)
        UIAssert.visible(complete, CheckoutCompletePage.TITLE)
        UIAssert.visible(complete, CheckoutCompletePage.THANKS)
        UIAssert.visible(complete, CheckoutCompletePage.ON_THE_WAY)
        UIAssert.not_visible(complete, complete.CART_BADGE_TEXT, message="下单后购物车角标清空")

        catalog = complete.continue_shopping()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)
        UIAssert.not_visible(catalog, catalog.CART_BADGE_TEXT, message="回到首页后角标仍为空")
        cart = catalog.open_cart()
        UIAssert.count(cart, CartPage.ROWS, 0, message="下单后购物车为空")
        UIAssert.text_equals(cart, cart.HEADER_TITLE, "No Items")
