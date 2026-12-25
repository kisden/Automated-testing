# -*- coding: utf-8 -*-
"""G 组：结算第二步 —— 支付方式（6 条）。

G01 支付页表单元素完整；空表单提交 4 个字段均提示 "Value looks invalid." 且不进入订单确认页
G02~G03 卡号非法（Luhn 失败）/ 有效期已过期：字段失焦即提示 "Value looks invalid."，首次提交被拦截；
        但再次点击 Review Order 会跳过校验直接进入订单确认页 —— 对应缺陷 BUG-APP-001，用例按期望行为断言故失败
G04 安全码仅 2 位：应提示错误并拦截提交；实际既不报错也可直接提交 —— 对应缺陷 BUG-APP-002，用例按期望行为断言故失败
G05 卡号自动 4 位分组、有效期自动格式化为 MM/YY
G06 填写合法支付信息提交进入订单确认页

说明：G02~G04 的期望值来自 data/payment.yaml -> invalid_cases 的 expected_error / title，
      当前被测 App（My Demo App RN 1.3.0）存在缺陷，失败属于「用例发现缺陷」而非脚本问题，
      详见项目根目录 BUG_REPORT.md。
"""
import allure
import pytest

from core.assertions import UIAssert
from core.data_loader import load_yaml
from pages.checkout_payment_page import FIELD_ORDER, CheckoutPaymentPage
from pages.checkout_review_page import CheckoutReviewPage

PAYMENT_DATA = load_yaml("data/payment.yaml")
PAYMENT = PAYMENT_DATA["valid"]
INVALID_CASES = PAYMENT_DATA["invalid_cases"]
INVALID_MESSAGE = "Value looks invalid."

_CASE_BY_FIELD = {c["field_key"]: c for c in INVALID_CASES}
REPEATED_SUBMIT_CASES = [_CASE_BY_FIELD["card_number"], _CASE_BY_FIELD["expiry"]]
SHORT_CVV_CASE = _CASE_BY_FIELD["cvv"]


@allure.feature("结算-支付方式")
class TestCheckoutPayment:

    @allure.story("表单与必填校验")
    @allure.title("G01 支付页展示 4 个输入框与账单地址复选框，空表单提交各字段均提示 Value looks invalid.")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_payment_page_elements_and_empty_submit_errors(self, payment_page):
        page = payment_page
        UIAssert.visible(page, CheckoutPaymentPage.PAGE_MARKER)
        UIAssert.text_equals(page, page.SUBTITLE, "Enter a payment method")
        for key in FIELD_ORDER:
            UIAssert.visible(page, page.field_locator(key), message=f"输入框 {key}")
        UIAssert.visible(page, CheckoutPaymentPage.BILLING_CHECKBOX)
        UIAssert.visible(page, CheckoutPaymentPage.SUBMIT)

        page.submit()
        UIAssert.visible(page, CheckoutPaymentPage.PAGE_MARKER, message="校验失败停留在支付页")
        UIAssert.not_visible(page, CheckoutReviewPage.PAGE_MARKER, message="校验失败不进入订单确认页")
        for key in FIELD_ORDER:
            UIAssert.text_equals(page, page.error_locator(key), INVALID_MESSAGE, message=f"字段 {key} 错误提示")

    @allure.story("字段合法性校验")
    @allure.title("G02~G03 卡号非法 / 有效期过期：填写后提示 Value looks invalid.，连续两次提交仍应停留在支付页")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.parametrize("case", REPEATED_SUBMIT_CASES, ids=[c["case_id"] for c in REPEATED_SUBMIT_CASES])
    def test_invalid_card_or_expiry_blocked_on_repeated_submit(self, payment_page, case):
        page = payment_page
        card = dict(PAYMENT)
        card[case["field_key"]] = case["value"]
        with allure.step(f"{case['case_id']} {case['title']}"):
            page.fill_card(card)

        # 字段失焦后错误提示即出现在对应输入框下方
        UIAssert.text_equals(page, page.error_locator(case["field_key"]), case["expected_error"])
        page.submit()
        UIAssert.visible(page, CheckoutPaymentPage.PAGE_MARKER, message="首次点击 Review Order 被校验拦截")

        # 期望行为：非法字段未修正前，再次点击 Review Order 仍应停留在支付页
        # 实际（BUG-APP-001）：首次提交会清空错误状态，第二次点击直接跳过校验进入订单确认页
        page.submit()
        UIAssert.not_visible(
            page,
            CheckoutReviewPage.PAGE_MARKER,
            timeout=3,
            message=f"{case['case_id']} 再次点击 Review Order 仍应停留在支付页（BUG-APP-001）",
        )

    @allure.story("字段合法性校验")
    @allure.title("G04 安全码仅输入 2 位：应提示 Value looks invalid. 并拦截提交，不得进入订单确认页")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_short_cvv_should_be_rejected(self, payment_page):
        page = payment_page
        card = dict(PAYMENT)
        card[SHORT_CVV_CASE["field_key"]] = SHORT_CVV_CASE["value"]
        with allure.step(f"{SHORT_CVV_CASE['case_id']} {SHORT_CVV_CASE['title']}"):
            page.fill_card(card)

        # 期望行为：安全码不足 3 位应提示错误且不进入订单确认页
        # 实际（BUG-APP-002）：安全码校验只在输入达到 3 位后才触发，2 位时无任何错误提示且可直接提交
        UIAssert.text_equals(
            page,
            page.error_locator("cvv"),
            SHORT_CVV_CASE["expected_error"],
            timeout=3,
            message="安全码不足 3 位应提示错误（BUG-APP-002）",
        )
        page.submit()
        UIAssert.not_visible(
            page,
            CheckoutReviewPage.PAGE_MARKER,
            timeout=3,
            message="安全码非法不得进入订单确认页（BUG-APP-002）",
        )

    @allure.story("输入格式化")
    @allure.title("G05 卡号输入 16 位自动格式化为 4 位一组，有效期 1230 自动格式化为 12/30")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_card_number_and_expiry_auto_formatted(self, payment_page):
        page = payment_page
        page.fill_field("card_number", PAYMENT["card_number"])
        UIAssert.text_equals(page, page.field_locator("card_number"), "4242 4242 4242 4242")

        page.fill_field("expiry", PAYMENT["expiry"])
        UIAssert.text_equals(page, page.field_locator("expiry"), "12/30")

    @allure.story("正向提交")
    @allure.title("G06 填写合法支付信息并提交：进入订单确认页")
    @allure.severity(allure.severity_level.BLOCKER)
    @pytest.mark.smoke
    def test_valid_payment_submit_goes_to_review_page(self, review_page):
        UIAssert.visible(review_page, CheckoutReviewPage.PAGE_MARKER)
        UIAssert.text_equals(review_page, review_page.SUBTITLE, "Review your order")
        UIAssert.not_visible(review_page, CheckoutPaymentPage.PAGE_MARKER, message="提交后离开支付页")
