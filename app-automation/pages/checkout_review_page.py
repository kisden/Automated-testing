# -*- coding: utf-8 -*-
"""结算第三步：订单确认页页面对象。"""
from __future__ import annotations

import time
from typing import List

from pages.app_page import AppPage


class CheckoutReviewPage(AppPage):
    PAGE_MARKER = "~checkout review order screen"

    ROW_LABELS = "~product label"
    ROW_PRICES = "~product price"

    # 信息区块：(容器 content-desc) 下的全部 TextView 文案
    DELIVERY_ADDRESS = 'xpath=//*[@content-desc="checkout delivery address"]//android.widget.TextView'
    PAYMENT_INFO = 'xpath=//*[@content-desc="checkout payment info"]//android.widget.TextView'
    BILLING_ADDRESS = 'xpath=//*[@content-desc="checkout billing address"]//android.widget.TextView'
    DELIVERY_DETAILS = 'xpath=//*[@content-desc="checkout delivery details"]//android.widget.TextView'

    TOTAL_NUMBER = "~total number"
    TOTAL_PRICE = "~total price"
    PLACE_ORDER = "~Place Order button"
    SUBTITLE = "text=Review your order"

    def item_names(self) -> List[str]:
        return self.texts(self.ROW_LABELS)

    def item_prices(self) -> List[str]:
        return self.texts(self.ROW_PRICES)

    def delivery_address_texts(self) -> List[str]:
        return self.texts(self.DELIVERY_ADDRESS)

    def payment_info_texts(self) -> List[str]:
        return self.texts(self.PAYMENT_INFO)

    def total_items_text(self) -> str:
        return self.text(self.TOTAL_NUMBER)

    def total_price_text(self) -> str:
        return self.text(self.TOTAL_PRICE)

    def scroll_to_extra_info(self) -> "CheckoutReviewPage":
        """上滑一屏，露出账单地址（Billing Address）与配送方式（Delivery Details）区块。"""
        self.swipe_up(0.45)
        time.sleep(0.6)
        return self

    def billing_texts(self) -> List[str]:
        return self.texts(self.BILLING_ADDRESS)

    def delivery_details_texts(self) -> List[str]:
        return self.texts(self.DELIVERY_DETAILS)

    def place_order(self):
        """点击 Place Order 提交订单，进入订单完成页。"""
        from pages.checkout_complete_page import CheckoutCompletePage

        self.click(self.PLACE_ORDER)
        page = CheckoutCompletePage(self.driver)
        page.wait_loaded()
        return page
