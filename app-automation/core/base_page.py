# -*- coding: utf-8 -*-
"""页面对象基类：所有页面操作的统一入口。

封装内容：
- 显式等待（visible / present / all / gone）
- 点击、输入（自动清空 + 收起键盘）、读取文本/属性
- W3C Actions 滑动（上下滑、滑动到元素可见）
- 截图、页面源码、返回键等会话级操作

约定：定位器写法见 core/locator.py；页面对象不直接调用 driver.find_element。
"""
from __future__ import annotations

import time
from typing import List, Optional

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from core.locator import Locator, parse_locator
from core.logger import get_logger

log = get_logger()


class BasePage:
    """页面对象基类。子类只需声明 PAGE_MARKER 与业务方法。"""

    PAGE_MARKER: Optional[Locator] = None  # 页面根节点标识（testID），用于判断页面是否加载完成
    default_timeout: float = 15.0
    POLL_FREQUENCY: float = 0.3

    def __init__(self, driver, timeout: Optional[float] = None):
        self.driver = driver
        self.timeout = self.default_timeout if timeout is None else timeout

    # ------------------------------------------------------------------ #
    # 等待与查找
    # ------------------------------------------------------------------ #
    def _wait(self, timeout: Optional[float] = None) -> WebDriverWait:
        return WebDriverWait(
            self.driver,
            self.timeout if timeout is None else timeout,
            poll_frequency=self.POLL_FREQUENCY,
        )

    def wait_visible(self, locator: Locator, timeout: Optional[float] = None) -> WebElement:
        """等待元素出现在页面且可见。超时抛出 TimeoutException。"""
        by, value = parse_locator(locator)
        try:
            return self._wait(timeout).until(
                EC.visibility_of_element_located((by, value))
            )
        except TimeoutException:
            raise TimeoutException(f"元素在 {self._t(timeout)}s 内不可见: {locator!r}") from None

    def wait_present(self, locator: Locator, timeout: Optional[float] = None) -> WebElement:
        """等待元素出现在 DOM（不要求可见）。"""
        by, value = parse_locator(locator)
        try:
            return self._wait(timeout).until(
                EC.presence_of_element_located((by, value))
            )
        except TimeoutException:
            raise TimeoutException(f"元素在 {self._t(timeout)}s 内未出现在页面: {locator!r}") from None

    def wait_all(self, locator: Locator, timeout: Optional[float] = None) -> List[WebElement]:
        """等待至少出现一个元素，并返回全部匹配元素。"""
        by, value = parse_locator(locator)
        try:
            return self._wait(timeout).until(
                EC.presence_of_all_elements_located((by, value))
            )
        except TimeoutException:
            raise TimeoutException(f"元素在 {self._t(timeout)}s 内未出现: {locator!r}") from None

    def wait_gone(self, locator: Locator, timeout: Optional[float] = None) -> bool:
        """等待元素从页面消失；返回是否在超时前消失（不抛异常）。"""
        by, value = parse_locator(locator)
        try:
            return bool(self._wait(timeout).until(EC.invisibility_of_element_located((by, value))))
        except TimeoutException:
            return False

    def find_all(self, locator: Locator) -> List[WebElement]:
        """立即返回全部匹配元素（不等待），不存在时返回空列表。"""
        by, value = parse_locator(locator)
        return self.driver.find_elements(by, value)

    def exists(self, locator: Locator) -> bool:
        """元素是否存在于页面（不要求可见）。"""
        return len(self.find_all(locator)) > 0

    def is_visible(self, locator: Locator) -> bool:
        """元素是否当前可见。"""
        for el in self.find_all(locator):
            try:
                if el.is_displayed():
                    return True
            except Exception:
                continue
        return False

    # ------------------------------------------------------------------ #
    # 常用交互
    # ------------------------------------------------------------------ #
    def click(self, locator: Locator, timeout: Optional[float] = None) -> WebElement:
        """等待可见后点击；原生 click 失败时按元素中心坐标兜底点击。"""
        el = self.wait_visible(locator, timeout)
        try:
            el.click()
        except Exception:
            log.info("原生 click 失败，改用坐标点击: %r", locator)
            self.tap_element(el)
        return el

    def tap_element(self, el: WebElement) -> None:
        rect = el.rect
        self.tap(int(rect["x"] + rect["width"] / 2), int(rect["y"] + rect["height"] / 2))

    def tap(self, x: int, y: int, duration: float = 0.05) -> None:
        """按坐标轻触（W3C touch pointer）。"""
        actions = ActionBuilder(self.driver, mouse=PointerInput(interaction.POINTER_TOUCH, "finger"))
        actions.pointer_action.move_to_location(int(x), int(y))
        actions.pointer_action.pointer_down()
        actions.pointer_action.pause(duration)
        actions.pointer_action.release()
        actions.perform()

    def input(
        self,
        locator: Locator,
        text,
        clear: bool = True,
        hide_keyboard: bool = True,
        timeout: Optional[float] = None,
    ) -> WebElement:
        """点击输入框 -> 清空 -> 输入文本 -> 收起软键盘。"""
        el = self.wait_visible(locator, timeout)
        el.click()
        if clear:
            try:
                el.clear()
            except Exception:
                log.info("输入框清空失败，直接追加输入: %r", locator)
        if text not in (None, ""):
            el.send_keys(str(text))
            time.sleep(0.15)
        if hide_keyboard:
            self.hide_keyboard()
        return el

    def hide_keyboard(self) -> None:
        """收起软键盘。

        注意：不要用 is_keyboard_shown() 做前置判断——RN 页面上它可能误报 False 导致键盘未真正收起；
        直接调用 hide_keyboard()，键盘本就不存在时 Appium 会抛异常，静默忽略即可。
        """
        try:
            self.driver.hide_keyboard()
            time.sleep(0.2)
        except Exception:
            pass

    def clear_text(self, locator: Locator, timeout: Optional[float] = None) -> None:
        """清空输入框内容（点击聚焦后清空）。"""
        el = self.wait_visible(locator, timeout)
        el.click()
        try:
            el.clear()
        except Exception:
            pass

    # ------------------------------------------------------------------ #
    # 读取文本 / 属性
    # ------------------------------------------------------------------ #
    def text(self, locator: Locator, timeout: Optional[float] = None) -> str:
        """等待可见后返回元素文本（已去除首尾空白）。"""
        return (self.wait_visible(locator, timeout).text or "").strip()

    def texts(self, locator: Locator, timeout: Optional[float] = None) -> List[str]:
        """等待元素出现后返回全部文本列表（保持页面顺序）。"""
        return [(el.text or "").strip() for el in self.wait_all(locator, timeout)]

    def current_texts(self, locator: Locator) -> List[str]:
        """立即读取全部文本（不等待，供断言轮询使用）。"""
        try:
            return [(el.text or "").strip() for el in self.find_all(locator)]
        except Exception:
            return []

    def attribute(self, locator: Locator, name: str, timeout: Optional[float] = None) -> Optional[str]:
        """读取元素属性，如 content-desc / enabled / clickable / checked / selected。"""
        return self.wait_present(locator, timeout).get_attribute(name)

    def is_enabled(self, locator: Locator, timeout: Optional[float] = None) -> bool:
        return bool(self.wait_present(locator, timeout).is_enabled())

    # ------------------------------------------------------------------ #
    # 滑动（W3C Actions 触摸手势）
    # ------------------------------------------------------------------ #
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.3) -> None:
        actions = ActionBuilder(self.driver, mouse=PointerInput(interaction.POINTER_TOUCH, "finger"))
        actions.pointer_action.move_to_location(int(x1), int(y1))
        actions.pointer_action.pointer_down()
        actions.pointer_action.pause(0.1)
        actions.pointer_action.move_to_location(int(x2), int(y2))
        actions.pointer_action.pause(duration)
        actions.pointer_action.release()
        actions.perform()

    def swipe_up(self, ratio: float = 0.35) -> None:
        """向上滑动（查看屏幕下方内容）。ratio 为滑动距离占屏高的比例。"""
        size = self.driver.get_window_size()
        w, h = size["width"], size["height"]
        self.swipe(w * 0.5, h * 0.72, w * 0.5, h * (0.72 - ratio))

    def swipe_down(self, ratio: float = 0.35) -> None:
        """向下滑动（回到屏幕上方内容）。"""
        size = self.driver.get_window_size()
        w, h = size["width"], size["height"]
        self.swipe(w * 0.5, h * 0.35, w * 0.5, h * (0.35 + ratio))

    def scroll_into_view(self, locator: Locator, max_swipes: int = 4) -> bool:
        """向上滑动直到元素可见；找到返回 True。"""
        for _ in range(max_swipes + 1):
            if self.is_visible(locator):
                return True
            self.swipe_up()
            time.sleep(0.4)
        return self.is_visible(locator)

    # ------------------------------------------------------------------ #
    # 页面与会话信息
    # ------------------------------------------------------------------ #
    def wait_loaded(self, timeout: Optional[float] = None) -> "BasePage":
        """等待当前页面根节点（PAGE_MARKER）出现，用于确认页面跳转完成。"""
        if self.PAGE_MARKER is None:
            raise ValueError(f"{type(self).__name__} 未声明 PAGE_MARKER")
        self.wait_visible(self.PAGE_MARKER, timeout)
        return self

    def screenshot(self) -> bytes:
        return self.driver.get_screenshot_as_png()

    def page_source(self) -> str:
        return self.driver.page_source or ""

    def source_contains(self, text: str) -> bool:
        """当前页面源码（XML）是否包含指定文本。"""
        return text in self.page_source()

    def current_package(self) -> str:
        return self.driver.current_package or ""

    def press_back(self) -> None:
        self.driver.back()

    def execute(self, script: str, args: Optional[dict] = None):
        """执行 Appium mobile:* 扩展命令（deepLink / clearApp 等）。"""
        return self.driver.execute_script(script, args or {})

    def _t(self, timeout: Optional[float]) -> float:
        return self.timeout if timeout is None else timeout
