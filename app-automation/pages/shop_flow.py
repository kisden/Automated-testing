# -*- coding: utf-8 -*-
"""跨页面业务流：把多个页面对象组合成可复用的前置流程（供 conftest fixture 与用例调用）。"""
from __future__ import annotations

from typing import List, Tuple

import allure

from core.data_loader import load_yaml
from pages.cart_page import CartPage
from pages.catalog_page import CatalogPage
from pages.checkout_address_page import CheckoutAddressPage
from pages.checkout_payment_page import CheckoutPaymentPage
from pages.checkout_review_page import CheckoutReviewPage
from pages.login_page import LoginPage

# 公共测试数据（也允许用例直接加载 YAML 覆盖）
USERS = load_yaml("data/login.yaml")["accounts"]
ADDRESS = load_yaml("data/address.yaml")["valid"]
PAYMENT = load_yaml("data/payment.yaml")["valid"]


def add_to_cart(driver, product_name: str, qty: int = 1) -> CatalogPage:
    """从商品列表进入商品详情，选择数量并加入购物车，再返回商品列表。"""
    with allure.step(f"加购商品：{product_name} × {qty}"):
        catalog = CatalogPage(driver).wait_loaded()
        product = catalog.open_product(product_name)
        if qty > 1:
            product.increase(qty - 1)
        product.add_to_cart()
        product.press_back()
        catalog = CatalogPage(driver).wait_loaded()
    return catalog


def add_products(driver, items: List[Tuple[str, int]]) -> CatalogPage:
    """依次加购多个商品：[(商品名, 数量), ...]。"""
    for name, qty in items:
        add_to_cart(driver, name, qty)
    return CatalogPage(driver).wait_loaded()


def prepare_cart(driver, items: List[Tuple[str, int]]) -> CartPage:
    """加购指定商品并进入购物车页。"""
    add_products(driver, items)
    with allure.step("点击购物车角标进入购物车页"):
        return CatalogPage(driver).wait_loaded().open_cart()


def prepare_login_page_from_drawer(driver) -> LoginPage:
    """从首页打开侧边菜单 -> Log In，进入登录页。"""
    with allure.step("打开侧边菜单进入登录页"):
        return CatalogPage(driver).wait_loaded().open_menu().open_login()


def prepare_checkout(driver, product: str = "Sauce Labs Backpack", qty: int = 1) -> CheckoutAddressPage:
    """结算主流程前置：加购商品 -> 去结算 -> 登录（未登录被重定向到登录页）-> 收货地址页。"""
    cart = prepare_cart(driver, [(product, qty)])
    with allure.step("点击 Proceed To Checkout（未登录跳转登录页）"):
        cart.proceed_to_checkout()
    login = LoginPage(driver).wait_loaded()
    with allure.step("结算流程中登录标准账号"):
        login.login(USERS["standard"]["username"], USERS["standard"]["password"])
    address = CheckoutAddressPage(driver)
    address.wait_loaded(timeout=20)
    return address


def submit_valid_address(address_page: CheckoutAddressPage) -> CheckoutPaymentPage:
    """填写合法收货地址并提交，返回支付页。"""
    with allure.step("填写合法收货地址并点击 To Payment"):
        address_page.fill_address(ADDRESS)
        address_page.submit()
    payment = CheckoutPaymentPage(address_page.driver)
    payment.wait_loaded()
    return payment


def submit_valid_payment(payment_page: CheckoutPaymentPage) -> CheckoutReviewPage:
    """填写合法支付信息并提交，返回订单确认页。"""
    with allure.step("填写合法支付信息并点击 Review Order"):
        payment_page.fill_card(PAYMENT)
        payment_page.submit()
    review = CheckoutReviewPage(payment_page.driver)
    review.wait_loaded()
    return review
