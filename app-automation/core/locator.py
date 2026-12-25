# -*- coding: utf-8 -*-
"""定位器解析模块。

页面对象中的定位器统一写成短字符串，由本模块翻译为 Appium 的 (By, value)：

    "~products screen"             -> accessibility id（本 App 的 testID 在 Android 上映射为 content-desc）
    "id=com.xxx:id/btn"            -> resource-id
    "xpath=//*[@text='Login']"     -> XPath
    "text=Login"                   -> 精确文本（UiAutomator2 原生选择器，速度更快）
    "textContains=Login"           -> 包含文本
    "uiautomator=new UiSelector()" -> 原生 UiAutomator2 选择器

也直接接受 ("id", "xxx") / (AppiumBy.XXX, "xxx") 形式的元组，便于处理特殊定位。
"""
from __future__ import annotations

import json
from typing import Tuple, Union

from appium.webdriver.common.appiumby import AppiumBy

Locator = Union[str, Tuple[str, str]]


def parse_locator(locator: Locator) -> Tuple[str, str]:
    """把定位器简写解析为 (by, value)。无法识别时抛出 ValueError。"""
    if isinstance(locator, (tuple, list)) and len(locator) == 2:
        return locator[0], locator[1]
    if not isinstance(locator, str):
        raise TypeError(f"不支持的定位器类型: {type(locator)!r}")

    s = locator.strip()
    if s.startswith("~"):
        return AppiumBy.ACCESSIBILITY_ID, s[1:]
    if s.startswith("id="):
        return AppiumBy.ID, s[3:]
    if s.startswith("xpath="):
        return AppiumBy.XPATH, s[6:]
    if s.startswith("text="):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f"new UiSelector().text({json.dumps(s[5:], ensure_ascii=False)})",
        )
    if s.startswith("textContains="):
        return (
            AppiumBy.ANDROID_UIAUTOMATOR,
            f"new UiSelector().textContains({json.dumps(s[13:], ensure_ascii=False)})",
        )
    if s.startswith("uiautomator="):
        return AppiumBy.ANDROID_UIAUTOMATOR, s[12:]
    raise ValueError(
        f"无法解析的定位器: {locator!r}（支持前缀 ~ / id= / xpath= / text= / textContains= / uiautomator=）"
    )
