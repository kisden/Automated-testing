# -*- coding: utf-8 -*-
"""测试执行入口：运行 pytest -> 生成 Allure HTML 报告 -> 可选启动本地预览。

用法（在 app-automation 目录下）：
    python run.py                      # 全量执行 + 生成报告 + 启动本地 8899 预览
    python run.py -m smoke             # 仅执行冒烟用例
    python run.py testcase/test_04_login.py   # 仅执行指定文件/目录/用例
    python run.py --no-serve           # 执行并生成报告，不启动预览服务
    python run.py --report-only        # 不执行用例，直接用最近一次结果生成报告并预览

产物目录（每次执行生成独立的结果目录，便于保留历史、互不覆盖）：
    report/runs/<YYYYmmdd-HHMMSS>/allure-results    Allure 原始结果（含 environment.properties）
    report/runs/<YYYYmmdd-HHMMSS>/junit.xml         JUnit 格式结果（供 Jenkins 等 CI 解析）
    report/allure-report/index.html                 最近一次生成的 HTML 报告

环境变量：
    ALLURE_BIN     指定 allure 可执行文件（默认依次尝试 PATH、../tools/allure-2.30.0/bin/allure.bat）
    JAVA_HOME      生成报告需要 Java 11+（默认尝试 ../tools/jre17/...）
    REPORT_PORT    报告预览端口，默认 8899
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RUNS_DIR = ROOT / "report" / "runs"
REPORT_DIR = ROOT / "report" / "allure-report"
PYTEST_INI = ROOT / "pytest.ini"

# 本机便携工具（不存在时回退到 PATH / JAVA_HOME）
PORTABLE_JRE = ROOT.parent / "tools" / "jre17" / "jdk-17.0.21.1+2-jre"
PORTABLE_ALLURE = ROOT.parent / "tools" / "allure-2.30.0" / "bin" / "allure.bat"


# ---------------------------------------------------------------------- #
# 环境探测
# ---------------------------------------------------------------------- #
def find_allure() -> str | None:
    env = os.getenv("ALLURE_BIN")
    if env and Path(env).is_file():
        return env
    found = shutil.which("allure")
    if found:
        return found
    if PORTABLE_ALLURE.is_file():
        return str(PORTABLE_ALLURE)
    return None


def build_env() -> dict:
    """构造子进程环境：补充 JAVA_HOME（便携 JRE）并确保 allure 子进程能找到 java。"""
    env = os.environ.copy()
    java_home = env.get("JAVA_HOME")
    if (not java_home or not Path(java_home, "bin", "java.exe").is_file()) and PORTABLE_JRE.is_dir():
        env["JAVA_HOME"] = str(PORTABLE_JRE)
    if env.get("JAVA_HOME"):
        env["PATH"] = str(Path(env["JAVA_HOME"]) / "bin") + os.pathsep + env.get("PATH", "")
    return env


def latest_results_dir() -> Path | None:
    """返回最近一次执行的 allure-results 目录（按运行目录名倒序）。"""
    override = os.getenv("ALLURE_RESULTS")
    if override and Path(override).is_dir():
        return Path(override)
    if not RUNS_DIR.is_dir():
        return None
    for run_dir in sorted((p for p in RUNS_DIR.iterdir() if p.is_dir()), reverse=True):
        results = run_dir / "allure-results"
        if results.is_dir() and any(results.glob("*.json")):
            return results
    return None


# ---------------------------------------------------------------------- #
# 步骤
# ---------------------------------------------------------------------- #
def run_tests(pytest_args: list[str], run_dir: Path) -> int:
    """以子进程方式执行 pytest（独立进程，参数与插件状态互不影响）。"""
    results_dir = run_dir / "allure-results"
    junit_xml = run_dir / "junit.xml"
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-c",
        str(PYTEST_INI),
        f"--alluredir={results_dir}",
        f"--junitxml={junit_xml}",
        *pytest_args,
    ]
    print("[run] " + " ".join(cmd))
    return subprocess.call(cmd, cwd=str(ROOT))


def generate_report(allure: str, env: dict, results_dir: Path) -> bool:
    if not results_dir.is_dir() or not any(results_dir.glob("*.json")):
        print(f"[report] 未找到 Allure 原始结果: {results_dir}，请先执行用例")
        return False
    cmd = [allure, "generate", str(results_dir), "-o", str(REPORT_DIR), "--clean"]
    if allure.lower().endswith((".bat", ".cmd")):
        # Windows 下 .bat 必须经由 cmd.exe 启动
        cmd = [os.environ.get("COMSPEC", "cmd.exe"), "/c", *cmd]
    print("[report] " + " ".join(cmd))
    rc = subprocess.call(cmd, cwd=str(ROOT), env=env)
    if rc != 0:
        print(f"[report] allure generate 失败，退出码 {rc}（请确认已安装 Java 11+ 或配置 JAVA_HOME）")
        return False
    print(f"[report] HTML 报告已生成: {REPORT_DIR / 'index.html'}")
    return True


def serve_report(port: int) -> None:
    """后台启动本地静态服务器并在浏览器打开报告。"""
    import http.server
    import socketserver
    import threading

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(REPORT_DIR), **kwargs)

        def log_message(self, fmt, *args):  # 静默访问日志
            pass

    socketserver.TCPServer.allow_reuse_address = True
    try:
        httpd = socketserver.TCPServer(("127.0.0.1", port), Handler)
    except OSError as exc:
        print(f"[serve] 端口 {port} 启动失败: {exc}（可用 --port 换端口，或直接打开 report/allure-report/index.html）")
        return
    url = f"http://127.0.0.1:{port}/index.html"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    print(f"[serve] Allure 报告预览: {url}  （Ctrl+C 结束）")
    time.sleep(0.5)
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[serve] 已停止预览服务")


def main() -> int:
    parser = argparse.ArgumentParser(description="My Demo App 移动端 UI 自动化测试入口")
    parser.add_argument("pytest_args", nargs="*", help="透传给 pytest 的参数（文件/目录/-m 表达式/-k 表达式等）")
    parser.add_argument("--report-only", action="store_true", help="不执行用例，仅用最近一次结果生成报告并预览")
    parser.add_argument("--no-serve", action="store_true", help="生成报告后不启动本地预览服务")
    parser.add_argument("--port", type=int, default=int(os.getenv("REPORT_PORT", "8899")), help="报告预览端口（默认 8899）")
    args = parser.parse_args()

    os.chdir(ROOT)
    rc = 0

    if args.report_only:
        results_dir = latest_results_dir()
        if results_dir is None:
            print("[report] 暂无历史执行结果，请先运行 python run.py")
            return 1
    else:
        run_dir = RUNS_DIR / time.strftime("%Y%m%d-%H%M%S")
        run_dir.mkdir(parents=True, exist_ok=True)
        rc = run_tests(args.pytest_args, run_dir)
        results_dir = run_dir / "allure-results"
        print(f"[run] pytest 退出码: {rc}，原始结果目录: {results_dir}")

    allure = find_allure()
    if not allure:
        print("[report] 未找到 allure 命令：请安装 Allure 2.30+ 并加入 PATH / 设置 ALLURE_BIN，或使用便携工具 ../tools/allure-2.30.0")
        return rc or 1

    ok = generate_report(allure, build_env(), results_dir)
    if ok and not args.no_serve:
        serve_report(args.port)
    return rc


if __name__ == "__main__":
    sys.exit(main())
