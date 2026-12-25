# 电商 & 物流接口自动化测试（Python + Pytest + Requests + YAML + Allure）

> 所在位置：GitHub 仓库 [kisden/Automated-testing](https://github.com/kisden/Automated-testing) 的 `api-automation/` 目录，与移动端 UI 自动化项目 [`app-automation/`](../app-automation/README.md) 平行；仓库总览见 [根目录 README](../README.md)。

基于 YAML 数据驱动的接口自动化测试项目：对本地 Flask 接口服务（登录、商品、下单、支付、订单状态、用户增删改查共 10 个接口）执行回归验证，输出 Allure 报告，并通过负向用例定位出 3 个服务端缺陷。

## 项目构成

> 说明：被测服务 `flaskServer`（课程资料包提供）以及本机用于生成报告的便携 JRE / Allure（`tools/`、`run_tests.bat`）不在本仓库内，目录结构中的 `../` 指本地项目外层目录。

| 角色 | 说明 |
|---|---|
| 被测系统（SUT） | `flaskServer.exe`：本地 Flask 服务，监听 `http://127.0.0.1:8787`，提供电商/物流接口（课程资料包 `flaskServer.zip`） |
| 测试框架 | `base/`、`common/`、`conf/`：加载 YAML、替换 `${}` 动态参数、发请求、提取变量、断言、挂 Allure 附件 |
| 用例数据 | `testcase/**/*.yaml|yml`：接口地址、请求参数、断言、提取规则 |
| 执行入口 | `run.py`（需系统 PATH 有 Java/Allure）或根目录下 `run_tests.bat`（使用便携 JRE + Allure） |

## 技术栈

`Python + Pytest + Requests + YAML + Allure + Logging + Jenkins`

Python 3.13 · pytest 7.4 · requests · PyYAML · jsonpath · allure-pytest · pytest-ordering · Allure Report 2.30

## 目录结构

```
api-automation/               # 仓库 Automated-testing 子目录（与 app-automation/ 平行）
├─ base/                     # 请求执行引擎
│  ├─ apiutil.py             #   YAML 执行核心：specification_yaml / replace_load / 提取与断言编排
│  ├─ apiutil_business.py    #   业务链路（多 baseInfo 块）专用执行类
│  └─ generateId.py          #   生成 M01_/M02_ 等固定编号
├─ common/                   # 工具层
│  ├─ readyaml.py            #   YAML 读取、参数展开
│  ├─ sendrequest.py         #   requests 请求封装
│  ├─ assertions.py          #   断言封装（contains / eq / ne / db 等）
│  ├─ debugtalk.py           #   ${函数()} 动态参数实现（取提取值、时间戳、加密等）
│  ├─ recordlog.py           #   日志
│  └─ connection.py          #   数据库/SSH 等连接工具
├─ conf/                     # 配置（config.ini 中的 BaseUrl 等）
├─ data/loginName.yaml       # 登录前置账号
├─ testcase/                 # 用例（YAML + test_*.py）
│  ├─ Login/                 #   登录负向（密码错误、用户名不存在）
│  ├─ ProductManager/        #   商品、下单、支付（含负向下单与支付负向）
│  ├─ Single interface/      #   用户增删改查单接口用例
│  └─ Business interface/    #   业务链路（列表→详情→下单→支付→查状态）
├─ report/                   # 执行产物（temp 为原始结果，html 为 Allure 报告）
├─ extract.yaml              # 跨接口提取的变量（token、goodsId、orderNumber 等）
├─ conftest.py               # 会话级清理、结束汇总打印
├─ testcase/conftest.py      # 会话级登录前置（自动写入 token）
├─ pytest.ini / run.py       # 配置与入口
├─ ci/run_ci.bat             # Jenkins 构建入口（pytest + JUnit/Allure 产物）
├─ BUG_REPORT.md             # 缺陷报告（3 个服务端缺陷）
└─ 使用前请阅读此文件.md     # 课程包原始说明
```

## 测试覆盖

### 接口清单

| 模块 | 接口 | 方法 | 覆盖方式 |
|---|---|---|---|
| 登录 | `/dar/user/login` | POST | 会话前置（`testcase/conftest.py`，每次运行自动登录并写入 token）+ 2 条负向（密码错误 / 用户名不存在） |
| 商品 | `/coupApply/cms/goodsList` | GET | 单接口 + 业务链路 |
| 商品 | `/coupApply/cms/productDetail` | POST | 单接口 + 业务链路 |
| 订单 | `/coupApply/cms/placeAnOrder` | POST | 正向 + 3 条负向（数量 0 / -1 / 999999） |
| 订单 | `/coupApply/cms/orderPay` | POST | 正向 + 3 条负向（重复支付 / 订单号不存在 / 缺少订单号） |
| 订单 | `/coupApply/cms/checkOrderStatus` | POST | 业务链路（正向 + 订单号不存在负向） |
| 用户 | `/dar/user/addUser` | POST | 1 正向 + 3 负向（缺 token / 缺 username / 缺 role_id） |
| 用户 | `/dar/user/updateUser` | POST | 1 正向 + 1 负向（用户不存在） |
| 用户 | `/dar/user/deleteUser` | POST | 1 正向 + 3 负向（id 不存在 / id 为空 / 缺必填参数） |
| 用户 | `/dar/user/queryUser` | POST | 1 正向 + 1 负向（用户不存在） |

> 请求方式：GET、POST 两种。接口地址配置在 `conf/config.ini` 的 `BaseUrl`，用例 YAML 里只写相对路径。

### 用例统计（30 条，对应 pytest 实际收集数）

| 套件（目录） | 用例数 | 通过 | 失败（对应缺陷） |
|---|---:|---:|---:|
| `testcase/Login` | 2 | 2 | 0 |
| `testcase/ProductManager` | 9 | 7 | 2（BUG-001、BUG-002） |
| `testcase/Single interface` | 12 | 12 | 0 |
| `testcase/Business interface` | 7 | 6 | 1（BUG-003） |
| **合计** | **30** | **27** | **3** |

说明：YAML 中另有 `apiType.yaml`、`login_dw.yaml` 两个文件，在 `test_productList.py` 中被注释、未接入执行，不计入 30 条。

### 断言与参数传递

- 断言类型：`contains`（响应递归查找 + 子串包含）、`eq`（顶层字段相等）、`ne`（不等于，用于只知“应失败”但不确定文案的负向用例）；框架另支持 `db`（查库校验），当前用例未使用。
- 跨接口参数：登录 token、`goodsId`、`orderNumber`、`userId` 通过 `extract` 写入 `extract.yaml`，后续用例用 `${get_extract_data(key)}` 读取；`${get_extract_data(goodsId,0)}` 的第二个参数表示从列表中随机取值。
- 动态值：`${timestamp()}` 等由 `common/debugtalk.py` 中对应方法生成，新增函数无需改 YAML 结构。

## 快速开始

1. **启动被测服务**：运行 `flaskServer.exe`（课程包内提供；本地放在 `../flaskServer/`），在「接口服务器工具」窗口中点击【启动服务】，确认监听 `127.0.0.1:8787`。
2. **安装依赖**：

```bash
pip install -r requirements.txt
# 若部分版本过旧装不上，可按需安装：pytest pytest-ordering allure-pytest requests jsonpath PyYAML
```

3. **执行用例**（在 `api-automation/` 目录下）：

```bash
python -m pytest -q ./testcase --alluredir=./report/temp --clean-alluredir
```

4. **生成并查看 Allure 报告**（需要 Java 17+ 与 Allure 2.30+）：

```bash
allure generate ./report/temp -o ./report/html --clean
allure open ./report/html
```

本机没有系统级 Java/Allure，因此使用本地 `tools/` 下的便携 JRE17 与 Allure 2.30，并用 `run_tests.bat` 一键完成「执行 → 生成报告 → 启动本地 8899 端口预览」（这两个文件是本地环境脚手架，不随仓库提交）。

## 持续集成（Jenkins）

本仓库为多项目仓库（`api-automation/` 与 `app-automation/` 平行），本项目使用本地 Jenkins（LTS 2.580，端口 8088）的 Freestyle 任务 `api-automation-regression` 实现持续回归：

- **任务地址**：<http://127.0.0.1:8088/job/api-automation-regression/>
- **源码管理**：`https://github.com/kisden/Automated-testing.git`，分支 `*/main`，构建前 Clean before checkout 后拉取最新代码（工作区为仓库根，本项目位于 `api-automation/` 子目录）
- **触发方式**：SCM 轮询 `H/5 * * * *`（约每 5 分钟检测一次提交）+ 每日定时 `H 2 * * *`
- **构建步骤**：`cd /d "%WORKSPACE%\api-automation"` → `set "PYTHON_EXE=C:\jrun\.venv\Scripts\python.exe"` → `call ci\run_ci.bat`（脚本内部用 `%~dp0..` 定位项目根，执行 `pytest -q ./testcase --alluredir=./report/temp --clean-alluredir --junitxml=./report/results.xml`）
- **结果发布**（路径相对 Jenkins 工作区根）：
  - JUnit 解析 `api-automation/report/results.xml`，3 条失败用例使构建标记为 **UNSTABLE**（非 ERROR），保留用例明细；
  - Allure Jenkins Plugin 读取 `api-automation/report/temp`，报告挂到构建页（`/job/api-automation-regression/<build>/allure/`）；
  - `api-automation/report/html/**` 归档为构建产物。
- **最近一次构建**：**#17**（2026-12-25 从 GitHub `main` 拉取仓库后执行：30 条用例 **27 通过 / 3 失败**，UNSTABLE，Jenkins 用时 13.3s、其中 pytest 2.37s；JUnit 用例明细、`/allure/` 报告与 `report/html/**` 归档均已发布）

> 说明：Jenkins 本身、插件与 `ci/run_ci.bat` 所需的 Python/Java 路径属于本地环境配置，不在本仓库中；`ci/run_ci.bat` 已做 ASCII 化并清理 `PYTHONPATH` 等外部环境变量，保证可重复执行。

## 测试结果

最近一次全量执行（2026-12-23，本地与 Jenkins 一致）：**30 条用例，27 通过，3 失败**。

3 条失败不是用例写错，而是负向用例发现的服务端缺陷：

| 编号 | 缺陷（摘要） | 严重程度 | 关联用例 |
|---|---|---|---|
| BUG-001 | 下单数量传 `-1` 仍返回「提交订单成功」并生成订单 | 高 | 下单失败·购买数量为负数 |
| BUG-002 | 下单数量传 `999999` 仍成功，未校验库存/限购上限 | 高 | 下单失败·购买数量超出库存 |
| BUG-003 | 同一订单连续支付两次都返回「订单支付成功」，无状态校验/幂等 | 高 | 重复支付·同一订单再次支付应被拒绝 |

完整缺陷单（环境、前置条件、复现步骤、预期/实际结果、影响、修复建议、一键复现脚本）见 [`BUG_REPORT.md`](./BUG_REPORT.md)。

## 负责部分与改动记录

- **补充 4 条负向自动化用例**
  - 新增 `testcase/ProductManager/commitOrder_negative.yaml`：下单数量为 `0`（边界/空值，通过）、`-1`（负数，暴露 BUG-001）、`999999`（超库存，暴露 BUG-002）；
  - 在 `testcase/Business interface/BusinessScenario.yml` 的「订单支付」后新增「重复支付」块（暴露 BUG-003）；
  - 新增 `test_productList.py::test_commit_order_negative`，用 `@pytest.mark.run(order=5)` 排在支付用例之后，避免新订单覆盖旧订单导致状态污染。
- **再扩充 7 条负向用例（23 → 30 条）**
  - 新增 `testcase/Login/login_negative.yaml` 与 `testcase/Login/test_login.py`：`登录失败·密码错误`、`登录失败·用户名不存在`（`msg` 含「登录失败」，`msg_code=9001`）；
  - `testcase/ProductManager/orderPay.yaml` 追加：`支付失败·订单号不存在`（`error_code=4000`）、`支付失败·缺少订单号`（`error_code=9001`）；
  - `testcase/Business interface/BusinessScenario.yml` 末尾追加：`校验订单状态·订单号不存在`（`error_code=4000`）；
  - `testcase/Single interface/queryUser.yaml` 追加：`无效查询·用户id不存在`（`msg_code=9001`）；
  - `testcase/Single interface/updateUser.yaml` 追加：`无效修改·用户不存在`（`msg_code=9001`）；
  - 以上 7 条均针对服务端已有校验逻辑，实测全部通过；失败仍为原 3 条（BUG-001 ~ BUG-003）。
- **修正原始用例数据问题**：`testcase/Single interface/deleteUser.yaml` 的「无效删除用户·userid为空」原本填的是不存在的 id（与上一条同参），导致 Allure 按 `historyId` 去重后只显示 18 条；先用 curl 确认 `user_id=''` 的实际返回再改数据，修正后报告总数为 19（补充负向用例后为 30）。
- **建立本地运行链路**：本地新增 `run_tests.bat`，并配置便携 JRE17 / Allure 2.30（不改动项目源码）。
- **接入 Jenkins 持续集成**：编写 `ci/run_ci.bat`；在本地 Jenkins 创建 Freestyle 任务，配置 Git SCM 拉取本仓库、SCM 轮询与每日定时触发、JUnit + Allure 报告发布与产物归档；3 条失败用例通过 JUnit 将构建置为 UNSTABLE。
- **输出缺陷文档**：`BUG_REPORT.md`（3 条自动化用例发现的服务端缺陷）。

## 已知限制与框架隐患

- **未覆盖范围**：性能/并发（JMeter）、安全（越权、注入、改价）、兼容性、数据库断言（`db` 断言未使用）。
- **框架隐患 1**：`getProductList.yaml` 请求头写的是 `${get_extract_data(cookie)}`，而提取时写入的 key 是 `Cookie`（大写）。实测缺失 key 时占位符不会报错，而是静默替换成字符串 `'None'`，即实际发送 `token: None`；用例仍通过只是因为服务端 8787 不校验 token。
- **框架隐患 2**：`write_yaml_data` 以追加模式写入，同 key 重复写入会保留多份，目前依赖 PyYAML「后值覆盖前值」才拿到最新值。
- **框架隐患 3**：断言 `contains` 在响应缺少对应字段时，`jsonpath` 返回 `False`，取 `resp_list[0]` 会抛 `TypeError`，用例结果为 `broken` 而非 `failed`（如响应里是 `error` 而没有 `message` 时）。
- **环境特性**：被测服务只保留最近一笔订单，新订单生成后旧订单支付会返回 `4000 订单编号或用户id不存在`；涉及支付的多条用例需注意执行顺序。
- 被注释的 `apiType.yaml`（接口实际可用）若恢复，需要把旧的 `specification_yaml(params)` 调用改为 `(base_info, test_case)` 双参数写法；`login_dw.yaml` 为模板残留，不建议启用。
