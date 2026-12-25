# 手机 App UI 自动化测试（Android + Appium + UiAutomator2 + Pytest + Allure）

> 所在位置：GitHub 仓库 [kisden/Automated-testing](https://github.com/kisden/Automated-testing) 的 `app-automation/` 目录，与接口自动化项目 [`api-automation/`](../api-automation/README.md) 平行；仓库总览见 [根目录 README](../README.md)。

对开源 Android 应用 **Sauce Labs My Demo App RN v1.3.0**（React Native 电商 Demo，GitHub <https://github.com/saucelabs/my-demo-app-rn>）的移动端 UI 自动化回归项目：54 条用例覆盖启动/导航、商品列表与排序、商品详情与加购、登录、购物车、结算四步（地址/支付/确认/完成）、侧边菜单功能与深链，输出 Allure 报告，并通过负向用例定位出 2 个 App 真实缺陷。

## 快速开始

```bat
:: 0) 依赖（已就绪可跳过）：项目虚拟环境 project/.venv 已安装 requirements.txt 中依赖
::    ..\.venv\Scripts\pip install -r requirements.txt

:: 1) 启动模拟器（窗口 1，无界面，约 25-30s 就绪；需 ANDROID_HOME=C:\Android\sdk）
scripts\start_emulator.bat
adb devices                           :: 出现 emulator-5554  device 且 sys.boot_completed=1

:: 2) 启动 Appium Server（窗口 2，脚本自动补齐 ANDROID_HOME，端口 4723）
scripts\start_appium.bat

:: 3) 一键执行 + 生成 Allure 报告 + 打开 http://127.0.0.1:8899
run_tests.bat
```

其他常用命令（在 `app-automation/` 下）：

```bash
..\.venv\Scripts\python.exe run.py -m smoke            # 仅 9 条冒烟用例
..\.venv\Scripts\python.exe run.py testcase/test_04_login.py   # 单文件
..\.venv\Scripts\python.exe run.py --no-serve          # 执行+出报告，不启动预览
..\.venv\Scripts\python.exe run.py --report-only       # 用最近一次结果重新生成报告并预览
```

> 环境要求、配置字段、断言方式、用例清单、常见问题等完整内容见 **[`docs/使用说明书.md`](./docs/使用说明书.md)**。

## 项目构成

| 角色 | 说明 |
|---|---|
| 被测应用（SUT） | `app/Android-MyDemoAppRN.1.3.0.build-244.apk`（包名 `com.saucelabs.mydemoapp.rn`，Activity `.MainActivity`），设备已安装或设 `reinstall_app: true` 自动安装 |
| 核心框架 | `core/`：`base_page`（显式等待/交互/手势）、`locator`（定位器简写）、`assertions`（UIAssert 13 种断言）、`driver`（UiAutomator2 能力组装）、`device`（clearApp 重置/深链）、`config`/`data_loader`/`reporting`/`logger` |
| 页面对象 | `pages/`：AppPage 基类 + 10 个页面对象 + `menu_drawer`、`info_pages` + `shop_flow` 业务流 |
| 用例 | `testcase/test_01~10_*.py`（54 条）+ `conftest.py`（会话级 driver、用例级重置、业务前置 fixture、Allure hooks） |
| 用例数据 | `data/login.yaml`、`catalog.yaml`、`address.yaml`、`payment.yaml` |
| 执行入口 | `run.py`（pytest + Allure 生成 + 8899 预览）、`run_tests.bat`（便携 JRE17 + Allure 2.30）、`ci/run_ci.bat`（JUnit + Allure 原始结果）、`ci/jenkins_build.bat`（Jenkins 构建包装：自动拉起模拟器/Appium → run_ci.bat） |
| 启动脚本 | `scripts/start_emulator.bat`、`scripts/start_appium.bat` |

## 技术栈

`Python + Pytest + Appium + UiAutomator2 + Selenium + YAML + Allure + Logging + Jenkins`（支撑环境：Android SDK / Emulator、Node.js 22、JRE 17）

- **被测 App**：My Demo App RN 1.3.0（Android 13 / API 33，Pixel 6 AVD `mydemo_api33`，WHPX 加速）
- **语言/框架**：Python 3.13 · pytest 7.4.4 · PyYAML 6.0.5
- **自动化**：Appium Server 4.1.0（Node 22.23.4）· UiAutomator2 driver 10.10.0 · Appium-Python-Client 6.7.12 · selenium 4.55.0 · Android SDK（platform-tools / emulator 37.3.10.0 / build-tools 34.0.0）
- **报告**：allure-pytest 2.16.2 · Allure Report 2.30.0（便携 JRE 17）
- **CI**：本地 Jenkins Freestyle 任务 `app-automation-regression`（`ci/jenkins_build.bat` + `ci/run_ci.bat`，JUnit 标记 UNSTABLE + Allure 插件发布报告）

## 框架分层

```
testcase/ 用例层（pytest + Allure 注解 + 参数化 + fixture）
   │  依赖业务前置 fixture / 页面对象 / UIAssert
pages/    页面对象层 + shop_flow 业务流（定位器、页面动作、数据读取、PAGE_MARKER）
   │  继承 BasePage，只调用 core 能力
core/     核心层（显式等待、定位器解析、13 种断言、driver、重置、深链、报告附件、配置、日志）
   │  读取
config/config.yaml + data/*.yaml  →  Appium 4.1.0 + UiAutomator2  →  Android 模拟器 + App
```

执行生命周期：**会话级** `driver`（全程 1 条 Appium 会话）→ **每条用例前** `clearApp` + 冷启动回到首页（用例互不依赖）→ 业务 fixture 复用长链路 → 页面对象操作 + `UIAssert` 轮询断言 → 用例结束附截图，失败自动附「断言失败截图 + page_source + logcat」→ 会话结束写 `environment.properties` → `run.py` 生成 Allure 报告。

## 断言方式（UIAssert，13 种）

所有断言内置「0.3s 轮询 + 显式等待（默认 15s）」，失败信息包含断言类型/期望值/定位器/实际值，并自动往 Allure 附加失败截图与 page_source。

| # | 方法 | 用途 | 示例 |
|---|---|---|---|
| 1 | `visible` | 元素可见 | `UIAssert.visible(catalog, CatalogPage.PAGE_MARKER)` |
| 2 | `not_visible` | 元素不可见/消失 | `UIAssert.not_visible(page, CheckoutReviewPage.PAGE_MARKER)` |
| 3 | `count` | 元素数量相等 | `UIAssert.count(cart, CartPage.ROWS, 2)` |
| 4 | `enabled` | 控件可用 | `UIAssert.enabled(product, ProductPage.ADD_TO_CART)` |
| 5 | `disabled` | 控件禁用 | `UIAssert.disabled(product, ProductPage.ADD_TO_CART)` |
| 6 | `text_equals` | 文本完全相等 | `UIAssert.text_equals(cart, CartPage.TOTAL_PRICE, "$69.97")` |
| 7 | `text_contains` | 文本包含 | `UIAssert.text_contains(product, ProductPage.DESCRIPTION, "carry.allTheThings()")` |
| 8 | `text_matches` | 文本匹配正则 | `UIAssert.text_matches(login, LoginPage.PASSWORD, r"^[•●*]{6,}$")` |
| 9 | `texts_equal` | 文本列表完全一致（顺序敏感） | `UIAssert.texts_equal(cart, CartPage.LABELS, [BACKPACK, BIKE_LIGHT])` |
| 10 | `texts_sorted` | 列表有序（可数值解析） | `UIAssert.texts_sorted(catalog, CatalogPage.PRODUCT_PRICES, parser=_price)` |
| 11 | `attribute_equals` | 元素属性相等 | `UIAssert.attribute_equals(product, ProductPage.ADD_TO_CART, "enabled", "false")` |
| 12 | `source_contains` | 页面源码包含文本（弹窗/文案兜底） | `UIAssert.source_contains(catalog, "Sort by:")` |
| 13 | `value_equals` | 数据对象相等（滚动聚合列表/多行区块） | `UIAssert.value_equals(page, page.delivery_address_texts(), expected, "收货地址区块")` |

详细签名、选型建议与代码示例见使用说明书 [第 7 章](./docs/使用说明书.md#7-断言方式uiassert-13-种)。

## 测试覆盖与最近结果

最近一次全量执行（2026-12-24，`run.py --no-serve`，1079s，结果见 `report/runs/20261224-124943/`、`report/allure-report/index.html`、`report/full_run.log`）：**54 条用例，51 通过，3 失败**。另单独执行 `python -m pytest -q -m smoke` 验证冒烟集：**9 passed, 45 deselected in 214.13s**（`report/smoke_run.log`）。

| 编号 | 模块 | 用例文件 | 用例数 | 通过 | 失败 |
|---|---|---|---:|---:|---:|
| A | 启动与导航 | `test_01_navigation.py` | 3 | 3 | 0 |
| B | 商品列表与排序 | `test_02_catalog_sort.py` | 5 | 5 | 0 |
| C | 商品详情与加购 | `test_03_product_detail.py` | 6 | 6 | 0 |
| L | 登录 | `test_04_login.py` | 7 | 7 | 0 |
| E | 购物车 | `test_05_cart.py` | 6 | 6 | 0 |
| F | 结算-收货地址 | `test_06_checkout_address.py` | 9 | 9 | 0 |
| G | 结算-支付方式 | `test_07_checkout_payment.py` | 6 | 3 | 3（BUG-APP-001 ×2、BUG-APP-002 ×1） |
| H | 结算-订单确认与完成 | `test_08_checkout_review.py` | 4 | 4 | 0 |
| I | 侧边菜单功能 | `test_09_menu_features.py` | 4 | 4 | 0 |
| D | 深链 | `test_10_deeplink.py` | 4 | 4 | 0 |
| **合计** | | | **54** | **51** | **3** |

3 条失败不是脚本问题，而是负向用例发现被测 App 的真实缺陷：

| 编号 | 缺陷（摘要） | 严重程度 | 关联用例 |
|---|---|---|---|
| BUG-APP-001 | 支付页卡号非法/有效期过期时，首次提交被拦截但错误提示被清空，再次点击 Review Order 直接跳过校验进入订单确认页 | 高 | G02(Y03)、G03(Y04) |
| BUG-APP-002 | 支付页安全码仅 2 位时无任何错误提示且可直接提交进入订单确认页 | 中 | G04(Y05) |

完整缺陷单（环境、复现步骤、预期/实际、源码根因、修复建议）见 [`BUG_REPORT.md`](./BUG_REPORT.md)；Allure 失败用例自带截图 + page_source + logcat，`docs/evidence/` 另存 3 条失败用例的断言失败截图与 page_source（`BUG-APP-001_Y03_invalid_card.png/.xml`、`BUG-APP-001_Y04_expired_date.png/.xml`、`BUG-APP-002_Y05_short_cvv.png/.xml`）。

## 持续集成（Jenkins）

本机 Jenkins（LTS 2.580，<http://127.0.0.1:8088>，`admin` / `admin123`）的 Freestyle 任务 **`app-automation-regression`** 已真实接入，与接口项目的 `api-automation-regression` 平行：

- **任务地址**：<http://127.0.0.1:8088/job/app-automation-regression/>
- **源码管理**：`https://github.com/kisden/Automated-testing.git`，分支 `*/main`，Clean before checkout；仓库根下 `app-automation/` 为本项目、`api-automation/` 为接口项目
- **触发方式**：每日定时 `H 2 * * *` + 手动 Build Now（不开 SCM 轮询，单次 UI 回归约 20 分钟）
- **构建步骤**：`cd /d "%WORKSPACE%\app-automation"` → `set "PYTHON_EXE=C:\jrun\.venv\Scripts\python.exe"` → `call ci\jenkins_build.bat`
  - `ci\jenkins_build.bat`：模拟器 `emulator-5554` 不在线则无界面启动 AVD `mydemo_api33` 并等待 `sys.boot_completed=1`（关闭动画）；Appium 未 ready 则启动并等待 `127.0.0.1:4723/status`；`BUILD_ID=dontKillMe` 让二者在构建后保留复用；最后调用 `ci\run_ci.bat`
  - `ci\run_ci.bat`：清理旧结果 → `pytest -q ./testcase --alluredir=report\runs\ci\allure-results --junitxml=report\runs\ci\junit.xml` → 始终 `exit 0`
- **结果发布**：JUnit 解析 `app-automation/report/runs/ci/junit.xml`（3 条已知缺陷失败 → **UNSTABLE**）；Allure 插件发布到 `/job/app-automation-regression/<构建号>/allure/`；归档 `app-automation/report/allure-jenkins/**`
- **最近一次构建**：**#3**（2026-12-25 从 GitHub `main` 拉取仓库后执行：模拟器冷启动 28s → Appium 就绪 → 54 条用例 **51 通过 / 3 失败**（BUG-APP-001 ×2、BUG-APP-002 ×1），UNSTABLE；Jenkins 总用时 19 分 09 秒（1149.0s），其中 pytest 18 分 06 秒（1086.98s）；JUnit 用例明细、`/allure/` 报告与归档产物均已发布）

> Jenkins 本体、插件、`C:\jrun` 目录联接（本地 `project` 的 ASCII 别名）、`C:\jrun\.venv`、`C:\jrun\tools` 为本机环境脚手架，不在仓库内；路径均可用环境变量 `ANDROID_HOME` / `PYTHON_EXE` / `APPIUM_NODE_DIR` / `AVD_NAME` 覆盖。详细说明见 [`docs/使用说明书.md`](./docs/使用说明书.md) 第 12 章。

## 负责部分与实现要点

- **被测 App 选型与探索**：选择 Sauce Labs 开源 `my-demo-app-rn` 1.3.0；浅克隆源码定位全部页面 `testID`（Android 映射 `content-desc`）、错误文案（`src/config/translations/en.ts`）与校验逻辑（`CheckoutPaymentPage.tsx` 等）。
- **环境搭建**：Android SDK（cmdline-tools、platform-tools、emulator、build-tools 34、android-33 google_apis x86_64 镜像）→ 创建并调优 AVD `mydemo_api33`（WHPX 加速、无界面启动、关闭动画）→ 安装 APK → Appium 4.1.0 + UiAutomator2 10.10.0。
- **框架实现**：`core/` 九大模块（显式等待 BasePage、定位器解析、UIAssert 13 种断言、UiAutomator2 能力组装、clearApp 重置与 adb 降级、深链、Allure 附件、YAML 数据加载、日志）；`pages/` 12 个页面对象与业务流；`testcase/conftest.py` 会话级 driver + 用例级重置 + 业务 fixture + Allure hooks。
- **用例设计**：54 条用例按 10 个模块组织，9 条冒烟标记；等价类/边界/参数化负向（登录 5 条、地址必填 6 条、支付非法 3 条）；深链 4 条验证参数解析与页面还原。
- **稳定性处理**：FlatList 虚拟化滚动聚合、TextInput 占位符与测试数据错开、软键盘自动收起（不依赖不可靠的 `is_keyboard_shown()`）、Webview 输入后先失焦再点击、原生 AlertDialog 用系统资源 id 定位、断言统一轮询等待。
- **执行与报告**：`run.py` 每次执行输出独立目录（`report/runs/<时间戳>/allure-results + junit.xml`），自动用便携 JRE17 + Allure 2.30 生成 HTML 报告并可启动 8899 预览；`run_tests.bat` 一键脚本；`ci/run_ci.bat` + `ci/jenkins_build.bat` 供 Jenkins 使用。
- **缺陷定位**：通过参数化负向用例 + 源码走查确认并复现 BUG-APP-001 / BUG-APP-002，输出 `BUG_REPORT.md` 与证据截图。
- **文档**：`docs/使用说明书.md`（整体框架、技术栈、断言方式、环境配置、运行指南、54 条用例清单、新增用例指南、FAQ）、`README.md`、`BUG_REPORT.md`。

## 已知限制

- **未覆盖范围**：iOS 端（页面对象中 `~` 定位器与 App 的 testID 双端通用，但本机仅在 Android 模拟器验证）、性能/弱网、多设备并行（并行需 Appium 多实例 + 设备池，当前为单会话串行）、Webview 内 H5 页面内容（仅校验了 URL 校验与选择页）、Biometrics/QR/Geo/API Calls 等依赖硬件或外部服务的菜单项。
- **执行耗时**：全量实测 1079s（约 18 分钟，每条用例 `clearApp` + 冷启动，结算类用例前置链路长）；`-m smoke` 9 条实测 214s（约 3.5 分钟）；日常可用 `-m smoke` 或按文件执行。
- **App 缺陷**：G02~G04 三条用例在缺陷修复前保持失败，属预期信号（见 `BUG_REPORT.md`）。
- **环境依赖**：模拟器 x86_64 镜像需 CPU 虚拟化（WHPX）；Appium 启动窗口必须带 `ANDROID_HOME`/`ANDROID_SDK_ROOT`；便携 JRE/Allure 位于 `../tools/`（本地环境脚手架，不随仓库提交）。
- **报告产物**：每次执行都会在 `report/runs/` 新增一个时间戳目录，长期积累可定期清理历史目录（`report/`、`logs/` 已在 `.gitignore` 中忽略）。
- **Jenkins 运行依赖本机环境**：模拟器需要 CPU 虚拟化（WHPX），Appium 来自本机 Node 目录，`ci/jenkins_build.bat` 的默认路径可用环境变量覆盖；Jenkins 机器休眠/关机时定时构建不会执行。
