# -*- coding: utf-8 -*-
"""结算第四步：订单完成页页面对象。"""
from __future__ import annotations

from pages.app_page import AppPage
from pages.catalog_page import CatalogPage


class CheckoutCompletePage(AppPage):
    PAGE_MARKER = "~checkout complete screen"

    CONTINUE_SHOPPING = "~Continue Shopping button"
    TITLE = "text=Checkout Complete"
    THANKS = "text=Thank you for your order"
    ON_THE_WAY = "text=Your new swag is on its way"

    def continue_shopping(self) -> CatalogPage:
        self.click(self.CONTINUE_SHOPPING)
        return CatalogPage(self.driver).wait_loaded()
