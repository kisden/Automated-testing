# -*- coding: utf-8 -*-
"""L 组：登录（7 条）。

L01 标准账号登录成功（含登录页元素检查）
L02 点击账号列表自动填充后登录成功
L03~L07 异常登录（数据来自 data/login.yaml -> negative_cases）：
    锁定账号 / 密码错误 / 用户名不存在 / 用户名为空 / 密码为空
"""
import allure
import pytest

from core.assertions import UIAssert
from core.data_loader import load_yaml
from pages.catalog_page import CatalogPage
from pages.login_page import LoginPage

LOGIN_DATA = load_yaml("data/login.yaml")
USERS = LOGIN_DATA["accounts"]
NEGATIVE_CASES = LOGIN_DATA["negative_cases"]


@allure.feature("登录")
class TestLogin:

    @allure.story("正向登录")
    @allure.title("L01 登录页元素完整，使用标准账号登录成功后返回商品列表")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_standard_account_login_success(self, catalog):
        login = catalog.open_menu().open_login()
        UIAssert.visible(login, LoginPage.PAGE_MARKER)
        UIAssert.text_equals(login, login.HEADER_TITLE, "Login")
        UIAssert.visible(login, LoginPage.USERNAME)
        UIAssert.visible(login, LoginPage.PASSWORD)
        UIAssert.visible(login, LoginPage.LOGIN_BUTTON)
        UIAssert.visible(login, LoginPage.AUTOFILL_STANDARD)
        UIAssert.visible(login, LoginPage.AUTOFILL_LOCKED)
        UIAssert.source_contains(login, "Select a username and password from the list below")

        login.login(USERS["standard"]["username"], USERS["standard"]["password"])
        catalog = CatalogPage(login.driver).wait_loaded()
        UIAssert.visible(catalog, CatalogPage.PAGE_MARKER, message="登录成功后回到商品列表")
        UIAssert.not_visible(catalog, LoginPage.PAGE_MARKER, message="登录成功后离开登录页")

    @allure.story("自动填充")
    @allure.title("L02 点击标准账号自动填充：用户名正确、密码掩码显示，提交后登录成功")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_autofill_standard_account_and_login(self, catalog):
        login = catalog.open_menu().open_login()
        login.autofill_standard()
        UIAssert.text_equals(login, LoginPage.USERNAME, USERS["standard"]["username"])
        UIAssert.text_matches(login, LoginPage.PASSWORD, r"^[•●*]{6,}$", message="密码以掩码显示")
        login.submit()

        CatalogPage(login.driver).wait_loaded()
        UIAssert.not_visible(login, LoginPage.PAGE_MARKER, message="登录成功后离开登录页")

    @allure.story("异常登录")
    @allure.title("L03~L07 异常登录：展示对应错误提示并停留在登录页")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("case", NEGATIVE_CASES, ids=[c["case_id"] for c in NEGATIVE_CASES])
    def test_negative_login_shows_error(self, catalog, case):
        error_locator = {
            "generic": LoginPage.GENERIC_ERROR,
            "username": LoginPage.USERNAME_ERROR,
            "password": LoginPage.PASSWORD_ERROR,
        }[case["error_type"]]

        login = catalog.open_menu().open_login()
        with allure.step(f"{case['case_id']} {case['title']}"):
            login.login(case["username"], case["password"])

        UIAssert.text_equals(login, error_locator, case["expected_error"])
        UIAssert.visible(login, LoginPage.PAGE_MARKER, message="登录失败后停留在登录页")
