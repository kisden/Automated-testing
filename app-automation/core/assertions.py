# -*- coding: utf-8 -*-
"""移动端 UI 断言封装（UIAssert）。

设计目标：
1. 所有断言内置「显式等待 + 轮询」，直到条件满足或超时，避免固定 sleep 带来的不稳定；
2. 失败信息包含：断言类型、定位器、期望值、实际值，直接定位问题；
3. 失败时自动把「当前截图」与「page_source」附加到 Allure 报告，便于回溯现场。

断言方式一览（共 13 个）：
    1. visible            元素可见
    2. not_visible        元素不可见 / 已消失
    3. count              元素数量相等
    4. enabled            控件可用
    5. disabled           控件禁用（enabled=false 或 clickable=false）
    6. text_equals        元素文本相等
    7. text_contains      元素文本包含
    8. text_matches       元素文本匹配正则
    9. texts_equal        元素文本列表完全一致（顺序敏感，适合排序/列表）
   10. texts_sorted       元素文本列表有序（升序/降序，支持数值解析，适合价格/名称排序）
   11. attribute_equals   元素属性相等（content-desc / checked / selected 等）
   12. source_contains    页面源码包含文本（弹窗、Toast 等无稳定定位器场景的兜底）
   13. value_equals       数据对象相等（滚动聚合后的完整列表等非定位器数据，失败同样附现场）
"""
from __future__ import annotations

import re
import time
from typing import Any, Callable, Optional, Sequence

import allure

from core.base_page import BasePage
from core.locator import Locator

__all__ = ["UIAssert"]


class UIAssert:
    POLL_INTERVAL = 0.3

    # ------------------------------------------------------------------ #
    # 内部工具
    # ------------------------------------------------------------------ #
    @staticmethod
    def _limit(page: BasePage, timeout: Optional[float]) -> float:
        return page.timeout if timeout is None else timeout

    @staticmethod
    def _fail(page: BasePage, message: str) -> None:
        """把失败现场（截图 + page_source）挂到 Allure，然后抛出 AssertionError。"""
        try:
            allure.attach(
                page.screenshot(),
                name="断言失败截图",
                attachment_type=allure.attachment_type.PNG,
            )
        except Exception:
            pass
        try:
            allure.attach(
                page.page_source()[:200000],
                name="断言失败 page_source",
                attachment_type=allure.attachment_type.XML,
            )
        except Exception:
            pass
        raise AssertionError(message)

    @staticmethod
    def _wait(page: BasePage, probe: Callable[[], tuple], timeout: Optional[float], desc: str, locator: Locator) -> Any:
        """轮询探针直到返回 (True, actual) 或超时；超时则带实际值失败。"""
        deadline = time.time() + UIAssert._limit(page, timeout)
        actual: Any = None
        while True:
            try:
                ok, actual = probe()
            except Exception as exc:  # 页面切换瞬间元素失效等，视为暂未满足
                ok, actual = False, f"<异常: {type(exc).__name__}: {exc}>"
            if ok:
                return actual
            if time.time() >= deadline:
                break
            time.sleep(UIAssert.POLL_INTERVAL)
        UIAssert._fail(page, f"{desc} | 定位器={locator!r} | 实际值={actual!r}")

    @staticmethod
    def _first_text(page: BasePage, locator: Locator) -> Optional[str]:
        els = page.find_all(locator)
        if not els:
            return None
        return (els[0].text or "").strip()

    @staticmethod
    def _all_texts(page: BasePage, locator: Locator) -> list:
        return [(el.text or "").strip() for el in page.find_all(locator)]

    # ------------------------------------------------------------------ #
    # 1. 可见性类
    # ------------------------------------------------------------------ #
    @staticmethod
    def visible(page: BasePage, locator: Locator, timeout: Optional[float] = None, message: str = "") -> None:
        """断言元素可见。"""
        def probe():
            els = page.find_all(locator)
            shown = False
            for el in els:
                try:
                    if el.is_displayed():
                        shown = True
                        break
                except Exception:
                    continue
            return shown, f"匹配 {len(els)} 个元素, 可见={shown}"

        UIAssert._wait(page, probe, timeout, f"断言元素可见失败 {message}".strip(), locator)

    @staticmethod
    def not_visible(page: BasePage, locator: Locator, timeout: Optional[float] = None, message: str = "") -> None:
        """断言元素不存在或不可见（常用于错误提示消失、弹窗关闭、空态）。"""
        def probe():
            els = page.find_all(locator)
            shown = False
            for el in els:
                try:
                    if el.is_displayed():
                        shown = True
                        break
                except Exception:
                    continue
            return (not shown), f"匹配 {len(els)} 个元素, 可见={shown}"

        UIAssert._wait(page, probe, timeout, f"断言元素不可见失败 {message}".strip(), locator)

    @staticmethod
    def count(page: BasePage, locator: Locator, expected: int, timeout: Optional[float] = None, message: str = "") -> None:
        """断言匹配元素的数量等于期望值（商品卡片、购物车行数、评分星星等）。"""
        def probe():
            n = len(page.find_all(locator))
            return n == expected, n

        UIAssert._wait(page, probe, timeout, f"断言元素数量 == {expected} 失败 {message}".strip(), locator)

    # ------------------------------------------------------------------ #
    # 2. 状态类
    # ------------------------------------------------------------------ #
    @staticmethod
    def enabled(page: BasePage, locator: Locator, timeout: Optional[float] = None, message: str = "") -> None:
        """断言控件可用（enabled=true 且 clickable 不为 false）。"""
        def probe():
            els = page.find_all(locator)
            if not els:
                return False, "元素不存在"
            el = els[0]
            state = {
                "enabled": el.get_attribute("enabled"),
                "clickable": el.get_attribute("clickable"),
            }
            ok = bool(el.is_enabled()) and str(state["clickable"]).lower() != "false"
            return ok, state

        UIAssert._wait(page, probe, timeout, f"断言控件可用失败 {message}".strip(), locator)

    @staticmethod
    def disabled(page: BasePage, locator: Locator, timeout: Optional[float] = None, message: str = "") -> None:
        """断言控件禁用（enabled=false 或 clickable=false）。"""
        def probe():
            els = page.find_all(locator)
            if not els:
                return False, "元素不存在"
            el = els[0]
            state = {
                "enabled": el.get_attribute("enabled"),
                "clickable": el.get_attribute("clickable"),
            }
            ok = (not bool(el.is_enabled())) or str(state["clickable"]).lower() == "false"
            return ok, state

        UIAssert._wait(page, probe, timeout, f"断言控件禁用失败 {message}".strip(), locator)

    # ------------------------------------------------------------------ #
    # 3. 文本类
    # ------------------------------------------------------------------ #
    @staticmethod
    def text_equals(
        page: BasePage, locator: Locator, expected: str, timeout: Optional[float] = None, message: str = ""
    ) -> None:
        """断言元素文本与期望完全相等（首尾空白忽略）。"""
        def probe():
            actual = UIAssert._first_text(page, locator)
            return actual == expected, actual

        UIAssert._wait(page, probe, timeout, f"断言文本相等失败 期望={expected!r} {message}".strip(), locator)

    @staticmethod
    def text_contains(
        page: BasePage, locator: Locator, expected: str, timeout: Optional[float] = None, message: str = ""
    ) -> None:
        """断言元素文本包含指定子串。"""
        def probe():
            actual = UIAssert._first_text(page, locator)
            return (actual is not None and expected in actual), actual

        UIAssert._wait(page, probe, timeout, f"断言文本包含失败 期望包含={expected!r} {message}".strip(), locator)

    @staticmethod
    def text_matches(
        page: BasePage, locator: Locator, pattern: str, timeout: Optional[float] = None, message: str = ""
    ) -> None:
        """断言元素文本匹配正则表达式（re.search）。"""
        def probe():
            actual = UIAssert._first_text(page, locator)
            return (actual is not None and re.search(pattern, actual, re.S) is not None), actual

        UIAssert._wait(page, probe, timeout, f"断言文本正则失败 正则={pattern!r} {message}".strip(), locator)

    @staticmethod
    def texts_equal(
        page: BasePage, locator: Locator, expected: Sequence[str], timeout: Optional[float] = None, message: str = ""
    ) -> None:
        """断言元素文本列表与期望列表完全一致（顺序敏感）。"""
        expected_list = list(expected)

        def probe():
            actual = UIAssert._all_texts(page, locator)
            return actual == expected_list, actual

        UIAssert._wait(page, probe, timeout, f"断言文本列表相等失败 期望={expected_list!r} {message}".strip(), locator)

    @staticmethod
    def texts_sorted(
        page: BasePage,
        locator: Locator,
        descending: bool = False,
        parser: Optional[Callable[[str], Any]] = None,
        timeout: Optional[float] = None,
        message: str = "",
    ) -> None:
        """断言元素文本列表有序（至少 2 项）。

        parser: 文本解析函数，如价格 "$29.99" 传 lambda s: float(s.replace("$", ""))；
                不传则按字符串字典序比较（名称 A-Z）。
        descending: True 为降序，False 为升序。
        """
        order = "降序" if descending else "升序"

        def probe():
            texts = UIAssert._all_texts(page, locator)
            try:
                values = [parser(t) if parser else t for t in texts]
            except Exception as exc:
                return False, f"解析失败: {exc} | 原始文本={texts!r}"
            ok = len(values) >= 2 and values == sorted(values, reverse=descending)
            return ok, {"values": values, "texts": texts}

        UIAssert._wait(page, probe, timeout, f"断言文本列表{order}失败 {message}".strip(), locator)

    # ------------------------------------------------------------------ #
    # 4. 属性 / 源码类
    # ------------------------------------------------------------------ #
    @staticmethod
    def attribute_equals(
        page: BasePage,
        locator: Locator,
        attribute: str,
        expected: str,
        timeout: Optional[float] = None,
        message: str = "",
    ) -> None:
        """断言元素指定属性等于期望值（如 content-desc、selected、checked）。"""
        def probe():
            els = page.find_all(locator)
            actual = els[0].get_attribute(attribute) if els else None
            return actual == expected, actual

        UIAssert._wait(page, probe, timeout, f"断言属性 {attribute} == {expected!r} 失败 {message}".strip(), locator)

    @staticmethod
    def source_contains(page: BasePage, text: str, timeout: Optional[float] = None, message: str = "") -> None:
        """断言当前页面源码包含指定文本（用于原生弹窗、Toast 等文案兜底校验）。"""
        def probe():
            try:
                return page.source_contains(text), f"源码长度={len(page.page_source())}"
            except Exception as exc:
                return False, f"<异常: {exc}>"

        UIAssert._wait(page, probe, timeout, f"断言页面源码包含 {text!r} 失败 {message}".strip(), "<page_source>")

    # ------------------------------------------------------------------ #
    # 5. 数据类
    # ------------------------------------------------------------------ #
    @staticmethod
    def value_equals(page: BasePage, actual: Any, expected: Any, label: str = "数据") -> None:
        """断言 Python 数据对象与期望完全相等。

        用于定位器无法直接表达的断言：如 FlatList 虚拟化后滚动聚合出的完整商品列表、
        多行文本块（收货地址/支付信息）等。失败时同样附截图与 page_source。
        """
        if actual != expected:
            UIAssert._fail(page, f"断言{label}相等失败 | 期望={expected!r} | 实际={actual!r}")
