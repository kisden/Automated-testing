# -*- coding: utf-8 -*-
"""App 页面公共基类：封装所有页面共有的顶部导航栏（菜单、标题、购物车角标）。"""
from __future__ import annotations

from core.base_page import BasePage


class AppPage(BasePage):
    """业务页面基类。除登录页/Webview 等特殊页面外，其余页面顶部都有 AppHeader。"""

    OPEN_MENU = "~open menu"
    CART_BADGE = "~cart badge"
    CART_BADGE_TEXT = 'xpath=//*[@content-desc="cart badge"]/android.widget.TextView'
    HEADER_TITLE = 'xpath=//*[@content-desc="container header"]/android.widget.TextView'

    # ---------------- 顶部导航栏 ----------------
    def header_title(self) -> str:
        """当前页面标题（ContainerHeader 中的文字，如 Products / My Cart / No Items）。"""
        return self.text(self.HEADER_TITLE)

    def cart_badge_count(self) -> int:
        """顶部购物车角标数字；角标不显示时返回 0。"""
        texts = self.current_texts(self.CART_BADGE_TEXT)
        for t in texts:
            if t.isdigit():
                return int(t)
        return 0

    def open_menu(self):
        """点击左上角菜单按钮，打开侧边抽屉，返回 MenuDrawer。"""
        from pages.menu_drawer import MenuDrawer

        self.click(self.OPEN_MENU)
        return MenuDrawer(self.driver).wait_opened()

    def open_cart(self):
        """点击右上角购物车图标，进入购物车页。"""
        from pages.cart_page import CartPage

        self.click(self.CART_BADGE)
        return CartPage(self.driver).wait_loaded()
