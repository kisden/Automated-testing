# 缺陷报告（BUG_REPORT）

- 被测应用：Sauce Labs My Demo App RN v1.3.0（`Android-MyDemoAppRN.1.3.0.build-244.apk`，包名 `com.saucelabs.mydemoapp.rn`，开源仓库 <https://github.com/saucelabs/my-demo-app-rn>）
- 测试类型：Android 端 UI 自动化测试（Appium + UiAutomator2 + Pytest + Allure）
- 环境：Windows / Android 13（API 33，Pixel 6 AVD `mydemo_api33`）/ Appium 4.1.0 / UiAutomator2 10.10.0 / Python 3.13 / pytest 7.4.4 / Allure 2.30.0
- 测试时间：2026-12-24
- 关联自动化用例：`testcase/test_07_checkout_payment.py`（G02~G04），测试数据见 `data/payment.yaml -> invalid_cases`

## 缺陷汇总

| 编号 | 标题 | 模块 | 严重程度 | 优先级 | 状态 |
|---|---|---|---|---|---|
| BUG-APP-001 | 支付页卡号/有效期非法时，首次提交被拦截但错误提示被清空，再次点击 Review Order 可绕过校验进入订单确认页 | 结算-支付方式 | 高 | P1 | 新建 |
| BUG-APP-002 | 支付页安全码不足 3 位（仅 2 位）时无任何错误提示，且可直接提交进入订单确认页 | 结算-支付方式 | 中 | P1 | 新建 |

> 两个缺陷均已在自动化用例中按「期望行为」断言，因此全量回归时对应用例失败（G02/Y03、G03/Y04 对应 BUG-APP-001，G04/Y05 对应 BUG-APP-002），失败现场截图见 Allure 报告及 `docs/evidence/`。

---

## BUG-APP-001：非法卡号/过期日期二次点击可绕过支付校验

| 字段 | 内容 |
|---|---|
| 缺陷编号 | BUG-APP-001 |
| 严重程度 | 高（支付信息校验可被绕过，错误状态被静默清除，用户无任何提示） |
| 优先级 | P1（应在本迭代修复） |
| 所属模块 | 结算-支付方式（Checkout Payment） |
| 关联用例 | Allure：`G02~G03 卡号非法 / 有效期过期：填写后提示 Value looks invalid.，连续两次提交仍应停留在支付页`（参数 Y03、Y04） |
| 复现率 | 必现（2/2 类非法值均复现） |

**前置条件**

1. 模拟器/真机已安装 My Demo App RN 1.3.0 并登录标准账号（`bob@example.com / 10203040`）。
2. 购物车有 1 件 `Sauce Labs Backpack`，已填写合法收货地址（`data/address.yaml -> valid`），停留在支付方式页。

**复现步骤**

1. 支付页「Full Name*」填 `Alex Morgan`，「Expiration Date*」填 `1230`（格式化为 `12/30`），「Security Code*」填 `456`。
2. 「Card Number*」填 `1234567890123456`（格式化为 `1234 5678 9012 3456`，Luhn 校验不通过），或把有效期改为 `0120`（格式化为 `01/20`，已过期）。
3. 点击其他输入框使其失焦：对应输入框下方出现红色提示 `Value looks invalid.`。
4. 第 1 次点击底部 `Review Order` 按钮：页面停留在支付页，但 `Value looks invalid.` 提示消失。
5. 第 2 次点击 `Review Order` 按钮：直接跳转到订单确认页（Review your order），页面上展示 `4242 4242 4242 4242 / Exp: 12/30` 或非法卡号对应的支付信息。

**预期结果**

- 非法卡号/过期日期未修正前，点击 `Review Order` 应保持停留在支付页，并持续展示 `Value looks invalid.` 错误提示。
- 不允许以任何次数的点击进入订单确认页。

**实际结果**

- 第 1 次点击后错误提示消失且不跳转；第 2 次点击直接进入订单确认页（校验被绕过）。
- 探测脚本输出（`Card Number = 1234 5678 9012 3456`）：

```text
after fill:   screen= checkout payment screen      invalid_texts= 1
after click#1: screen= checkout payment screen      invalid_texts= 0
after click#2: screen= checkout review order screen invalid_texts= 0
```

**根因分析（源码定位）**

`src/containers/CheckoutPaymentPage.tsx`：

- L209-230：`mandatoryFieldsFilled` 是渲染期计算的常量，依赖 `!isCardNumberError / !isCardExpirationDateError` 等错误标志；
- L232-243：`validateMandatoryFields()` 在每次提交时把错误标志重置为 `!inputValue`（只判断是否为空）；
- L245-250：`submitAndNavigate()` 先调用 `validateMandatoryFields()`，再用「上一次渲染的」`mandatoryFieldsFilled` 判断是否跳转。

因此第 1 次点击时 `mandatoryFieldsFilled=false` 不跳转，但错误标志已被重置为 `false`（非空即通过）；第 2 次点击时 `mandatoryFieldsFilled=true`，直接跳转，非法卡号/过期日期被放行。

**影响**

- 支付校验形同虚设：用户填写错误卡号或过期卡仍可进入订单确认页；首次点击后错误提示消失，用户无法感知失败原因。
- 若后续接入真实支付网关，将导致无效卡提交、重复扣款失败等问题。

**修复建议**

1. `validateMandatoryFields()` 不要用 `!inputValue` 覆盖字段合法性错误，应分别计算「必填校验」与「格式合法性校验」并合并；
2. 或在 `submitAndNavigate()` 中同步重新计算各字段 `isValid*` 结果，再决定是否跳转（不要依赖旧闭包中的 `mandatoryFieldsFilled`）。

---

## BUG-APP-002：安全码不足 3 位仍可提交

| 字段 | 内容 |
|---|---|
| 缺陷编号 | BUG-APP-002 |
| 严重程度 | 中（安全码长度校验缺失，非法支付信息可提交） |
| 优先级 | P1（应在本迭代修复） |
| 所属模块 | 结算-支付方式（Checkout Payment） |
| 关联用例 | Allure：`G04 安全码仅输入 2 位：应提示 Value looks invalid. 并拦截提交，不得进入订单确认页`（Y05） |
| 复现率 | 必现（3/3） |

**前置条件**

同 BUG-APP-001，停留在支付方式页。

**复现步骤**

1. 「Full Name*」填 `Alex Morgan`，「Card Number*」填 `4242424242424242`（格式化为 `4242 4242 4242 4242`），「Expiration Date*」填 `1230`（格式化为 `12/30`）。
2. 「Security Code*」只输入 `12`（2 位）。
3. 点击 `Review Order`。

**预期结果**

- 安全码下方提示 `Value looks invalid.`，点击 `Review Order` 停留在支付页，不进入订单确认页。

**实际结果**

- 安全码下方无任何错误提示；点击 `Review Order` 直接进入订单确认页（`Review your order`）。

**根因分析（源码定位）**

`src/containers/CheckoutPaymentPage.tsx`：

- L135-149：安全码校验 `isValidCardSecurityCode()` 只在 `inputCardSecurityCode.length >= cvvLength`（非 Amex 为 3）时才触发；
- L209-243：提交时 `validateMandatoryFields()` 只判断安全码是否为空，不校验长度/格式。

安全码只输入 1~2 位时校验函数从未执行，错误标志始终为 `false`，因此可顺利提交。

**影响**

- 支付页对安全码不足 3 位（Amex 不足 4 位）的输入不拦截，与卡号/有效期的校验策略不一致，属于支付字段合法性校验缺失。

**修复建议**

- `onBlur` 与点击 `Review Order` 时均执行 `cardValidator.cvv(inputCardSecurityCode, cardType).isValid` 校验；
- 在安全码非空但长度不足时置 `isCardSecurityCodeError=true`，并提示 `Value looks invalid.`。

---

## 附：非缺陷类观察（测试设计需规避的 App 行为）

这些行为不影响功能正确性，但在编写自动化断言时需要处理，框架已做兼容：

1. **TextInput 的 `text` 属性在未输入时显示占位符**：地址页占位符为 `Rebecca Winter / Mandorley 112 / Entrance 1 / Truro / Cornwall / 89750 / United Kingdom`，若测试数据与占位符同值，未输入时 `text` 属性也返回该值，回显断言会失真。`data/address.yaml`、`data/payment.yaml` 的合法数据均刻意与占位符不同。
2. **FlatList 虚拟化**：1080×2400 分辨率下首页 6 个商品卡片不会全部渲染到页面源码中（第 5/6 个商品缺价格节点），因此排序断言使用 `CatalogPage.product_cards()` 滚动聚合后的完整列表 + 可见区域 `UIAssert.texts_sorted` 两层校验。
3. **软键盘遮挡**：地址页/支付页输入后软键盘弹出会遮挡下方输入框与提交按钮，`BasePage.input()` 在输入后自动调用 `hide_keyboard()`。
4. **原生 AlertDialog**：重置确认弹窗的按钮文案为大写 `CANCEL` / `RESET APP`，且 `RESET APP` 后还会弹出 `App State has been reset.` 的二次提示框；框架使用 Android 系统资源 id `android:id/button1` / `button2` 定位，避免依赖文案大小写。

---

## 附：缺陷证据文件清单（`docs/evidence/`）

以下文件由全量执行 `report/runs/20261224-124943/allure-results` 中 3 条失败用例的 Allure 附件导出，与 Allure 报告中的「断言失败截图 / 断言失败 page_source」一致：

| 文件 | 对应用例 | 内容说明 |
|---|---|---|
| `BUG-APP-001_Y03_invalid_card.png` | G02（Y03） | 卡号 `1234 5678 9012 3456`（Luhn 失败）经两次点击后进入订单确认页的断言失败截图，Payment Method 区块显示该非法卡号 |
| `BUG-APP-001_Y03_invalid_card.xml` | G02（Y03） | 同上时刻的页面源码（uiautomator dump），可检索到 `Review your order` 与 `1234 5678 9012 3456` |
| `BUG-APP-001_Y04_expired_date.png` | G03（Y04） | 有效期 `01/20`（已过期）经两次点击后进入订单确认页的断言失败截图，显示 `Exp: 01/20` |
| `BUG-APP-001_Y04_expired_date.xml` | G03（Y04） | 同上时刻的页面源码 |
| `BUG-APP-002_Y05_short_cvv.png` | G04（Y05） | 安全码仅输入 `12` 后点击 Review Order 的失败现场：页面仍停留支付页但安全码下方无 `Value looks invalid.` 提示（断言错误提示文本失败） |
| `BUG-APP-002_Y05_short_cvv.xml` | G04（Y05） | 同上时刻的页面源码，Security Code 输入框无错误提示节点 |

> 复现操作：`..\.venv\Scripts\python.exe run.py testcase/test_07_checkout_payment.py --no-serve`，执行后在 `report/allure-report/index.html` 查看 3 条失败用例的截图、page_source 与 logcat。
