# Automated-testing · 自动化测试项目集

本仓库包含两个**平行**的自动化测试项目（Web 接口 / 移动端 App UI），均为「Python + Pytest + 数据驱动（YAML）+ Allure 报告 + Jenkins 持续集成」技术路线，各自独立成目录，代码、用例数据、文档与 CI 脚本互不依赖。

| 目录 | 项目 | 技术栈链 | 用例 | 最近结果 |
|---|---|---|---|---|
| [`api-automation/`](./api-automation/README.md) | 电商 & 物流接口自动化测试（本地 Flask 接口服务 10 个接口） | `Python + Pytest + Requests + YAML + Allure + Logging + Jenkins` | 30 | 27 通过 / 3 失败（BUG-001 ~ BUG-003，负向用例按期望断言） |
| [`app-automation/`](./app-automation/README.md) | Android App UI 自动化测试（My Demo App RN 1.3.0，Appium + UiAutomator2 + Page Object） | `Python + Pytest + Appium + UiAutomator2 + Selenium + YAML + Allure + Logging + Jenkins` | 54 | 51 通过 / 3 失败（BUG-APP-001 / BUG-APP-002，负向用例按期望断言） |

## 仓库结构

```
Automated-testing/
├── README.md                  # 本文件：仓库总览
├── api-automation/            # 接口自动化项目（Pytest + Requests + YAML 数据驱动）
│   ├── README.md / BUG_REPORT.md
│   ├── base/ common/ conf/ data/ testcase/
│   └── ci/run_ci.bat          # Jenkins 构建入口
└── app-automation/            # App UI 自动化项目（Appium + UiAutomator2 + Page Object）
    ├── README.md / BUG_REPORT.md / docs/使用说明书.md / docs/evidence/
    ├── app/ core/ pages/ data/ config/ testcase/ scripts/
    └── ci/run_ci.bat + ci/jenkins_build.bat   # Jenkins 构建入口（自动拉起模拟器 / Appium）
```

> 本地环境脚手架不提交仓库：`../.venv`（Python 虚拟环境）、`../tools`（便携 JRE17 / Allure 2.30 / JRE21）、`../jenkins`（本地 Jenkins 及插件）、`../flaskServer`（接口项目被测服务）、`run_tests.bat`、`start_jenkins.bat`。各项目目录内的详细目录树见各自 README 与使用说明书。

## 持续集成（本地 Jenkins）

本地 Jenkins（LTS 2.580，<http://127.0.0.1:8088>，`admin` / `admin123`）通过 `C:\jrun` 目录联接（指向本仓库本地目录）运行，两个 Freestyle 任务均从 GitHub 拉取本仓库 `main` 分支：

| 任务 | 对应项目 | 构建目录 | 触发 | 结果发布 | 最近构建 |
|---|---|---|---|---|---|
| `api-automation-regression` | api-automation | `api-automation/` | SCM 轮询 `H/5 * * * *` + 每日 `H 2 * * *` | JUnit `api-automation/report/results.xml`、Allure `api-automation/report/temp` → `/job/api-automation-regression/<n>/allure/` | **#17**（30 条：27 通过 / 3 失败，UNSTABLE，13.3s） |
| `app-automation-regression` | app-automation | `app-automation/` | 每日 `H 2 * * *` + 手动 Build Now | JUnit `app-automation/report/runs/ci/junit.xml`、Allure `.../runs/ci/allure-results` → `/job/app-automation-regression/<n>/allure/` | **#3**（54 条：51 通过 / 3 失败，UNSTABLE，19 分 09 秒） |

- 两个项目各有 3 条「按期望断言的已知缺陷用例」，所以构建结果是 **UNSTABLE**（用例失败 → JUnit 标记 UNSTABLE，构建流程与 Allure 报告仍正常完成），不是构建错误。
- app 任务的 `ci/jenkins_build.bat` 会自动拉起无界面模拟器（AVD `mydemo_api33`）与 Appium Server（127.0.0.1:4723），`BUILD_ID=dontKillMe` 使二者在构建结束后保留、下次构建直接复用。
- 以上两次构建均为 2026-12-25 从 GitHub `main` 拉取仓库后真实执行的结果，Jenkins 重启后记录仍可正常打开（构建页、JUnit 用例明细、`/allure/` 报告、归档产物）。
- 本地启动 Jenkins 的 `start_jenkins.bat` 需带 `--add-opens java.base/java.lang.ref=ALL-UNNAMED` 与 `-Dhudson.util.RobustReflectionConverter.SAFE_TYPES_WITH_OBJECT_FIELDS=java.lang.ref.Reference` 两个参数，否则 Allure 插件的构建记录无法保存/重载（脚本已配置好，属本地环境脚手架，不入库）。

## 快速入口

- 接口自动化：[`api-automation/README.md`](./api-automation/README.md) · 缺陷报告 [`api-automation/BUG_REPORT.md`](./api-automation/BUG_REPORT.md)
- App 自动化：[`app-automation/README.md`](./app-automation/README.md) · 使用说明书 [`app-automation/docs/使用说明书.md`](./app-automation/docs/使用说明书.md) · 缺陷报告 [`app-automation/BUG_REPORT.md`](./app-automation/BUG_REPORT.md)
