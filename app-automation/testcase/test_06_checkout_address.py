# -*- coding: utf-8 -*-
"""F 组：结算第一步 —— 收货地址（9 条）。

F01 未登录点击 Proceed To Checkout 被重定向到登录页，登录成功后进入收货地址页
F02 空表单直接提交：5 个必填项全部展示对应错误提示，且不会进入支付页
F03~F07 仅缺少某一个必填项提交（参数化 5 条，数据来自 data/address.yaml -> required_fields）
F08 填写合法收货地址提交进入支付页
F09 地址表单 7 个字段回显正确，提交后进入支付页
"""
import allure
import pytest

from core.assertions import UIAssert
from core.data_loader import load_yaml
from pages.checkout_address_page import FIELD_ORDER, CheckoutAddressPage
from pages.checkout_payment_page import CheckoutPaymentPage
from pages.login_page import LoginPage
from pages.shop_flow import prepare_cart

ADDRESS_DATA = load_yaml("data/address.yaml")
ADDRESS = ADDRESS_DATA["valid"]
REQUIRED_FIELDS = ADDRESS_DATA["required_fields"]
USERS = load_yaml("data/login.yaml")["accounts"]

BACKPACK = "Sauce Labs Backpack"


@allure.feature("结算-收货地址")
class TestCheckoutAddress:

    @allure.story("结算登录拦截")
    @allure.title("F01 未登录点击 Proceed To Checkout 跳转登录页，登录成功后进入收货地址页")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_checkout_requires_login_then_lands_on_address_page(self, catalog):
        cart = prepare_cart(catalog.driver, [(BACKPACK, 1)])
        cart.proceed_to_checkout()

        login = LoginPage(catalog.driver).wait_loaded()
        UIAssert.visible(login, LoginPage.PAGE_MARKER, message="未登录结算被重定向到登录页")
        UIAssert.visible(login, LoginPage.USERNAME)
        UIAssert.visible(login, LoginPage.PASSWORD)
        login.login(USERS["standard"]["username"], USERS["standard"]["password"])

        address = CheckoutAddressPage(catalog.driver)
        address.wait_loaded()
        UIAssert.visible(address, CheckoutAddressPage.PAGE_MARKER)
        UIAssert.text_equals(address, address.HEADER_TITLE, "Checkout")
        UIAssert.text_equals(address, address.SUBTITLE, "Enter a shipping address")

    @allure.story("必填校验")
    @allure.title("F02 收货地址空表单提交：5 个必填项均提示错误且停留在当前页")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_empty_address_submit_shows_all_required_errors(self, checkout_address_page):
        page = checkout_address_page
        page.submit()

        UIAssert.visible(page, CheckoutAddressPage.PAGE_MARKER, message="校验失败停留在收货地址页")
        UIAssert.not_visible(page, CheckoutPaymentPage.PAGE_MARKER, message="校验失败不进入支付页")
        for field in REQUIRED_FIELDS:
            UIAssert.text_equals(page, page.error_locator(field["key"]), field["error"])

    @allure.story("必填校验")
    @allure.title("F03~F07 收货地址仅缺少单个必填项提交：展示该字段对应错误并停留在当前页")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("field", REQUIRED_FIELDS, ids=[f["key"] for f in REQUIRED_FIELDS])
    def test_missing_single_required_field_shows_error(self, checkout_address_page, field):
        page = checkout_address_page
        partial = dict(ADDRESS)
        partial[field["key"]] = ""
        page.fill_address(partial)
        page.submit()

        UIAssert.text_equals(page, page.error_locator(field["key"]), field["error"])
        UIAssert.visible(page, CheckoutAddressPage.PAGE_MARKER, message="缺少必填项不能进入支付页")
        UIAssert.not_visible(page, CheckoutPaymentPage.PAGE_MARKER)

    @allure.story("正向提交")
    @allure.title("F08 填写合法收货地址并提交：进入支付页并展示对应标题")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_valid_address_submit_goes_to_payment_page(self, payment_page):
        UIAssert.visible(payment_page, CheckoutPaymentPage.PAGE_MARKER)
        UIAssert.text_equals(payment_page, payment_page.SUBTITLE, "Enter a payment method")
        UIAssert.not_visible(payment_page, CheckoutAddressPage.PAGE_MARKER, message="提交后离开收货地址页")

    @allure.story("表单输入")
    @allure.title("F09 收货地址 7 个字段输入后回显正确，提交后进入支付页")
    @allure.severity(allure.severity_level.NORMAL)
    def test_address_fields_echo_input_values(self, checkout_address_page):
        page = checkout_address_page
        page.fill_address(ADDRESS)

        for key in FIELD_ORDER:
            UIAssert.text_equals(page, page.field_locator(key), ADDRESS[key], message=f"字段 {key} 回显")

        page.submit()
        payment = CheckoutPaymentPage(page.driver)
        payment.wait_loaded()
        UIAssert.visible(payment, CheckoutPaymentPage.PAGE_MARKER)
