# -*- coding: utf-8 -*-
"""pytest 全局配置与 fixture。

职责：
1. 会话级 Appium driver（整个测试会话复用一条连接，减少反复建连开销）；
2. 用例级状态重置（默认每条用例前 clearApp + 冷启动，保证用例互不依赖）；
3. 业务前置 fixture（收货地址页 / 支付页 / 订单确认页），把长链路前置封装复用；
4. Allure 增强：失败时自动附加 page_source 与 logcat，每条用例结束附加截图，写入 environment.properties；
5. 终端汇总输出。
"""
from __future__ import annotations

import os

import pytest

from core.config import CONFIG
from core.data_loader import load_yaml
from core.device import reset_app_state
from core.driver import create_driver
from core.base_page import BasePage
from core.reporting import (
    attach_logcat,
    attach_page_source,
    attach_screenshot,
    write_environment,
)
from pages.catalog_page import CatalogPage
from pages.checkout_payment_page import CheckoutPaymentPage
from pages.checkout_review_page import CheckoutReviewPage
from pages.shop_flow import (
    ADDRESS,
    PAYMENT,
    prepare_checkout,
    submit_valid_address,
    submit_valid_payment,
)

USERS = load_yaml("data/login.yaml")["accounts"]


# ---------------------------------------------------------------------- #
# 命令行参数
# ---------------------------------------------------------------------- #
def pytest_addoption(parser):
    group = parser.getgroup("app-automation")
    group.addoption(
        "--reset-mode",
        action="store",
        default=None,
        choices=["clear_app", "none"],
        help="用例间状态重置策略：clear_app（默认，清空 App 数据）/ none（不重置，本地调试单条用例用）",
    )
    group.addoption("--udid", action="store", default=None, help="指定设备序列号（adb devices 第一列）")


def pytest_configure(config):
    if config.getoption("--reset-mode"):
        CONFIG["reset"]["mode"] = config.getoption("--reset-mode")
    if config.getoption("--udid"):
        CONFIG["device"]["udid"] = config.getoption("--udid")


# ---------------------------------------------------------------------- #
# Driver 与用例级重置
# ---------------------------------------------------------------------- #
@pytest.fixture(scope="session")
def driver():
    """整个测试会话共享一个 Appium 会话。"""
    try:
        d = create_driver()
    except Exception as exc:  # 给出可操作的排查提示
        pytest.fail(
            "创建 Appium 会话失败，请检查：1) Appium Server 是否已启动；"
            f"2) 模拟器/真机是否在线；3) 配置 {CONFIG['appium']['server_url']}。原始错误: {exc}",
            pytrace=False,
        )
    yield d
    try:
        d.quit()
    except Exception:
        pass


@pytest.fixture(scope="function", autouse=True)
def reset_app(driver):
    """每条用例执行前重置 App 到干净状态并等待首页加载；用例结束附加截图到 Allure。"""
    reset_app_state(driver)
    catalog = CatalogPage(driver)
    catalog.wait_loaded(timeout=CONFIG["timeout"]["app_launch"])
    yield catalog
    # 用例结束（无论通过/失败）都把最后画面附到 Allure，报告可回放每条用例的终态
    attach_screenshot(catalog, name="用例结束截图")


@pytest.fixture(scope="function")
def catalog(reset_app) -> CatalogPage:
    """已重置并加载完成的商品列表页对象。"""
    return reset_app


# ---------------------------------------------------------------------- #
# 业务前置 fixture：长链路复用
# ---------------------------------------------------------------------- #
@pytest.fixture(scope="function")
def checkout_address_page(driver, reset_app) -> "CheckoutAddressPage":  # noqa: F821
    """前置：购物车已有 1 件 Sauce Labs Backpack -> 结算 -> 已登录 -> 停留在收货地址页。"""
    return prepare_checkout(driver)


@pytest.fixture(scope="function")
def payment_page(driver, reset_app, checkout_address_page) -> CheckoutPaymentPage:
    """前置：在收货地址页填写合法地址并提交 -> 停留在支付页。"""
    return submit_valid_address(checkout_address_page)


@pytest.fixture(scope="function")
def review_page(driver, reset_app, payment_page) -> CheckoutReviewPage:
    """前置：在支付页填写合法支付信息并提交 -> 停留在订单确认页。"""
    return submit_valid_payment(payment_page)


# ---------------------------------------------------------------------- #
# Allure 报告增强
# ---------------------------------------------------------------------- #
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """用例 call 阶段失败时，自动把 page_source 与 logcat 附加到 Allure。"""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        d = item.funcargs.get("driver") if hasattr(item, "funcargs") else None
        if d is not None:
            page = BasePage(d)
            attach_page_source(page, name="失败时 page_source")
            attach_logcat(d, name="失败时 logcat（尾部）")


def pytest_sessionfinish(session, exitstatus):
    """写入 environment.properties，供 Allure 报告 Environment 面板展示。"""
    results_dir = getattr(session.config.option, "allure_report_dir", None) or "report/allure-results"
    if not os.path.isabs(results_dir):
        results_dir = os.path.join(str(session.config.rootpath), results_dir)
    write_environment(results_dir)


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """终端汇总：用例统计 + 报告查看命令。"""
    stats = terminalreporter.stats
    passed = len(stats.get("passed", []))
    failed = len(stats.get("failed", []))
    broken = len(stats.get("error", []))
    skipped = len(stats.get("skipped", []))
    total = terminalreporter._numcollected
    duration = terminalreporter._sessionstarttime and (
        __import__("time").time() - terminalreporter._sessionstarttime
    )
    lines = [
        "",
        "=" * 64,
        " My Demo App 移动端自动化测试结果汇总",
        f"  用例总数: {total} | 通过: {passed} | 失败: {failed} | 错误: {broken} | 跳过: {skipped}",
        f"  执行耗时: {duration:.1f}s" if duration else "",
        "  Allure 报告: python run.py --report-only   （或 allure serve ./report/allure-results）",
        "=" * 64,
    ]
    print("\n".join(line for line in lines if line))


# 让类型检查/IDE 认识 fixture 返回类型（仅注释用途）
_ = (USERS, ADDRESS, PAYMENT)
